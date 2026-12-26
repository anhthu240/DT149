# Yêu cầu đề tài DT149 (chép nguyên văn từ `DT149.xlsx`)

> Chép tự động từ file Excel của giảng viên; file gốc nằm cùng thư mục.

**DT149**

**Dashboard quản trị an ninh cho hội đồng quản trị giả lập**

Xây dựng và đánh giá một nguyên mẫu/khung thực nghiệm về chuyển technical risks thành KPI, scenarios và decision options; tái lập có chọn lọc bài báo Q1 gần đây, sau đó bổ sung ít nhất một phân tích hoặc biến thể phù hợp với điều kiện môn học.

- Phạm vi: chuyển technical risks thành KPI, scenarios và decision options. Nêu rõ câu hỏi nghiên cứu, giả thuyết và đối tượng đánh giá.

- 1. Đọc và lập phiếu tái lập bài báo DOI 10.1093/cybsec/tyaf021: bài toán, giả định, pipeline, dữ liệu, metric và kết quả mục tiêu.

- Tài liệu nền: đọc bài báo chính “A strategic cybersecurity oversight framework: a boards imperative”, trích phương pháp, dữ liệu, metric và ít nhất 5 hạn chế/điểm cần tái lập.

- 2. Tải/chuẩn bị No mandatory dataset; ghi nguồn, giấy phép, phiên bản, checksum, schema và thống kê chất lượng dữ liệu.

- Dữ liệu: sử dụng No mandatory dataset. Ghi phiên bản/ngày tải, điều khoản sử dụng, checksum hoặc manifest; loại bỏ trùng lặp và ngăn rò rỉ train-test.

- 3. Tạo môi trường tái lập bằng Power BI/Excel/Python; khóa phiên bản, cấu trúc thư mục, seed và cấu hình phần cứng.

- Triển khai cốt lõi: define risk appetite, metrics, board scenarios, dashboard và decision exercise. Phải có baseline rõ ràng và ít nhất một biến thể/cải tiến hợp lý.

- 4. Thực hiện EDA/threat model; xác định leakage, class imbalance, privacy, trust boundary và tiêu chí thành công trước khi huấn luyện/triển khai.

- Thực nghiệm: tối thiểu 3 lần chạy hoặc cross-validation phù hợp; cố định seed; lưu cấu hình, log và artifact. Không chỉ báo cáo Accuracy.

- 5. Xây baseline và sau đó define risk appetite, metrics, board scenarios, dashboard và decision exercise; viết unit/integration/negative tests cho các trường hợp lỗi hoặc tấn công được phép.

- Đánh giá: decision time, KPI comprehension, traceability. Bắt buộc có phân tích lỗi, độ ổn định, giới hạn và chi phí tính toán/triển khai.

- 6. Chạy ma trận thí nghiệm có kiểm soát, lưu raw results, thời gian, tài nguyên và tất cả tham số; không chọn kết quả tốt nhất một cách tùy tiện.

- Tái lập: mã nguồn sạch, requirements/environment lock, README chạy từ đầu, script tải/chuẩn bị dữ liệu và bảng ánh xạ kết quả với paper.

- 7. Tính decision time, KPI comprehension, traceability; so sánh baseline/paper khi có thể, kiểm định hoặc confidence interval, phân tích lỗi và ablation.

- Báo cáo: 20-30 trang hoặc theo quy định giảng viên; mô tả đóng góp riêng, không tuyên bố vượt paper nếu chưa có kiểm định phù hợp.

- 8. Đóng gói demo, mã nguồn, dữ liệu dẫn xuất hợp pháp, báo cáo, slide/video ngắn và hướng dẫn tái lập; làm sạch secret và dữ liệu cá nhân trước khi nộp.

- Ràng buộc an toàn/đạo đức: chỉ thao tác trên dữ liệu công khai, máy ảo/container và hệ thống do nhóm sở hữu hoặc được cho phép; không quét/tấn công mục tiêu thật.
