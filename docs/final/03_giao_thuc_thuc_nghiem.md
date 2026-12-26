# DT149 – Giao thức thực nghiệm (bài tập ra quyết định, HĐQT giả lập)

> Trạng thái: **công cụ sẵn sàng, CHƯA chạy với người tham gia.** Không có kết quả thực nghiệm nào trong repo.
> Bản máy đọc được (dùng bởi app và script phân tích): `experiments/protocol.json`. Câu hỏi: `experiments/tasks/S03.json`.

## 1. Câu hỏi nghiên cứu và giả thuyết

| RQ | Câu hỏi | Chỉ số | So sánh chính | So sánh phụ |
|---|---|---|---|---|
| RQ1 | Trình bày KPI, rủi ro, ngưỡng chấp nhận có giúp hiểu đúng tình trạng rủi ro hơn không? | comprehension_pct | B vs A | C vs A |
| RQ2 | Dashboard có giúp quyết định nhanh hơn mà không giảm chất lượng không? | decision_time_s (+ decision_quality làm điều kiện) | C vs A | B vs A |
| RQ3 | Khuyến nghị có giải thích và truy vết có giúp tìm lại căn cứ tốt hơn không? | traceability_pct | C vs B | C vs A |

H1: comprehension(B) > comprehension(A). H2: time(C) < time(A) và median decision_quality(C) ≥ A. H3: traceability(C) > traceability(B). H0 tương ứng: không khác biệt.

**Thay đổi so với thiết kế giữa kỳ:** giữa kỳ B = HĐQT đầy đủ, C = B bỏ truy vết. Cuối kỳ theo yêu cầu đề tài A/B/C tăng dần, nên C vs B đo cả gói "khuyến nghị + giải thích + truy vết".

## 2. Điều kiện so sánh

| Mức | Hiển thị | Không hiển thị |
|---|---|---|
| A – Baseline | File bằng chứng, SHA-256, lệnh quét, bảng dịch vụ mở, số dịch vụ theo tên, manifest | KPI, rủi ro, ngưỡng, khuyến nghị, truy vết |
| B | A + KPI-1/KPI-2 với ngưỡng và trạng thái, rủi ro R-S03, tác động kinh doanh, bối cảnh tài sản, phương án (không đánh giá) | Khuyến nghị, giải thích, truy vết |
| C | B + khuyến nghị và đánh giá từng phương án, chuỗi giải thích, truy vết L1–L4 tới SHA-256 và dòng XML, biên bản tải về | — |

Biến kiểm soát: cùng snapshot dữ liệu, cùng hướng dẫn chung (vai trò, câu hỏi HĐQT, phát biểu mức chấp nhận rủi ro có kèm tên Nmap, 3 phương án), cùng câu hỏi/đáp án, cùng thiết bị, cùng người điều phối, cùng giới hạn 10 phút. Người tham gia không thấy tên mức A/B/C.

## 3. Thiết kế và kiểm soát thứ tự / khác biệt kịch bản

- **Hiện tại: between-subjects.** Chỉ S03 có bằng chứng thật; làm 3 mức trên cùng kịch bản sẽ khiến người tham gia nhớ đáp án. Mỗi người làm 1 task. Nhóm được gán theo **khối 3 xáo trộn bằng seed 149** (`src/experiment/protocol.py`), nên sau mỗi 3 người, mỗi mức có đúng 1 người. Thứ tự gán tái lập được: `python -c "from src.experiment import protocol as P; print(P.assignment_table(P.load_protocol(), 9))"`.
- **Khi có ≥ 3 kịch bản READY: `design = within_latin`.** Mỗi người làm 3 task, thứ tự A/B/C theo 6 hoán vị (Williams cho 3 mức) nên mỗi mức xuất hiện đều ở mỗi vị trí; kịch bản xoay vòng để mỗi người không gặp lại kịch bản, và các cặp mức–kịch bản cân bằng. Phân tích dùng Wilcoxon theo cặp.
- Khác biệt độ khó giữa kịch bản: báo cáo chỉ số theo từng kịch bản trước khi gộp.

## 4. Quy trình một buổi

1. **Trước buổi đầu tiên (một lần): đã làm ngày 14/12/2026.** `DT149_DATA_SOURCE=xml python -m src.experiment.lock` → `experiments/answer_keys/S03.json` (đáp án, brief digest, SHA-256 bằng chứng, policy 1.2, hash của `policy.json`, `scenarios.json`, `protocol.json`, `tasks/S03.json`). Brief digest không chứa `finding_id` nên giống nhau khi đọc XML hay SQL Server đã đồng bộ. App **từ chối** buổi chính thức nếu chưa khóa, nếu dữ liệu/policy/file bằng chứng khác lúc khóa, hoặc nếu DB lệch policy (khi đó chạy với nguồn XML).
2. Người điều phối mở `streamlit run src/experiment_app.py`, nhập mã `P01…` theo thứ tự đến, đọc thông tin và hỏi đồng ý, tick xác nhận. Buổi thử dùng ô "pilot" (bị loại khỏi phân tích).
3. Người tham gia đọc **Hướng dẫn** (không tính giờ) rồi bấm **Bắt đầu task**.
4. Dashboard theo mức được gán hiện ra; người tham gia chọn phương án ở thanh bên và bấm **Gửi quyết định** → Decision Time.
5. **Phần 1** (5 câu hiểu rủi ro), dashboard vẫn mở.
6. **Phần 2** (4 câu truy vết + mức tự tin 1–5); thời gian phần này ghi riêng (trace_time_s).
7. App lưu 1 dòng vào `experiments/results/raw_results.jsonl`.
8. Ghi chú sự cố kỹ thuật (nếu có) vào sổ người điều phối; task bị gián đoạn được loại và ghi lý do.

