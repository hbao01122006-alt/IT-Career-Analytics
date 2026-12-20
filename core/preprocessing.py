"""Khai bao cac mon hoc va xu ly du lieu diem."""
import csv
import io
import numpy as np
import pandas as pd

# Moi nhom gom ba mon, dung cung thu tu trong de cuong.
GROUPS = {
    "lap_trinh": ("Lập trình & phần mềm", "Software Developer", {
        "co_so_lap_trinh": "Cơ sở lập trình",
        "oop": "Lập trình hướng đối tượng",
        "ctdl_gt": "Cấu trúc dữ liệu và giải thuật",
    }),
    "web_csdl": ("Web & cơ sở dữ liệu", "Web/Backend Developer", {
        "co_so_du_lieu": "Cơ sở dữ liệu",
        "he_quan_tri_csdl": "Hệ quản trị cơ sở dữ liệu",
        "phat_trien_web": "Phát triển ứng dụng Web",
    }),
    "ai_data": ("AI & khoa học dữ liệu", "AI/Data", {
        "xac_suat_thong_ke": "Xác suất thống kê",
        "tri_tue_nhan_tao": "Trí tuệ nhân tạo",
        "hoc_may": "Học máy",
    }),
    "mang_bao_mat": ("Mạng & an toàn thông tin", "Network/Security", {
        "mang_may_tinh": "Mạng máy tính",
        "he_dieu_hanh": "Hệ điều hành",
        "an_toan_thong_tin": "An toàn và bảo mật thông tin",
    }),
}
FEATURES = list(GROUPS)
SUBJECTS = {code: name for _, _, courses in GROUPS.values()
            for code, name in courses.items()}
SCORE_COLUMNS = list(SUBJECTS)
CAREERS = [v[1] for v in GROUPS.values()]
GROUP_NAMES = {k: v[0] for k, v in GROUPS.items()}
CAREER_BY_GROUP = {k: v[1] for k, v in GROUPS.items()}
ADVICE = {
    "lap_trinh": "Ôn cấu trúc dữ liệu, giải thuật và OOP; làm một dự án Python nhỏ.",
    "web_csdl": "Luyện SQL, thiết kế cơ sở dữ liệu và xây dựng một API hoặc website nhỏ.",
    "ai_data": "Ôn xác suất thống kê, Pandas và thử xây dựng một mô hình phân loại cơ bản.",
    "mang_bao_mat": "Ôn mô hình mạng, Linux và các nguyên tắc bảo mật hệ thống.",
}
EXAMPLE = dict(zip(SCORE_COLUMNS, [9, 8.5, 8.9, 7.5, 8, 7.3, 6.5, 7, 6.3, 6, 6.5, 6.1]))


def validate_scores(df):
    """Kiem tra 12 cot, du lieu so, khong rong va thuoc thang diem 0-10."""
    if df.empty:
        raise ValueError("File chưa có dữ liệu sinh viên.")
    if not df.columns.is_unique:
        raise ValueError("Tên cột không được trùng nhau.")
    missing = [c for c in SCORE_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("Thiếu cột điểm: " + ", ".join(missing))
    scores = df[SCORE_COLUMNS].apply(pd.to_numeric, errors="coerce")
    invalid = scores.isna() | ~np.isfinite(scores) | (scores < 0) | (scores > 10)
    if invalid.any().any():
        rows, cols = np.where(invalid.to_numpy())
        examples = [f"dòng dữ liệu {r+1}, cột {SCORE_COLUMNS[c]}" for r,c in zip(rows[:5], cols[:5])]
        raise ValueError("Điểm phải là số từ 0 đến 10, không bỏ trống. Kiểm tra " + "; ".join(examples) + ".")
    return scores.astype(float)


def group_scores(df):
    """Chuyen 12 mon thanh 4 dac trung: trung binh cong cua tung nhom."""
    scores = validate_scores(df)
    return pd.DataFrame({key: scores[list(courses)].mean(axis=1).round(2)
                         for key, (_, _, courses) in GROUPS.items()}, index=df.index)


def strongest_groups(row):
    return [g for g in FEATURES if row[g] == row[FEATURES].max()]


def weakest_groups(row):
    return [g for g in FEATURES if row[g] == row[FEATURES].min()]


def baseline_predictions(features):
    # Khi bang diem, idxmax chon nhom xuat hien truoc; UI van hien thi dong hang.
    return features[FEATURES].idxmax(axis=1).map(CAREER_BY_GROUP)


def analyze_students(df, model):
    """Tra ve bang ket qua de hien thi/xuat CSV, khong sua du lieu goc."""
    features = group_scores(df)
    result = pd.DataFrame(index=df.index)
    result["ma_sinh_vien"] = (df["ma_sinh_vien"].astype(str) if "ma_sinh_vien" in df.columns
                              else [f"SV{i+1:03d}" for i in range(len(df))])
    result = pd.concat([result, features], axis=1)
    result["diem_tb_12_mon"] = validate_scores(df).mean(axis=1).round(2)
    result["nhom_noi_bat"] = features.apply(lambda r: ", ".join(GROUP_NAMES[g] for g in strongest_groups(r)), axis=1)
    result["nhom_can_cai_thien"] = features.apply(lambda r: ", ".join(GROUP_NAMES[g] for g in weakest_groups(r)), axis=1)
    balanced = features.max(axis=1).eq(features.min(axis=1))
    result.loc[balanced, "nhom_noi_bat"] = "Bốn nhóm đồng điểm"
    result.loc[balanced, "nhom_can_cai_thien"] = "Không có nhóm thấp hơn"
    # Hiển thị tất cả hướng đồng hạng; quy tắc chọn 1 nhãn chỉ dùng để tính Accuracy.
    result["goi_y_theo_diem"] = features.apply(
        lambda r: " | ".join(CAREER_BY_GROUP[g] for g in strongest_groups(r)), axis=1)
    result["goi_y_mo_hinh"] = model.predict(features[FEATURES])
    return result


def read_csv_file(raw):
    """Đọc UTF-8, giữ mã SV dạng chuỗi, kiểm tra cấu trúc từng dòng CSV."""
    content = raw.decode("utf-8-sig")
    reader = csv.reader(io.StringIO(content, newline=""), strict=True)
    header = next(reader, [])
    if not header:
        raise ValueError("CSV chưa có dòng tiêu đề.")
    if len(header) != len(set(header)):
        raise ValueError("CSV có tên cột bị trùng.")
    records = []
    for row in reader:
        if not row:
            continue
        if len(row) != len(header):
            raise ValueError(f"Dòng {reader.line_num}: số cột không khớp tiêu đề.")
        records.append(row)
    return pd.DataFrame(records, columns=header)


def filter_results(result, career, search):
    """Lọc theo dự đoán AI và tìm mã sinh viên (không dùng biểu thức chính quy)."""
    filtered = result if career == "Tất cả" else result[result.goi_y_mo_hinh == career]
    if search:
        filtered = filtered[filtered.ma_sinh_vien.astype(str).str.contains(search, case=False, regex=False)]
    return filtered


def csv_export(df):
    """Xuất UTF-8 BOM; tránh mã SV được hiểu thành công thức trong Excel."""
    safe = df.copy()
    if "ma_sinh_vien" in safe.columns:
        safe["ma_sinh_vien"] = safe["ma_sinh_vien"].map(
            lambda x: "'" + x if isinstance(x, str) and x.lstrip().startswith(("=", "+", "-", "@")) else x)
    return safe.to_csv(index=False).encode("utf-8-sig")
