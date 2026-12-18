"""Regression checks for the final review. No network or browser needed."""
import copy
import io
import json
from pathlib import Path
import shutil
import socket
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd
import ml.train_model as tm
from core.preprocessing import EXAMPLE, FEATURES, CAREERS, SCORE_COLUMNS, group_scores, read_csv_file
from core.profile_tools import normalize_scores, summarize, batch_with_missing, prediction_details
from core.demo_profiles import demo_scores, demo_frame
from ml.generate_data import generate_data
from start import check_port
from sklearn.model_selection import train_test_split


class FinalReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models, cls.metrics = tm.load_models()

    def test_bundle_signature_changes_for_model_and_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in tm.MODEL_FILES.values():
                shutil.copy2(tm.MODEL_DIR / name, folder / name)
            metrics = folder / 'metrics.json'
            shutil.copy2(tm.METRICS_PATH, metrics)
            with patch.multiple(tm, MODEL_DIR=folder, METRICS_PATH=metrics):
                first = tm.model_bundle_signature()
                metrics.write_text('{}', encoding='utf-8')
                second = tm.model_bundle_signature()
                self.assertNotEqual(first, second)
                (folder / tm.MODEL_FILES['Decision Tree']).write_bytes(b'broken')
                self.assertNotEqual(second, tm.model_bundle_signature())

    def test_metrics_reject_incomplete_or_inconsistent_fields(self):
        variants = []
        incomplete = copy.deepcopy(self.metrics)
        del incomplete['models']['Decision Tree']['classification_report']
        variants.append(incomplete)
        broken = copy.deepcopy(self.metrics)
        broken['models']['Random Forest']['confusion_matrix'][0][0] += 1
        variants.append(broken)
        wrong = copy.deepcopy(self.metrics)
        wrong['models']['Decision Tree']['accuracy'] = 1.0
        variants.append(wrong)
        missing = copy.deepcopy(self.metrics)
        missing['data_audit'] = None
        variants.append(missing)
        self.assertTrue(tm.metrics_complete(self.metrics))
        for data in variants:
            self.assertFalse(tm.metrics_complete(data))
            self.assertFalse(tm.cache_valid(data))

    def test_empty_or_space_padded_duplicate_training_ids(self):
        original = pd.read_csv(tm.DATA_PATH)
        for value in ['', '   ', ' ' + original.loc[1, 'ma_sinh_vien'] + ' ']:
            frame = original.copy()
            frame.loc[0, 'ma_sinh_vien'] = value
            with self.assertRaises(ValueError):
                tm.valid_training_data(frame)

    def test_data_generation_is_reproducible_without_touching_original(self):
        import ml.generate_data as gd
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / 'train.csv'
            sample = Path(tmp) / 'sample.csv'
            with patch.multiple(gd, DATA_PATH=data, SAMPLE_PATH=sample):
                generate_data()
                pd.testing.assert_frame_equal(pd.read_csv(data), pd.read_csv(tm.DATA_PATH))
                self.assertEqual(len(pd.read_csv(sample)), 8)
                self.assertEqual(tm.file_sha256(data), self.metrics['data_sha256'])

    def test_retraining_reproduces_saved_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            with patch.multiple(tm,MODEL_DIR=path,METRICS_PATH=path/'metrics.json'):
                _, metrics=tm.train_models()
                self.assertTrue(tm.cache_valid(metrics))
                self.assertEqual(metrics['data_sha256'],self.metrics['data_sha256'])
                self.assertAlmostEqual(metrics['baseline_accuracy'],self.metrics['baseline_accuracy'])
                for name in tm.MODEL_FILES:
                    self.assertEqual(metrics['models'][name]['confusion_matrix'],self.metrics['models'][name]['confusion_matrix'])
                    self.assertEqual(metrics['models'][name]['cv_scores'],self.metrics['models'][name]['cv_scores'])

    def test_holdout_disjoint_and_stratified(self):
        X, y = tm.valid_training_data(pd.read_csv(tm.DATA_PATH))
        train, test, yt, yv = train_test_split(X,y,test_size=.2,random_state=tm.SEED,stratify=y)
        self.assertFalse(set(train.index) & set(test.index))
        self.assertEqual(set(yt.value_counts()), {120})
        self.assertEqual(set(yv.value_counts()), {30})
        self.assertEqual(len(train)+len(test),600)
        for name, model in self.models.items():
            self.assertEqual(int((model.predict(test)==yv).sum()), round(self.metrics['models'][name]['accuracy']*120))

    def test_all_demo_sources_agree(self):
        frame = demo_frame()
        for i,case in enumerate(('software','web','ai','network','tie','partial')):
            self.assertEqual(normalize_scores(frame.iloc[i][SCORE_COLUMNS].to_dict()), demo_scores(case))
            result = batch_with_missing(frame.iloc[[i]], self.models['Decision Tree']).iloc[0]
            self.assertEqual(int(result.so_mon_co_diem), summarize(demo_scores(case))['n'])

    def test_complete_profile_matches_both_model_inputs(self):
        for model in self.models.values():
            for case in ('software','web','ai','network','tie'):
                scores=demo_scores(case)
                expected=group_scores(pd.DataFrame([scores]))
                prediction, probs = prediction_details(model,scores)
                self.assertEqual(prediction,model.predict(expected)[0])
                self.assertAlmostEqual(sum(probs.values()),1.0)
                self.assertEqual(set(probs),set(CAREERS))

    def test_missing_is_not_zero_and_invalid_csv_not_imputed(self):
        blank = dict.fromkeys(SCORE_COLUMNS)
        self.assertEqual(summarize(blank)['n'],0)
        zero = dict.fromkeys(SCORE_COLUMNS, 0)
        self.assertEqual(summarize(zero)['n'],12)
        self.assertEqual(summarize(zero)['mean'],0)
        for invalid in ('NaN','Inf','-0.1','10.01','not a number'):
            bad={**EXAMPLE,'oop':invalid}
            with self.assertRaises(ValueError):
                batch_with_missing(pd.DataFrame([bad]),self.models['Random Forest'])
        for bad in (b'a,a\n1,2\n',b'a,b\n1\n',b''):
            with self.assertRaises(ValueError): read_csv_file(bad)

    def test_busy_port_has_clear_error(self):
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as server:
            server.bind(('127.0.0.1',0))
            server.listen(1)
            with self.assertRaisesRegex(RuntimeError,'busy'):
                check_port(server.getsockname()[1])


if __name__ == '__main__': unittest.main()
