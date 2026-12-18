# Hiểu mã nguồn đồ án

## 1. Bài toán

Input: 12 điểm hoặc CSV. Output: bốn điểm năng lực, biểu đồ, dự đoán của hai bộ phân lớp và khuyến nghị học tập. Đăng nhập demo chỉ là giao diện truy cập.

## 2. Dữ liệu — ml/generate_data.py

SEED=42, N_PER_CLASS=150. 4 lớp: Software Developer, Web/Backend Developer, AI/Data, Network/Security. Chọn nhãn trước rồi sinh mức học lực chung, độ lệch từng nhóm và nhiễu từng môn; dùng np.clip giới hạn 0–10. Đây là mô phỏng, không phải 600 sinh viên thật. CSV có mã mẫu, 12 điểm, 4 điểm nhóm và nhãn. Nhãn là biến y, không phải đặc trưng X.

## 3. Tiền xử lý — core/preprocessing.py, core/profile_tools.py

`group_scores`: validate_scores rồi mean(axis=1) theo ba môn mỗi nhóm. Ví dụ nhóm lập trình (9 + 8.5 + 8.9)/3 = 8.8. Bộ điểm mẫu cho X=[8.8,7.6,6.6,6.2]. Nếu thiếu môn, summarize chỉ tính trung bình môn đã học, không gọi ML. `batch_with_missing` phân tích CSV và chỉ dự đoán dòng đủ điểm. Điểm 0 không phải điểm thiếu. `career.py` xếp hạng theo điểm nhóm và đưa ra gợi ý cố định, không phải ML.

## 4. Huấn luyện — ml/train_model.py

`valid_training_data` kiểm tra nhãn, mã mẫu, tính X/y. `train_test_split(test_size=.2,random_state=42,stratify=y)` chia 480/120; mỗi lớp 120 train, 30 test. `fit(X_train,y_train)` học; `predict(X_test)` dự đoán; `accuracy_score` so sánh y_test với dự đoán. Joblib lưu model gốc, JSON lưu kết quả đánh giá.

Decision Tree dùng Gini = 1 − tổng bình phương tỷ lệ lớp. Chọn điều kiện giảm độ hỗn tạp, từ gốc tới lá. Cấu hình max_depth=6, min_samples_leaf=4. Random Forest dùng 100 cây, max_depth=8, min_samples_leaf=2; nhiều cây học trên mẫu bootstrap, xét tập con đặc trưng tại mỗi lần chia. Scikit-learn lấy trung bình phân bố lớp, không chỉ đếm phiếu. `tree_path` và `forest_votes` trong profile_tools giải thích kết quả thực tế.

## 5. Thực nghiệm — ml/experiments.py

`training_partition` tái tạo đúng 480 mẫu train. `experiment` tạo model theo tham số, thực hiện StratifiedKFold 5-fold (384 train/96 validation mỗi fold), rồi fit toàn bộ 480 mẫu để tính Train Accuracy. Kết quả có CV trung bình, độ lệch chuẩn, Train − CV. Không dùng 120 test để chọn tham số, không ghi đè model gốc. `compare_configs` chạy bốn độ sâu DT hoặc ba số cây RF trên cùng các fold. Trang huấn luyện lưu kết quả trong session, trang đánh giá hiển thị cấu hình gốc đã lưu.

Kết quả thực nghiệm thực tế trên 480 train:

| DT max_depth | Train | CV |
|---|---:|---:|
| 3 | 59,58% | 55,00% |
| 6 | 76,46% | 64,38% |
| 10 | 85,00% | 62,71% |
| None | 85,83% | 62,71% |

Cây sâu hơn học train tốt hơn nhưng CV giảm ở sâu 10 so với sâu 6: dấu hiệu overfitting. Không khẳng định chắc chắn chỉ từ một thí nghiệm.

| RF số cây (depth=8) | Train | CV |
|---|---:|---:|
| 50 | 90,63% | 71,88% |
| 100 | 91,46% | 71,88% |
| 200 | 90,63% | 72,50% |

Thêm cây không đảm bảo cải thiện mạnh; cần cân nhắc chi phí tính toán. Các thử nghiệm chỉ trên dữ liệu mô phỏng.

## 6. Đánh giá — model metrics

Accuracy = số đúng / tổng mẫu. DT 76/120 = 63,33%; RF 88/120 = 73,33%; quy tắc điểm cao nhất 92/120 = 76,67%. Confusion Matrix: hàng là nhãn, cột là dự đoán; đường chéo là đúng. Precision: trong dự đoán lớp, tỷ lệ đúng. Recall: trong mẫu thực thuộc lớp, tỷ lệ tìm đúng. F1 là trung bình điều hòa Precision và Recall. CV 5-fold trên train, test riêng. Feature Importance của cây là đóng góp vào giảm impurity, không phải quan hệ nhân quả.

Câu hỏi khó: vì sao dùng ML khi đối chứng tốt hơn? Vì mục tiêu nghiên cứu, triển khai và so sánh. Đặc điểm sinh dữ liệu mô phỏng khiến quy tắc đơn giản hiệu quả; chưa chứng minh ML tốt hơn. Muốn đánh giá thực tế cần dữ liệu ẩn danh và nhãn đáng tin cậy.

## 7. Phân tích dữ liệu và giao diện

`ui/data_analysis.py`: describe thống kê trung bình, độ lệch chuẩn, min/max; histogram cho phân bố; corr tính Pearson 12 môn. r thuộc [-1,1]; dấu thể hiện chiều tuyến tính, độ lớn thể hiện mức liên hệ; không chứng minh nhân quả. `ui/training_page.py`: gọi experiment và compare_configs. `app.py`: điều phối năm trang. `ui/login.py` và `core/auth.py`: kiểm tra tài khoản demo, lưu trạng thái session, đăng xuất xóa session. `ui/charts.py`: vẽ cột, Radar, confusion matrix, tương quan và cây thực tế. `ui/ui_style.py`: CSS, banner, sidebar. Không cần học thuộc CSS.
