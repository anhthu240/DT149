# Thực nghiệm kỹ thuật v2 DT149 – tổng hợp 3 run

- Protocol `DT149-TECH-EVAL-2` v1.0 (SHA-256 `cbe1fd25a66d2060…`, khóa trước khi chạy)
- Seed: [149, 150, 151] · PID: [8560, 7872, 25152] · Python 3.13.2 · Windows-11-10.0.26200-SP0
- **Không có người tham gia.** Không đo Decision Time, KPI Comprehension, Traceability của người. Thời gian dưới đây là thời gian máy.
- D3 và D4 là dữ liệu **tổng hợp**, không phải dữ liệu LAB.

## Kết quả theo giả thuyết

| Giả thuyết | Tiêu chí (khóa trước) | Kết quả |
|---|---|---|
| TH6 | D1 và D2: tập (port, tên dịch vụ) từ XML = từ .gnmap (bỏ dấu '?' nhận diện không chắc của .gnmap, ghi nhận riêng); KPI-1, KPI-2 tính từ .gnmap = pipeline cho cả 3 policy. (100% khớp, mọi run) | **ĐẠT** |
| TH7 | D3: KPI-1, KPI-2, trạng thái R-S03, khuyến nghị và danh sách port KPI-1 của pipeline = đáp án từ bảng nhãn viết tay, cho 3 policy. (100% (300 scan × 3 policy × 3 run)) | **ĐẠT** |
| TH8 | 200 lần sửa 1 byte ngẫu nhiên và 100 lần cắt cụt ngẫu nhiên trên bản sao D1: tỷ lệ lần bị phát hiện (integrity khác OK, hoặc parser báo lỗi). Lần nào không bị phát hiện thì ghi lại để phân tích. (100% mỗi run) | **ĐẠT** |
| TH9 | D4: median thời gian dựng Decision Brief (policy 1.2) với 1000 port mở. (< 1 s; báo cáo cả đường cong theo kích thước) | **ĐẠT** |

## E1 – Hai lần quét LAB thật, đối chiếu với file .gnmap

| Dữ liệu | Port mở XML / .gnmap | Port + dịch vụ khớp | Policy | KPI-1 | KPI-2 | Khuyến nghị | Khớp .gnmap |
|---|---|---|---|---|---|---|---|
| D1 `dt149_s03_official_20261020.xml` | 24 / 24 | có | 1.0 | 3 | 91.67 | O2 | có |
| D1 `dt149_s03_official_20261020.xml` | 24 / 24 | có | 1.2 | 6 | 91.67 | O2 | có |
| D1 `dt149_s03_official_20261020.xml` | 24 / 24 | có | 1.3 | 7 | 91.67 | O2 | có |
| D2 `dt149_nmap_initial.xml` | 23 / 23 | có | 1.0 | 3 | 91.3 | O2 | có |
| D2 `dt149_nmap_initial.xml` | 23 / 23 | có | 1.2 | 6 | 91.3 | O2 | có |
| D2 `dt149_nmap_initial.xml` | 23 / 23 | có | 1.3 | 7 | 91.3 | O2 | có |

D1: .gnmap đánh dấu nhận diện không chắc (`?`): [[513, 'login']]. Finding KPI-1 có độ tin cậy thấp (method=table hoặc conf < 7): 513/login (table, conf 3); KPI-1 (1.2) nếu loại chúng: 5. Giống nhau ở mọi run: có.

D2: .gnmap đánh dấu nhận diện không chắc (`?`): [[25, 'smtp'], [513, 'login']]. Finding KPI-1 có độ tin cậy thấp (method=table hoặc conf < 7): 513/login (table, conf 3); KPI-1 (1.2) nếu loại chúng: 5. Giống nhau ở mọi run: có.

## E2 – Dữ liệu tổng hợp có đáp án dựng sẵn (bảng nhãn viết tay)

| Seed | Số scan | Khớp 1.0 | Khớp 1.2 | Khớp 1.3 | EXCEEDED / WITHIN / không có port mở (1.2) | Quyết định 1.0 ≠ 1.2 | 1.2 ≠ 1.3 | closed/filtered | trùng | http+ssl | không có thẻ service |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 149 | 300 | 300 | 300 | 300 | 203 / 94 / 3 | 9 | 1 | 1131 | 77 | 88 | 342 |
| 150 | 300 | 300 | 300 | 300 | 209 / 84 / 7 | 12 | 1 | 1115 | 69 | 87 | 323 |
| 151 | 300 | 300 | 300 | 300 | 209 / 83 / 8 | 9 | 3 | 1091 | 65 | 81 | 354 |

## E3 – Sửa ngẫu nhiên bản sao file D1

| Seed | Sửa 1 byte: phát hiện (SHA lưu / SHA tham chiếu) | Parser báo lỗi | KPI sẽ đổi nếu không kiểm SHA | Cắt cụt: phát hiện (SHA lưu / tham chiếu) | Parser báo lỗi |
|---|---|---|---|---|---|
| 149 | 200/200 · 200/200 | 143 | 3 | 100/100 · 100/100 | 100 |
| 150 | 200/200 · 200/200 | 143 | 1 | 100/100 · 100/100 | 100 |
| 151 | 200/200 · 200/200 | 151 | 4 | 100/100 · 100/100 | 100 |

## E4 – Chi phí theo số port mở (policy 1.2, dữ liệu tổng hợp)

| Port mở | Median theo run (ms) | Bộ nhớ đỉnh (MiB) |
|---|---|---|
| 24 | 28.5, 19.3, 12.8 | 0.1 |
| 100 | 70.7, 35.9, 30.2 | 0.24 |
| 500 | 191.2, 162.6, 139.5 | 1.1 |
| 1000 | 425.1, 359.9, 294.3 | 2.15 |
| 5000 | 3624.3, 3503.1, 3272.3 | 11.0 |

Biểu đồ: `charts/scaling.png`. Dữ liệu thô: `run_k.json`, `run_seed*_synthetic.jsonl` (đủ để dựng lại từng file XML tổng hợp).
