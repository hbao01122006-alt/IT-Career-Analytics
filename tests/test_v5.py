import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
import pandas as pd
import plotly.express as px

from core.preprocessing import FEATURES, GROUP_NAMES, SCORE_COLUMNS, CAREERS, EXAMPLE, group_scores
from core.profile_tools import normalize_scores, summarize, prediction_details, tree_path, forest_votes, batch_with_missing
from ui.charts import tree_figure
from ml.train_model import load_models


class TestV5(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models,cls.metrics=load_models()
        cls.answers={g:[3,3,3] for g in FEATURES}

    def test_zero_not_missing(self):
        scores=dict.fromkeys(SCORE_COLUMNS); scores['oop']=0
        s=summarize(scores)
        self.assertEqual(s['n'],1)
        self.assertEqual(s['mean'],0)
        self.assertEqual(s['groups']['lap_trinh'],0)
        self.assertIsNone(s['groups']['ai_data'])
        self.assertFalse(s['complete'])

    def test_all_missing(self):
        s=summarize(dict.fromkeys(SCORE_COLUMNS))
        self.assertEqual(s['n'],0); self.assertIsNone(s['mean']); self.assertTrue(all(v is None for v in s['groups'].values()))

    def test_partial_invalid(self):
        for x in (-1,11,'abc','NaN','inf',True):
            scores={**EXAMPLE,'oop':x}
            with self.assertRaises(ValueError): normalize_scores(scores)
        self.assertIsNone(normalize_scores({**EXAMPLE,'oop':' '})['oop'])
        self.assertIsNone(normalize_scores({**EXAMPLE,'oop':float('nan')})['oop'])

    def test_complete_matches_training(self):
        self.assertEqual(summarize(EXAMPLE)['groups'],group_scores(pd.DataFrame([EXAMPLE])).iloc[0].to_dict())


    def test_predictions_match_models(self):
        for model in self.models.values():
            p,dist=prediction_details(model,EXAMPLE)
            self.assertEqual(p,model.predict(group_scores(pd.DataFrame([EXAMPLE])))[0]); self.assertAlmostEqual(sum(dist.values()),1)
            with self.assertRaises(ValueError): prediction_details(model,{**EXAMPLE,'oop':None})

    def test_path_real_nodes(self):
        tree=self.models['Decision Tree']; row=group_scores(pd.DataFrame([EXAMPLE]))
        p=tree_path(tree,EXAMPLE)
        self.assertEqual(p['leaf'],tree.apply(row)[0]); self.assertEqual(p['prediction'],tree.predict(row)[0])
        self.assertEqual([x['nut'] for x in p['steps']]+[p['leaf']],tree.decision_path(row).indices.tolist())
        for s in p['steps']:
            self.assertEqual(s['phep_so_sanh'],'<=' if s['diem']<=s['nguong'] else '>')

    def test_tree_figure(self):
        fig=tree_figure(self.models['Decision Tree'])
        self.assertTrue(fig.to_json()); self.assertLessEqual(len(fig.layout.annotations),7)

    def test_forest_votes(self):
        votes=forest_votes(self.models['Random Forest'],EXAMPLE)
        self.assertEqual(sum(votes.values()),100); self.assertEqual(set(votes),set(CAREERS))


    def test_batch_partial(self):
        frame=pd.DataFrame([EXAMPLE,{**EXAMPLE,'oop':''},dict.fromkeys(SCORE_COLUMNS)])
        model=Mock(wraps=self.models['Decision Tree'])
        result=batch_with_missing(frame,model)
        self.assertEqual(result.so_mon_co_diem.tolist(),[12,11,0])
        self.assertEqual(result.goi_y_mo_hinh.tolist()[1:],['Chưa đủ điểm']*2)
        self.assertEqual(len(model.predict.call_args.args[0]),1)
        self.assertTrue(pd.isna(result.iloc[2].diem_tb_12_mon))

    def test_batch_bad_value_rejected(self):
        with self.assertRaisesRegex(ValueError,'Dòng dữ liệu 2'):
            batch_with_missing(pd.DataFrame([EXAMPLE,{**EXAMPLE,'oop':'abc'}]),self.models['Decision Tree'])

    def test_batch_no_prediction_for_empty(self):
        model=Mock()
        result=batch_with_missing(pd.DataFrame([dict.fromkeys(SCORE_COLUMNS)]),model)
        model.predict.assert_not_called(); self.assertEqual(result.iloc[0].goi_y_mo_hinh,'Chưa đủ điểm')


    def test_cv_metrics(self):
        self.assertEqual(self.metrics['evaluation_version'],5)
        self.assertEqual(len(self.metrics['baseline_cv_scores']),5)
        for item in self.metrics['models'].values():
            self.assertEqual(len(item['cv_scores']),5)
            self.assertAlmostEqual(item['cv_mean'],sum(item['cv_scores'])/5)
            self.assertTrue(0<=item['train_accuracy']<=1)
        self.assertEqual(sum(self.metrics['data_audit']['class_counts'].values()),600)

if __name__=='__main__': unittest.main()
