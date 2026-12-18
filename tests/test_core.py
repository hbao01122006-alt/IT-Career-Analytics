import unittest
import pandas as pd
from core.preprocessing import (EXAMPLE, FEATURES, SCORE_COLUMNS, CAREERS, group_scores,
                           analyze_students, strongest_groups, weakest_groups)
from ml.generate_data import DATA_PATH, SAMPLE_PATH
from ml.train_model import load_models
from ui.charts import group_bar, group_radar, confusion_chart, correlation_chart, career_chart


class TestCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models, cls.metrics = load_models()
        cls.data = pd.read_csv(DATA_PATH)
        cls.demo = pd.read_csv(SAMPLE_PATH)

    def test_dataset(self):
        self.assertEqual(len(self.data), 600)
        self.assertEqual(len(self.data.columns), 18)
        self.assertEqual(set(self.data.dinh_huong_gia_lap.value_counts()), {150})
        self.assertEqual(set(self.data.dinh_huong_gia_lap), set(CAREERS))
        self.assertTrue(self.data.ma_sinh_vien.is_unique)
        pd.testing.assert_frame_equal(group_scores(self.data), self.data[FEATURES])

    def test_average(self):
        row = group_scores(pd.DataFrame([EXAMPLE])).iloc[0]
        self.assertEqual(row.tolist(), [8.8, 7.6, 6.6, 6.2])
        self.assertEqual(strongest_groups(row), [FEATURES[0]])
        self.assertEqual(weakest_groups(row), [FEATURES[-1]])

    def test_validation(self):
        frame = pd.DataFrame([EXAMPLE])
        with self.assertRaises(ValueError):
            group_scores(frame.drop(columns=SCORE_COLUMNS[0]))
        for value in [None, "x", -1, 11, float("inf")]:
            bad = frame.copy().astype(object)
            bad.loc[0, SCORE_COLUMNS[0]] = value
            with self.assertRaises(ValueError):
                group_scores(bad)
        with self.assertRaises(ValueError):
            group_scores(frame.iloc[:0])

    def test_boundary_and_ties(self):
        for v in [0, 10, 7]:
            row = group_scores(pd.DataFrame([{c:v for c in SCORE_COLUMNS}])).iloc[0]
            self.assertEqual(row.tolist(), [v]*4)
            self.assertEqual(strongest_groups(row), FEATURES)
            self.assertEqual(weakest_groups(row), FEATURES)

    def test_batch_and_personal(self):
        for model in self.models.values():
            batch = analyze_students(self.demo, model)
            self.assertEqual(len(batch), 8)
            self.assertTrue(batch.goi_y_mo_hinh.isin(CAREERS).all())
            personal = analyze_students(pd.DataFrame([EXAMPLE]), model)
            self.assertEqual(len(personal), 1)
            self.assertEqual(personal.iloc[0].goi_y_theo_diem, CAREERS[0])
            self.assertEqual(personal.iloc[0].ma_sinh_vien, "SV001")

    def test_metrics(self):
        self.assertEqual((self.metrics['n_train'], self.metrics['n_test']), (480,120))
        for item in self.metrics['models'].values():
            matrix = item['confusion_matrix']
            self.assertEqual(len(matrix),4)
            self.assertEqual(sum(map(sum,matrix)),120)
            self.assertAlmostEqual(sum(matrix[i][i] for i in range(4))/120, item['accuracy'])

    def test_charts(self):
        features = group_scores(self.demo)
        result = analyze_students(self.demo, self.models['Decision Tree'])
        figures = [group_bar(features.iloc[0]), group_radar(features.iloc[0]),
                   correlation_chart(features), career_chart(result),
                   confusion_chart(self.metrics['models']['Decision Tree']['confusion_matrix'])]
        for fig in figures:
            self.assertTrue(fig.to_json())


if __name__ == '__main__':
    unittest.main()
