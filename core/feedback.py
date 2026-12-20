"""Nhận xét từ điểm học tập bằng quy tắc, độc lập với mô hình dự đoán."""
from core.preprocessing import FEATURES, GROUP_NAMES, CAREER_BY_GROUP, GROUPS, SUBJECTS

# Bài tập cụ thể để người học có thể bắt đầu từ môn cần củng cố.
PRACTICE = {
    "co_so_lap_trinh": "Viết hàm kiểm tra điểm hợp lệ và tính trung bình lớp.",
    "oop": "Tạo lớp SinhVien có phương thức tính điểm trung bình.",
    "ctdl_gt": "Cài đặt tìm kiếm nhị phân và thử với danh sách đã sắp xếp.",
    "co_so_du_lieu": "Vẽ sơ đồ liên kết giữa sinh viên, học phần và kết quả học tập.",
    "he_quan_tri_csdl": "Viết truy vấn SQL tính điểm trung bình theo lớp.",
    "phat_trien_web": "Tạo biểu mẫu nhập điểm và kiểm tra dữ liệu trước khi gửi.",
    "xac_suat_thong_ke": "Tính trung bình và độ lệch chuẩn của điểm một lớp.",
    "tri_tue_nhan_tao": "Mô tả từng bước tìm đường trên một đồ thị nhỏ.",
    "hoc_may": "Thử hai độ sâu của cây và so sánh kết quả kiểm định chéo.",
    "mang_may_tinh": "Vẽ sơ đồ mạng nhỏ và giải thích cách hai máy trao đổi dữ liệu.",
    "he_dieu_hanh": "So sánh cách hai thuật toán lập lịch xử lý cùng ba tiến trình.",
    "an_toan_thong_tin": "Lập bảng phân quyền cho sinh viên và giảng viên trong ứng dụng điểm.",
}


def point(value):
    return f"{value:.2f}".replace(".", ",")


def feedback(summary):
    """Chỉ so sánh bốn nhóm khi có đủ điểm. Điểm 0 vẫn hợp lệ."""
    if not summary["complete"]:
        missing = 12 - summary["n"]
        return {"title": "Hồ sơ chưa đủ điểm",
                "detail": f"Còn thiếu {missing} môn. Chưa thể so sánh bốn nhóm hoặc dự đoán.",
                "practice": "Bổ sung điểm các môn còn trống khi có kết quả."}
    groups = summary["groups"]
    high, low = max(groups.values()), min(groups.values())
    if high == low:
        return {"title": "Bốn nhóm đồng điểm",
                "detail": f"Cả bốn nhóm cùng đạt {point(high)}/10. Chưa có nhóm nổi trội hay thấp hơn các nhóm khác.",
                "practice": "Hãy thử một bài tập ở mỗi hướng và so sánh mức độ hứng thú của bạn."}

    best = [g for g in FEATURES if groups[g] == high]
    worst = [g for g in FEATURES if groups[g] == low]
    title = " · ".join(CAREER_BY_GROUP[g] for g in best)
    top_names = ", ".join(GROUP_NAMES[g] for g in best)
    bottom_names = ", ".join(GROUP_NAMES[g] for g in worst)
    detail = (f"{top_names} đạt điểm cao nhất ({point(high)}/10). "
              f"{bottom_names} thấp hơn {point(high-low)} điểm ({point(low)}/10).")
    scores = summary["scores"]
    courses = [c for g in worst for c in GROUPS[g][2]]
    minimum = min(scores[c] for c in courses)
    # Nếu nhiều môn bằng điểm, chọn một bài tập minh họa theo thứ tự môn.
    focus = next(c for c in courses if scores[c] == minimum)
    practice = f"{SUBJECTS[focus]} ({point(minimum)}/10) · {PRACTICE[focus]}"
    return {"title": title, "detail": detail, "practice": practice}


def feedback_text(summary):
    parts = feedback(summary)
    return f"{parts['detail']} {parts['practice']}"
