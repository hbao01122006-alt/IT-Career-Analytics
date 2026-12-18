"""Tao du lieu GIA LAP de thu nghiem, khong phai diem sinh vien that."""
from pathlib import Path
import numpy as np
import pandas as pd
from core.preprocessing import GROUPS, CAREERS, SCORE_COLUMNS, group_scores

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "student_career_data.csv"
SAMPLE_PATH = ROOT / "data" / "sample_students.csv"
SEED = 42
N_PER_CLASS = 150


def generate_data():
    rng = np.random.default_rng(SEED)
    rows = []
    # Chon nhom dinh huong gia lap truoc, sau do sinh diem co xu huong tuong ung.
    # Co nhieu yeu to nhieu: nhom khac co the cao hon nhom duoc gan nhan.
    for label_index, career in enumerate(CAREERS):
        for _ in range(N_PER_CLASS):
            ability = rng.normal(6.7, 0.85)
            offsets = rng.normal(0, 0.65, len(GROUPS))
            offsets[label_index] += rng.normal(1.45, 0.35)
            row = {}
            for group_index, (_, _, courses) in enumerate(GROUPS.values()):
                for subject in courses:
                    grade = ability + offsets[group_index] + rng.normal(0, 0.65)
                    row[subject] = round(float(np.clip(grade, 0, 10)), 1)
            row["dinh_huong_gia_lap"] = career
            rows.append(row)
    df = pd.DataFrame(rows).sample(frac=1, random_state=SEED).reset_index(drop=True)
    df.insert(0, "ma_sinh_vien", [f"SV{i+1:03d}" for i in range(len(df))])
    features = group_scores(df)
    df = pd.concat([df[["ma_sinh_vien"] + SCORE_COLUMNS], features, df[["dinh_huong_gia_lap"]]], axis=1)
    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(DATA_PATH, index=False, encoding="utf-8-sig")
    # File demo upload gom 8 sinh vien, khong can nhan nghe nghiep.
    demo = df.groupby("dinh_huong_gia_lap", sort=False).head(2)
    demo[["ma_sinh_vien"] + SCORE_COLUMNS].to_csv(SAMPLE_PATH, index=False, encoding="utf-8-sig")
    return df


if __name__ == "__main__":
    data = generate_data()
    print(f"Created {len(data)} synthetic records: {DATA_PATH.name}")
    print(data["dinh_huong_gia_lap"].value_counts().to_string())