Người điều phối không gợi ý; chỉ trả lời câu hỏi về cách dùng giao diện bằng câu chuẩn: "Bạn hãy dùng thông tin trên màn hình."

## 5. Đo lường và chấm điểm

| Chỉ số | Định nghĩa | Chấm |
|---|---|---|
| Decision Time | Bấm "Bắt đầu task" → "Gửi quyết định", đồng hồ đơn điệu của app | Giây; > 600 s ghi `timeout` |
| KPI Comprehension | C1 rủi ro chính · C2 trong/vượt ngưỡng · C3 số dịch vụ rủi ro cao · C4 tác động kinh doanh · C5 giai đoạn | Đúng = 1; % = đúng/5 × 100 |
| Traceability | T1 (L1) rủi ro mà phương án xử lý · T2 (L2) KPI căn cứ · T3 (L3) một port góp phần · T4 (L4) file bằng chứng gốc | Đúng = 1; % = đúng/4 × 100 |
| Decision Quality | So với quy tắc khuyến nghị đã khóa | 2 khuyến nghị · 1 chấp nhận tạm thời · 0 không khuyến nghị |
| Confidence | Likert 1–5 | Chỉ mô tả |

Đáp án C1–C3, C5, T1–T4 và phương án tham chiếu được **suy ra từ Decision Brief** lúc khóa (không viết sẵn số). C4 là đáp án định tính lấy từ `policy.risk.business_impact`. T4 chấp nhận file XML chính thức hoặc file `.nmap` cùng lần quét. C3 và T3 nhập số; khoảng trắng và dấu phẩy thập phân được chuẩn hóa.

**Lưu ý cho báo cáo:** C3 và T3 phụ thuộc danh sách dịch vụ rủi ro cao. Đáp án đã khóa theo baseline 1.2 (C3 = 6; T3 chấp nhận 21, 23, 512, 513, 514, 2121). Port 1524 (bindshell) **không** được tính là đúng vì biến thể 1.3 không phải baseline.

## 6. Phân tích và tiêu chí thành công (khóa trước)

`python -m src.experiment.analyze` → `experiments/results/analysis/analysis_<UTC>.md/.json`.

- Mô tả theo mức: n, median, IQR, mean cho cả 6 chỉ số.
- Mỗi giả thuyết: chênh lệch median, Cliff's δ, khoảng tin cậy bootstrap 95% (10 000 mẫu, seed 149), p-value Mann-Whitney một phía (between) hoặc Wilcoxon (within).
- **"Được hỗ trợ (thăm dò)"** khi đồng thời: đúng hướng, |δ| ≥ 0,33, CI không chứa 0; với H2 thêm điều kiện chất lượng. p-value chỉ báo cáo kèm.
- Phân tích lỗi: tỷ lệ sai theo từng câu và từng mức; trang người tham gia đã xem (`pages_visited`).
- Loại: bản ghi pilot, bản ghi sai schema; timeout được giữ nhưng báo cáo riêng.
- Yêu cầu tối thiểu: 3 run hợp lệ (đề tài). Khuyến nghị: 9 (3 người/mức). Với n nhỏ, kết quả chỉ mô tả, không khẳng định.

## 7. Dữ liệu, đạo đức, riêng tư

- Chỉ lưu mã người tham gia; không lưu họ tên, email. Bảng đối chiếu mã–người (nếu có) giữ ngoài repo.
- Không ghi vào SQL Server; bản ghi chỉ thêm vào cuối file JSONL, chặn trùng (người, kịch bản, mức).
- Mỗi bản ghi lưu: policy_version, brief_digest, answer_key_digest, app_build (hash mã nguồn), nguồn dữ liệu, seed, thiết kế.

## 8. Biểu mẫu cho người điều phối

**Lời giới thiệu (đọc nguyên văn):** "Bạn sẽ đóng vai một thành viên HĐQT, xem một màn hình báo cáo an ninh và chọn một trong ba phương án. Không có câu trả lời đúng sai về năng lực cá nhân; chúng tôi đánh giá màn hình báo cáo. Bài làm khoảng 15 phút. Chỉ mã người tham gia được lưu. Bạn có thể dừng bất cứ lúc nào."

**Sổ người điều phối (mỗi buổi):** mã · ngày giờ · thiết bị/trình duyệt · buổi thử hay chính thức · sự cố · ghi chú.

## 9. Mối đe dọa đến tính hợp lệ

Người đóng vai không phải HĐQT thật; mẫu nhỏ; một kịch bản; câu hỏi định tính C4 do nhóm soạn; người tham gia ở mức B/C có thể đọc được đáp án C4 trong phần tác động kinh doanh (đúng mục đích RQ1, nhưng làm chênh lệch lớn hơn); hiệu ứng người điều phối; Decision Time gồm cả thời gian làm quen giao diện.
