# IT Career Analytics — Learning & Career Lab

Đồ án chuyên ngành: Xây dựng hệ thống phân tích năng lực học tập và hỗ trợ định hướng nghề nghiệp cho sinh viên CNTT.

Hoàng Gia Bảo · 24CNTT2 · GVHD: TS. Phạm Anh Phương.

## Chạy bằng VS Code (Windows)

1. Giải nén ZIP vào thư mục mới, mở thư mục chứa `start.py` bằng File → Open Folder.
2. Cài Python 3.12 (khuyến nghị) nếu chưa có. Mở Terminal → New Terminal.
3. Chạy `python start.py`. Lần đầu cần Internet để tạo môi trường ảo và cài thư viện.
4. Mở địa chỉ Local URL, mặc định http://localhost:8501.
5. Chọn **Trải nghiệm với tư cách khách** hoặc đăng nhập demo cục bộ bằng `sinhvien` / `Demo@123`. Dừng app bằng Ctrl+C.

## Truy cập khi chấm đồ án

Mở đường dẫn Railway và chọn **Trải nghiệm với tư cách khách** ngay dưới nút Đăng nhập. Khách dùng được cả năm trang, bao gồm tải CSV và huấn luyện thử. Chọn **Thoát chế độ khách** ở thanh bên để xóa trạng thái phiên và về màn hình đầu.

Đây là bản demo công khai. Bất kỳ ai có đường dẫn đều có thể dùng các chức năng trên. Chỉ sử dụng dữ liệu mô phỏng. Tài khoản cấu hình bằng `CAREER_USERNAME` và `CAREER_PASSWORD` vẫn đăng nhập được. Chế độ khách có cờ riêng, không sử dụng mật khẩu của tài khoản. Không cần API key.

## Năm trang chính

- Tổng quan: mục tiêu, luồng nghiên cứu, kết quả mẫu, truy cập nhanh.
- Phân tích cá nhân: 12 môn, 4 điểm nhóm, biểu đồ cột/Radar, đối chiếu hai dự đoán, giải thích và khuyến nghị.
- Phân tích dữ liệu: khám phá 600 mẫu huấn luyện (thống kê, histogram, tương quan 12 môn), phân tích CSV danh sách và xuất kết quả.
- Huấn luyện mô hình: chọn DT/RF, chỉnh độ sâu/số cây, fit thật trên 480 mẫu; đánh giá 5-fold CV, so sánh cấu hình, biểu đồ cây và feature importance. Không ghi đè mô hình gốc.
- Đánh giá mô hình: test cố định 120 mẫu, Accuracy, confusion matrix, classification report, kiểm định chéo, đối chứng điểm cao nhất.

## Demo trong hai phút

1. Trong **Tổng quan**, chọn mẫu 01 rồi bấm **Áp dụng hồ sơ mẫu**. Nhóm lập trình đạt 8,80 và nhóm mạng đạt 6,20. Phần nhận xét nêu chênh lệch 2,60 điểm và gợi ý bài tập môn Mạng máy tính.
2. Trở lại **Tổng quan** và áp dụng mẫu 05. Bốn nhóm đều đạt 7,50 nên không có hướng ưu tiên. Hai dự đoán chỉ minh họa cách phân loại của mô hình.
3. Trong **Phân tích dữ liệu**, tải CSV minh họa 4 tình huống rồi nhập lại tệp. Ba dòng đủ điểm được dự đoán. Dòng DEMO06 có điểm 0 hợp lệ và thiếu 3 môn nên chưa dự đoán. Chọn **Xuất toàn bộ kết quả** để xem cột `nhan_xet`.

Nhận xét trong `core/feedback.py` dùng quy tắc so sánh trung bình bốn nhóm. Bài tập minh họa ứng với một môn có điểm thấp nhất trong các nhóm có trung bình thấp nhất. Khi nhiều môn cùng điểm, ứng dụng chọn môn đầu tiên theo thứ tự hiển thị. Hai mô hình học máy dự đoán riêng, độc lập với nhận xét.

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


## Deploy Railway

Xem `docs/RAILWAY.md`. Dockerfile dung Python 3.12, cai thu vien luc build, chay Streamlit tren 0.0.0.0 va PORT cua Railway. Dat ca CAREER_USERNAME va CAREER_PASSWORD trong Variables truoc khi deploy. Khong can sua `start.py` khi chay local.
