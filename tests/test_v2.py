"""Kiểm thử bổ sung cho các chức năng phiên bản 2.0."""
import unittest
import csv
import pandas as pd
from core.career import ROADMAPS, rank_careers, top_careers, weakest_subjects, ranking_export
from core.preprocessing import (EXAMPLE, FEATURES, CAREERS, SCORE_COLUMNS, group_scores,
                           analyze_students, read_csv_file, csv_export, filter_results)
from ml.train_model import load_models
from ml.generate_data import SAMPLE_PATH


class TestV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.models, _ = load_models()
        cls.sample = pd.read_csv(SAMPLE_PATH)

    def test_top_three(self):
        row = group_scores(pd.DataFrame([EXAMPLE])).iloc[0]
        top = top_careers(row)
        self.assertEqual([r['hang'] for r in top], [1, 2, 3])
        self.assertEqual([r['nghe_nghiep'] for r in top], CAREERS[:3])
        self.assertEqual([r['diem'] for r in top], [8.8, 7.6, 6.6])

    def test_ties(self):
        row = pd.Series([9, 8, 7, 7], index=FEATURES)
        self.assertEqual([r['hang'] for r in top_careers(row)], [1,2,3,3])
        row[:] = 7
        self.assertEqual([r['hang'] for r in rank_careers(row)], [1]*4)
        self.assertEqual(len(top_careers(row)), 4)
        result = analyze_students(pd.DataFrame([{c:7 for c in SCORE_COLUMNS}]), self.models['Decision Tree'])
        self.assertEqual(result.iloc[0].goi_y_theo_diem, ' | '.join(CAREERS))

    def test_roadmaps(self):
        self.assertEqual(set(ROADMAPS), set(FEATURES))
        self.assertTrue(all(len(v[1]) == 3 for v in ROADMAPS.values()))
        self.assertEqual(weakest_subjects(EXAMPLE, 'lap_trinh'), ['Lập trình hướng đối tượng'])
        self.assertEqual(len(weakest_subjects({c: 7 for c in SCORE_COLUMNS}, 'ai_data')), 3)

    def test_export_ranking(self):
        features = group_scores(pd.DataFrame([EXAMPLE]))
        output = ranking_export(features).iloc[0]
        self.assertIn('1. Software Developer (8.80/10)', output)
        self.assertIn('3. AI/Data (6.60/10)', output)
        self.assertNotIn('Network/Security', output)

    def test_csv_import(self):
        df = read_csv_file(SAMPLE_PATH.read_bytes())
        self.assertEqual(len(df), 8)
        pd.testing.assert_frame_equal(group_scores(df), group_scores(self.sample))
        leading = pd.DataFrame([dict(ma_sinh_vien='001', **EXAMPLE)])
        self.assertEqual(read_csv_file(csv_export(leading)).iloc[0].ma_sinh_vien, '001')

    def test_csv_invalid(self):
        for raw in [b'', b'a,a\n1,2', b'a,b\n1,2,3', b'a,b\n1', b'a,b\n"x,2']:
            with self.assertRaises((ValueError, csv.Error)):
                read_csv_file(raw)
        with self.assertRaises(UnicodeError):
            read_csv_file(b'\xff\xff\xff')
        with self.assertRaises(ValueError):
            group_scores(read_csv_file(b'foo,bar\n1,2'))

    def test_filter(self):
        result = analyze_students(self.sample, self.models['Random Forest'])
        self.assertEqual(len(filter_results(result, 'Tất cả', '')), len(result))
        career = result.iloc[0].goi_y_mo_hinh
        filtered = filter_results(result, career, '')
        self.assertTrue(filtered.goi_y_mo_hinh.eq(career).all())
        ident = result.iloc[0].ma_sinh_vien.lower()
        self.assertEqual(len(filter_results(result, career, ident)), 1)
        self.assertTrue(filter_results(result, 'Tất cả', '[').empty)

    def test_csv_export_safety(self):
        df = pd.DataFrame({'ma_sinh_vien':['=1+1', '001', ' @foo'], 'score':[2,3,4]})
        output = read_csv_file(csv_export(df))
        self.assertEqual(output.ma_sinh_vien.tolist(), ["'=1+1", '001', "' @foo"])
        self.assertEqual(df.iloc[0].ma_sinh_vien, '=1+1')


if __name__ == '__main__':
    unittest.main()
