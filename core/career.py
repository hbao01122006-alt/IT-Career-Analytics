"""Xếp hạng theo điểm nhóm và tạo lộ trình học tập (không phải mô hình AI)."""
from core.preprocessing import FEATURES, GROUPS, GROUP_NAMES, CAREER_BY_GROUP, SUBJECTS

# Lộ trình tĩnh, dễ sửa và dễ giải thích khi bảo vệ.
ROADMAPS = {
    "lap_trinh": ("Xây dựng, kiểm thử và bảo trì phần mềm.", [
        "Củng cố cú pháp Python, OOP và cách chia chương trình thành hàm.",
        "Luyện cấu trúc dữ liệu, giải thuật và sử dụng Git.",
        "Viết ứng dụng quản lý nhỏ, lưu dữ liệu và viết kiểm thử."]),
    "web_csdl": ("Xây dựng website, API và quản lý dữ liệu.", [
        "Luyện SQL, khóa chính/khóa ngoại và thiết kế cơ sở dữ liệu.",
        "Học HTTP, HTML/CSS và cách xây dựng API với Python.",
        "Xây dựng ứng dụng CRUD nhỏ kết nối cơ sở dữ liệu."]),
    "ai_data": ("Xử lý dữ liệu, phân tích và xây dựng mô hình học máy.", [
        "Ôn xác suất thống kê, NumPy và Pandas.",
        "Tập trực quan hóa và huấn luyện mô hình phân loại với Scikit-learn.",
        "Thực hiện một dự án dữ liệu có tập kiểm thử và báo cáo kết quả."]),
    "mang_bao_mat": ("Quản trị mạng, hệ thống và an toàn thông tin.", [
        "Ôn TCP/IP, địa chỉ IP, DNS và các lệnh mạng cơ bản.",
        "Thực hành Linux và phân quyền trong môi trường thử nghiệm.",
        "Xây dựng phòng lab nhỏ để kiểm tra cấu hình và ghi nhật ký hệ thống."]),
}


def rank_careers(row):
    """Xếp theo điểm trung bình giảm dần, các nhóm bằng điểm có cùng hạng."""
    ordered = sorted(FEATURES, key=lambda g: -float(row[g]))
    result = []
    for i, g in enumerate(ordered):
        score = float(row[g])
        rank = result[-1]["hang"] if i and score == result[-1]["diem"] else i + 1
        result.append({"hang": rank, "nhom": g, "ten_nhom": GROUP_NAMES[g],
                       "nghe_nghiep": CAREER_BY_GROUP[g], "diem": score})
    return result


def top_careers(row, limit=3):
    """Giữ cả nhóm đồng điểm ở ranh giới top 3; không loại tùy tiện."""
    ranked = rank_careers(row)
    return [item for item in ranked if item["hang"] <= limit]


def weakest_subjects(scores, group):
    """Môn thấp nhất trong nhóm; trả về tất cả nếu đồng điểm."""
    courses = GROUPS[group][2]
    lowest = min(float(scores[c]) for c in courses)
    return [SUBJECTS[c] for c in courses if float(scores[c]) == lowest]


def ranking_export(features):
    """Thêm danh sách xếp hạng vào CSV để so sánh với dự đoán AI."""
    return features.apply(lambda row: " | ".join(
        f'{item["hang"]}. {item["nghe_nghiep"]} ({item["diem"]:.2f}/10)'
        for item in top_careers(row)), axis=1)
