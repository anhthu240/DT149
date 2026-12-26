# DT149 ↔ Harel & Carmeli (2025): kế thừa, tự hiện thực hóa, hạn chế

DOI `10.1093/cybsec/tyaf021`. Số trang (p. X) theo bản in; chi tiết đầy đủ ở `docs/phase1/paper_replication_sheet.md`.

## 1. Thành phần kế thừa từ bài báo

| Thành phần | Nguồn | Vị trí trong DT149 |
|---|---|---|
| Strategic sensemaking: Scanning → Interpretation → Action | p. 2, Table 2 | Cấu trúc Decision Brief (`src/decision.py`), thanh S→I→A trên dashboard |
| 3 giai đoạn Routine / Under Attack / Recovery | p. 2–9, Table 2 | `scenario.phase`, `config/scenarios.json` |
| 2 vai trò HĐQT Controlling & Monitoring, Advising & Guidance | Table 1 (p. 3) | `scenario.board_role`, `decision_options[].board_role` |
| Key practice + key inquiry (ô Routine) | Table 2 (p. 5) | `src/framework.py → TABLE2_ROUTINE` (trích nguyên văn) |
| Tiêu chí tài sản: mức quan trọng, nhạy cảm, quy trình, tolerance | p. 4 | `policy.asset_context` |
| "Risk appetite" (vai trò Advising, Routine) | Table 1 (p. 3) | Ngưỡng KPI-1 |
| Nguyên tắc "what, not how" | p. 2, 9 | Tách trang HĐQT khỏi "Dữ liệu kỹ thuật" |
| Gợi ý đo "response time during simulated breaches" | p. 10 | Ý tưởng gốc của Decision Time |
| Gợi ý "simulations of breach scenarios" | p. 9 | Bài tập ra quyết định |

Toàn bộ nội dung kế thừa được gom ở `src/framework.py`.

## 2. Thành phần DT149 tự hiện thực hóa

| Thành phần | Vì sao bài báo không có | Vị trí |
|---|---|---|
| Bằng chứng lab Nmap + manifest SHA-256 | Bài báo dùng case thứ cấp, không có dữ liệu kỹ thuật | `data/raw/nmap/` |
| KPI-1, KPI-2, công thức, ngưỡng, phiên bản policy | Bài báo không có metric (L4) | `config/policy.json`, `src/risk_engine.py` |
| Quy tắc khuyến nghị O1/O2/O3 | Bài báo không cho quy tắc ra quyết định | `policy.recommendation_rule` |
| Chuỗi giải thích tự sinh từ giá trị | — | `decision.explain` |
| Evidence Traceability tới SHA-256 và dòng XML | Khoảng trống L7 | `src/evidence.py`, trang Truy vết |
| Đối chiếu DB ↔ policy ↔ evidence | — | `decision.check_consistency` |
| Phân tích độ nhạy theo phiên bản policy (1.0 lịch sử, 1.2 baseline, 1.3 biến thể bindshell) | — | `decision.sensitivity`, `policy.variants` |
| Kiểm chứng `init`/`ingest` trên DB thử nghiệm riêng | — | `src/sync_check.py` |
| Dashboard 3 mức A/B/C | Bài báo không nói về dashboard | `src/views.py` |
| Thực nghiệm 3 metric (Decision Time, Comprehension, Traceability) | Bài báo không kiểm định thực nghiệm (L1) | `src/experiment/`, `experiments/` |

## 3. Đã hoàn thành và dự kiến

| Ô khung (phase × vai trò) | Kịch bản | Trạng thái |
|---|---|---|
| Routine × Advising & Guidance | S03 | **Hoàn thành**, bằng chứng thật |
| Routine × Controlling & Monitoring | S01, S02 | Dự kiến; có giao thức, chưa có bằng chứng |
| Under Attack × cả hai | S02 (có điều kiện), S04 | Dự kiến |
| Recovery × cả hai | S04 | Dự kiến; được bằng chứng lab hỗ trợ yếu nhất |

Hiện DT149 tái hiện có chọn lọc **1/6 ô** của khung (1 phase × 1 vai trò). Đây không phải tái hiện toàn bộ khung.

## 4. Bảng ánh xạ kết quả với bài báo

| Mục tiêu tái hiện | Kết quả DT149 | Đối chiếu |
|---|---|---|
| R1 Khung S→I→A tổ chức thông tin | Đạt (S03) | Mọi trang HĐQT theo S→I→A |
| R2 Mỗi kịch bản có phase | Đạt cho S03, danh mục 4 kịch bản có phase | Under Attack/Recovery chưa có bằng chứng |
| R3 Kịch bản **và phương án** có vai trò | Đạt (đã bổ sung `board_role` cho O1–O3) | Controlling & Monitoring mới xuất hiện ở vai trò theo dõi sau quyết định |
| R4 Key inquiry làm câu hỏi định hướng | Đạt (ô Routine) | |
| R5 "What, not how" | Đạt: tầng HĐQT tách khỏi dữ liệu kỹ thuật | |
| Kết quả định lượng của bài báo | **Không có để so sánh**: bài báo không có kết quả số | DT149 không tuyên bố "tái lập kết quả" |
| Hiệu quả của khung với HĐQT | **Chưa đo**: chưa có người tham gia | Khi có, chỉ là bằng chứng thăm dò với người đóng vai |

## 5. Hạn chế

**Tác giả thừa nhận (p. 9):** L1 chưa kiểm định thực nghiệm; L2 dữ liệu thứ cấp; L3 khó quan sát quyết định thật của HĐQT.

**Khoảng trống DT149 xác định:** L4 không có metric vận hành; L5 thủ tục phân tích không đủ để tái lập; L6 thiên lệch chọn mẫu; L7 không chỉ cách chuyển bằng chứng kỹ thuật thành thông tin HĐQT; L8 điều chỉnh xuyên văn hóa chỉ là đề xuất.

**Hạn chế của chính DT149:**
- Chỉ 1 kịch bản, 1 tài sản lab (Metasploitable 2 cố ý chứa lỗ hổng), chỉ quét TCP top-1000 (`nmap -sV`), không quét UDP.
- Bối cảnh tài sản và tác động kinh doanh là **giả định kịch bản**; mức nhạy cảm và tolerance chưa xác định.
- Quy tắc khuyến nghị (1.1) và ánh xạ tên dịch vụ (1.2) được thêm **sau** official scan; đã ghi trong `policy_history`. Trạng thái và khuyến nghị không đổi giữa 1.0 và 1.2 (xem mục 4 của tổng kết).
- So sánh C vs B đo cả gói "khuyến nghị + giải thích + truy vết", không tách riêng truy vết.
- Người tham gia (khi có) là người đóng vai, mẫu nhỏ: kết quả chỉ mang tính thăm dò.
