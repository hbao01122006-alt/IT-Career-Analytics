# Học nhanh đồ án trong 60 phút

| Phút | File / chủ đề |
|---:|---|
| 10 | `ml/generate_data.py`: 600 mẫu, 4 nhãn, sinh điểm ngẫu nhiên có xu hướng theo nhãn. |
| 10 | `core/preprocessing.py`: điểm 0–10, 12 môn → 4 trung bình nhóm. |
| 15 | `ml/train_model.py`: train/test, Decision Tree, Random Forest, fit/predict/accuracy. |
| 10 | `ml/experiments.py`: thay max_depth, n_estimators; 5-fold CV chỉ trên train, không chọn cấu hình theo test. |
| 5 | `core/profile_tools.py`, `core/career.py`: điểm thiếu, giải thích dự đoán, xếp hạng theo điểm. |
| 10 | Demo năm trang, xem `DEMO.md`. |

Nhớ: 600 mẫu mô phỏng → 480 train / 120 test, 4 đặc trưng, 4 lớp. DT 63,33%; RF 73,33%; đối chứng 76,67%. Mục tiêu là thử nghiệm và so sánh, không tuyên bố xác định nghề nghiệp thực tế.

Không cần học sâu CSS, Plotly, xử lý file mô hình hay kiểm thử. Không có chatbot/khảo sát/lịch sử trong bản này.
