# IT Career Analytics — Learning & Career Lab

Đồ án chuyên ngành: Xây dựng hệ thống phân tích năng lực học tập và hỗ trợ định hướng nghề nghiệp cho sinh viên CNTT.

Hoàng Gia Bảo · 24CNTT2 · GVHD: TS. Phạm Anh Phương.

## Chạy bằng VS Code (Windows)

1. Giải nén ZIP vào thư mục mới, mở thư mục chứa `start.py` bằng File → Open Folder.
2. Cài Python 3.12 (khuyến nghị) nếu chưa có. Mở Terminal → New Terminal.
3. Chạy `python start.py`. Lần đầu cần Internet để tạo môi trường ảo và cài thư viện.
4. Mở địa chỉ Local URL, mặc định http://localhost:8501.
5. Đăng nhập demo: `sinhvien` / `Demo@123`. Dừng app bằng Ctrl+C.

Đăng nhập chỉ phục vụ demo cục bộ. Có thể đặt cả hai biến môi trường `CAREER_USERNAME`, `CAREER_PASSWORD` để thay tài khoản mặc định; không phải hệ thống tài khoản production. Không cần API Key.

## Năm trang chính

- Tổng quan: mục tiêu, luồng nghiên cứu, kết quả mẫu, truy cập nhanh.
- Phân tích cá nhân: 12 môn, 4 điểm nhóm, biểu đồ cột/Radar, đối chiếu hai dự đoán, giải thích và khuyến nghị.
- Phân tích dữ liệu: khám phá 600 mẫu huấn luyện (thống kê, histogram, tương quan 12 môn), phân tích CSV danh sách và xuất kết quả.
- Huấn luyện mô hình: chọn DT/RF, chỉnh độ sâu/số cây, fit thật trên 480 mẫu; đánh giá 5-fold CV, so sánh cấu hình, biểu đồ cây và feature importance. Không ghi đè mô hình gốc.
- Đánh giá mô hình: test cố định 120 mẫu, Accuracy, confusion matrix, classification report, kiểm định chéo, đối chứng điểm cao nhất.

## Mã nguồn

- `core/`: tiền xử lý, hồ sơ, xếp hạng nghề, xác thực, hồ sơ demo.
- `ml/generate_data.py`: sinh 600 mẫu mô phỏng.
- `ml/train_model.py`: mô hình gốc, chia train/test, đánh giá và lưu mô hình.
- `ml/experiments.py`: thực nghiệm tham số chỉ trên train/CV.
- `ui/`: giao diện, biểu đồ, `training_page.py`, `data_analysis.py`.
- `app.py`: điều phối năm trang; `start.py`: khởi động.
- `data/`, `models/`: CSV và mô hình gốc.
- `docs/`: hướng dẫn học, demo và kết quả kiểm thử.
- `tests/`, `project_checks/`: kiểm thử và chẩn đoán.

Bản này loại bỏ mã chatbot, khảo sát sở thích, lưu lịch sử, mô phỏng điểm và các kiểm thử tương ứng. Không sử dụng API bên ngoài. Khuyến nghị học tập đơn giản theo nhóm điểm được giữ lại vì thuộc mục tiêu đề tài.

## Kiểm thử

`python start.py --check` kiểm tra môi trường và mô hình. `python start.py --test` chạy kiểm thử logic. `python start.py --test-ui` chạy Streamlit AppTest; đây không phải kiểm tra giao diện bằng mắt. Có thể dùng `python start.py --port 8502` nếu trùng cổng. `python start.py --dark` bật giao diện tối.

## Giới hạn nghiên cứu

600 mẫu là dữ liệu tổng hợp bằng NumPy, nhãn nghề nghiệp được tạo trước khi sinh điểm, không phải kết quả nghề nghiệp thật. Mô hình gốc dùng 480 train, 120 test (seed 42, stratify); các thử nghiệm tham số chỉ dùng train/CV. Không thay đổi dữ liệu để tăng Accuracy. Quy tắc điểm cao nhất đạt 76,67%, DT 63,33%, RF 73,33% trên test mô phỏng. Không kết luận ML tư vấn nghề nghiệp tốt hơn quy tắc, hay có khả năng tư vấn chính xác trong thực tế. Tính tương quan và feature importance không chứng minh nhân quả. Dữ liệu thiếu không tự điền và không chạy ML khi thiếu môn.

Đã chạy 62/62 kiểm thử logic trong môi trường bàn giao; không cài được Streamlit tại đây nên cần xác nhận giao diện và AppTest trên Windows. Mã nguồn và dữ liệu đều có trong ZIP; chưa làm báo cáo Word hoặc slide.

## Deploy Railway

Xem `docs/RAILWAY.md`. Dockerfile dung Python 3.12, cai thu vien luc build, chay Streamlit tren 0.0.0.0 va PORT cua Railway. Dat ca CAREER_USERNAME va CAREER_PASSWORD trong Variables truoc khi deploy. Khong can sua `start.py` khi chay local.
