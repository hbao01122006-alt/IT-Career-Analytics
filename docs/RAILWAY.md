# Triển khai IT Career Analytics lên Railway

1. Giải nén, mở thư mục chứa `Dockerfile`, `app.py`, `requirements.txt` trong VS Code.
2. Tạo repository GitHub riêng tư, rỗng. Đẩy toàn bộ mã nguồn lên nhánh main (không đẩy .venv, .env hoặc mật khẩu).
3. Railway: New Project > Deploy from GitHub repo, chọn repository. Nếu chưa có quyền, cấp quyền cho ứng dụng Railway trong GitHub.
4. Trong service > Variables, đặt CAREER_USERNAME và CAREER_PASSWORD. Chọn mật khẩu riêng đủ mạnh; không đưa vào repository. Dockerfile yêu cầu cả hai biến. Redeploy sau khi thêm biến nếu cần. Không đặt PORT nếu Railway đã cấp tự động. Không đặt Start Command tùy chỉnh; Dockerfile đã có CMD.
5. Service > Settings > Networking > Public Networking > Generate Domain. Nếu hỏi target port, dùng cổng ứng dụng được ghi trong Deploy Logs (PORT). Có thể cấu hình Healthcheck Path là /_stcore/health trong Settings > Deploy.
6. Mở link HTTPS, chọn **Trải nghiệm với tư cách khách**, thử phân tích cá nhân, CSV, huấn luyện và đánh giá. Dùng dữ liệu mô phỏng, không tải dữ liệu cá nhân thật lên bản demo công khai.

Local: `python start.py` (tài khoản demo mặc định không đổi). Railway: dùng Dockerfile, không chạy start.py. Không cần database hoặc API key. Mô hình gốc và dữ liệu có sẵn; thực nghiệm không ghi đè chúng. Railway có hạn mức tài nguyên; xem Metrics nếu tiến trình hết RAM hoặc quá tải. Gói miễn phí có thể ngủ hoặc hết credit; kiểm tra link trước buổi bảo vệ.

Chọn **Thoát chế độ khách** để trở về màn hình đầu, sau đó kiểm tra đăng nhập bằng tài khoản đã cấu hình. Mọi người có đường dẫn đều có thể dùng năm trang qua chế độ khách. Giảng viên không cần nhận mật khẩu.
