# Demo chấm chéo (khoảng 7 phút)

Mở website trên Railway hoặc chạy `python start.py` ở máy cá nhân. Chọn **Trải nghiệm với tư cách khách**. Có thể tải CSV minh họa ngay trên trang Phân tích dữ liệu. Chỉ dùng dữ liệu mô phỏng.

1. Tổng quan (30s): mục tiêu, 600 mẫu mô phỏng, 12 môn, 4 nhóm, hai mô hình. Ảnh: 01_TongQuan.png.
2. Phân tích dữ liệu (1 phút): mở mục khám phá dữ liệu huấn luyện, xem histogram và tương quan 12 môn. Tải `data/sample_students.csv`, xem thống kê và kết quả. Ảnh: 02_PhanTichDuLieu.png.
3. Huấn luyện mô hình (2 phút): chọn Decision Tree, sâu 6, bấm Huấn luyện mô hình. Giải thích Train, CV và tập test giữ riêng. Bấm Chạy thực nghiệm so sánh, nhận xét sâu 3/6/10/None; xem cây và Gini. Ảnh: 03_HuanLuyen.png. Mô hình thử không ghi đè model gốc.
4. Đánh giá mô hình (1 phút): DT 63,33%, RF 73,33%, đối chứng 76,67%; giải thích confusion matrix. Nói rõ dữ liệu mô phỏng và ML chưa tốt hơn đối chứng. Ảnh: 04_DanhGia.png.
5. Phân tích cá nhân (2 phút): áp dụng mẫu Software, giải thích (9+8.5+8.9)/3=8.8 và vector [8.8,7.6,6.6,6.2], biểu đồ Radar, hai dự đoán, mở đường đi Decision Tree, khuyến nghị học tập. Thay điểm hoặc thử hồ sơ thiếu môn. Ảnh: 05_CaNhan.png.
6. Kết luận (30s): đóng góp là pipeline xử lý, huấn luyện, thực nghiệm và ứng dụng; hạn chế dữ liệu mô phỏng, hướng phát triển thu thập dữ liệu thật tự nguyện/ẩn danh. Chọn **Thoát chế độ khách** hoặc **Đăng xuất** tùy cách truy cập.

Khi demo lỗi hoặc thiếu thời gian, dùng kết quả mô hình gốc trên trang Đánh giá. Không cần trình bày CSS hay chức năng ngoài đề tài.
