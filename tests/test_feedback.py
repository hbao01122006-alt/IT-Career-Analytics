"""Kết quả nhận xét cá nhân và danh sách phải nhất quán."""
from pathlib import Path
import unittest
from core.demo_profiles import demo_scores
from core.feedback import PRACTICE, feedback, feedback_text
from core.preprocessing import SCORE_COLUMNS, csv_export, read_csv_file
from core.profile_tools import summarize, batch_with_missing
from ml.train_model import load_models


class TestFeedback(unittest.TestCase):
    def test_software(self):
        note = feedback(summarize(demo_scores()))
        self.assertEqual(note["title"], "Software Developer")
        for number in ("8,80", "6,20", "2,60"):
            self.assertIn(number, note["detail"])
        self.assertIn("Mạng máy tính", note["practice"])
        self.assertEqual(set(PRACTICE), set(SCORE_COLUMNS))

    def test_all_tied(self):
        for score in (0, 7.5, 10):
            note = feedback(summarize(dict.fromkeys(SCORE_COLUMNS, score)))
            self.assertEqual(note["title"], "Bốn nhóm đồng điểm")
            self.assertNotIn("cao nhất", note["detail"])

    def test_two_leaders(self):
        scores = dict(zip(SCORE_COLUMNS, [9]*6 + [6]*3 + [7]*3))
        note = feedback(summarize(scores))
        self.assertEqual(note["title"], "Software Developer · Web/Backend Developer")
        self.assertIn("Xác suất thống kê", note["practice"])

    def test_zero_is_a_grade(self):
        note = feedback(summarize(demo_scores("partial")))
        self.assertIn("thiếu 3 môn", note["detail"])
        self.assertEqual(note["title"], "Hồ sơ chưa đủ điểm")

    def test_batch_export(self):
        path = Path(__file__).resolve().parents[1] / "data" / "Demo_4_tinh_huong.csv"
        frame = read_csv_file(path.read_bytes())
        models, _ = load_models()
        for model in models.values():
            result = batch_with_missing(frame, model)
            saved = read_csv_file(csv_export(result))
            self.assertEqual(list(result["so_mon_co_diem"]), [12, 12, 12, 9])
            self.assertEqual(saved.loc[2, "nhom_noi_bat"], "Bốn nhóm đồng điểm")
            self.assertEqual(saved.loc[2, "nhom_can_cai_thien"], "Không có nhóm thấp hơn")
            self.assertEqual(saved.loc[3, "goi_y_mo_hinh"], "Chưa đủ điểm")
            for i, scores in frame[SCORE_COLUMNS].iterrows():
                self.assertEqual(saved.loc[i, "nhan_xet"], feedback_text(summarize(scores.to_dict())))
