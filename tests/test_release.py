"""Kiểm thử bản ổn định 5.1 (không cần Streamlit, không gọi API)."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
import ml.train_model as tm
from core.demo_profiles import DEMO_NAMES, demo_frame, demo_scores, write_demo_csv
from core.preprocessing import EXAMPLE, FEATURES, SCORE_COLUMNS, read_csv_file, strongest_groups
from core.profile_tools import summarize, batch_with_missing
from start import parse_args


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models, cls.metrics = tm.load_models()

    def test_demo_four_groups(self):
        cases = ['software','web','ai','network']
        for case, group in zip(cases, FEATURES):
            s = summarize(demo_scores(case))
            self.assertTrue(s['complete'])
            self.assertEqual(strongest_groups(pd.Series(s['groups'])), [group])

    def test_demo_tie(self):
        self.assertEqual(strongest_groups(pd.Series(summarize(demo_scores('tie'))['groups'])), FEATURES)

    def test_demo_partial_zero(self):
        s = summarize(demo_scores('partial'))
        self.assertEqual(s['n'], 9)
        self.assertEqual(s['scores']['oop'], 0)
        self.assertIsNone(s['scores']['hoc_may'])
        self.assertFalse(s['complete'])

    def test_demo_numeric_widget_types(self):
        # Gia tri so cua tat ca demo phai la float, ke ca 0 va 9.
        for case in DEMO_NAMES:
            for value in demo_scores(case).values():
                self.assertTrue(value is None or type(value) is float)
        self.assertEqual(demo_scores('partial')['oop'], 0.0)
        self.assertIsNone(demo_scores('partial')['hoc_may'])

    def test_demo_copy(self):
        scores = demo_scores('software')
        scores['oop'] = 0
        self.assertEqual(demo_scores('software'), EXAMPLE)

    def test_demo_csv_matches(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = write_demo_csv(Path(tmp) / 'demo.csv')
            source = read_csv_file(path.read_bytes())
            self.assertEqual(len(source), len(DEMO_NAMES))
            result = batch_with_missing(source, self.models['Random Forest'])
            self.assertEqual(result.so_mon_co_diem.tolist(), [12,12,12,12,12,9])
            self.assertEqual(result.iloc[-1].goi_y_mo_hinh, 'Chưa đủ điểm')
            self.assertEqual(len(result.iloc[-2].goi_y_theo_diem.split(' | ')), 4)
            installed = Path(__file__).resolve().parents[1] / 'data/demo_cases.csv'
            self.assertEqual(path.read_bytes(), installed.read_bytes())

    def test_invalid_demo(self):
        with self.assertRaises(ValueError): demo_scores('not-a-case')

    def test_invalid_training_labels(self):
        df = pd.read_csv(tm.DATA_PATH)
        df.loc[0,'dinh_huong_gia_lap'] = 'unknown'
        with self.assertRaises(ValueError): tm.valid_training_data(df)

    def test_duplicate_training_id(self):
        df = pd.read_csv(tm.DATA_PATH)
        df.loc[0,'ma_sinh_vien'] = df.loc[1,'ma_sinh_vien']
        with self.assertRaises(ValueError): tm.valid_training_data(df)

    def test_cache_valid(self):
        self.assertTrue(tm.cache_valid(self.metrics))
        self.assertFalse(tm.cache_valid({**self.metrics,'data_sha256':'wrong'}))
        self.assertFalse(tm.cache_valid({**self.metrics,'sklearn_version':'wrong'}))

    def test_data_change_invalidates_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'data.csv'
            shutil.copy2(tm.DATA_PATH, path)
            with patch.object(tm,'DATA_PATH',path):
                self.assertTrue(tm.cache_valid(self.metrics))
                with path.open('ab') as f: f.write(b'\n')
                self.assertFalse(tm.cache_valid(self.metrics))
                with patch.object(tm,'train_models',return_value='retrain') as train, patch.object(tm.joblib,'load') as load:
                    self.assertEqual(tm.load_models(),'retrain')
                    train.assert_called_once(); load.assert_not_called()

    def test_corrupt_model_invalidates_cache(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            for name in tm.MODEL_FILES.values(): shutil.copy2(tm.MODEL_DIR / name,directory/name)
            shutil.copy2(tm.METRICS_PATH,directory/'metrics.json')
            (directory / tm.MODEL_FILES['Decision Tree']).write_bytes(b'corrupt')
            with patch.multiple(tm,MODEL_DIR=directory,METRICS_PATH=directory/'metrics.json'):
                self.assertFalse(tm.cache_valid(self.metrics))
                with patch.object(tm,'train_models',return_value='retrain') as train, patch.object(tm.joblib,'load') as load:
                    self.assertEqual(tm.load_models(),'retrain')
                    train.assert_called_once(); load.assert_not_called()

    def test_broken_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'metrics.json'; path.write_text('{invalid')
            with patch.object(tm,'METRICS_PATH',path), patch.object(tm,'train_models',return_value='retrain') as train:
                self.assertEqual(tm.load_models(),'retrain'); train.assert_called_once()

    def test_atomic_write_failure_preserves_old(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'data.json'; path.write_text('old')
            def fail(temp):
                temp.write_text('incomplete'); raise OSError('test')
            with self.assertRaises(OSError): tm.atomic_write(path,fail)
            self.assertEqual(path.read_text(),'old')
            self.assertEqual(list(Path(tmp).iterdir()),[path])

    def test_start_arguments(self):
        self.assertEqual(parse_args([]).port,8501)
        self.assertTrue(parse_args(['--check']).check)
        self.assertTrue(parse_args(['--test']).test)
        self.assertTrue(parse_args(['--test-ui']).test_ui)
        args=parse_args(['--dark','--port','8502'])
        self.assertTrue(args.dark); self.assertEqual(args.port,8502)


if __name__ == '__main__':
    unittest.main()
