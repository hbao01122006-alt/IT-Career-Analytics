import unittest
import pandas as pd
from sklearn.model_selection import train_test_split
from ml.generate_data import DATA_PATH
from ml.train_model import valid_training_data, model_bundle_signature, load_models, SEED
from ml.experiments import training_partition, experiment, compare_configs


class TestExperiments(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=pd.read_csv(DATA_PATH)
        cls.models,cls.metrics=load_models()

    def test_partition(self):
        x,y=valid_training_data(self.data)
        _,test,_,_=train_test_split(x,y,test_size=.2,random_state=SEED,stratify=y)
        train,labels=training_partition(self.data)
        self.assertEqual(len(train),480)
        self.assertTrue(set(train.index).isdisjoint(test.index))
        self.assertEqual(set(labels.value_counts()),{120})

    def test_default_tree(self):
        before=model_bundle_signature()
        model,r=experiment(self.data,'Decision Tree',6)
        self.assertAlmostEqual(r['cv'],self.metrics['models']['Decision Tree']['cv_mean'])
        self.assertAlmostEqual(r['train'],self.metrics['models']['Decision Tree']['train_accuracy'])
        self.assertEqual(model.get_depth(),6)
        self.assertEqual(before,model_bundle_signature())

    def test_default_forest(self):
        _,r=experiment(self.data,'Random Forest',8,100)
        self.assertAlmostEqual(r['cv'],self.metrics['models']['Random Forest']['cv_mean'])
        self.assertEqual(len(r['folds']),5)
        self.assertAlmostEqual(r['gap'],r['train']-r['cv'])

    def test_comparison(self):
        table=compare_configs(self.data,'Decision Tree')
        self.assertEqual(len(table),4)
        self.assertTrue(table['CV trung bình'].between(0,1).all())

    def test_bad_parameters(self):
        for args in [('KNN',6,100),('Random Forest',8,0),('Decision Tree',0,100)]:
            with self.assertRaises(ValueError): experiment(self.data,*args)
