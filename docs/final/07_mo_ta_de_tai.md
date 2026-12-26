# DT149 – Mô tả đề tài ngắn gọn (bản dễ đọc)

> Ngày 15/12/2026. Mọi con số trong file này lấy từ file bằng chứng XML và từ lần chạy thực nghiệm kỹ thuật `experiments/tech_eval/runs/20261215T060131Z/`. **Chưa có thực nghiệm với người tham gia**, nên Decision Time, KPI Comprehension và Traceability của người **chưa đo**.

## 1. Đề tài làm gì, nói trong 3 câu

Bài báo gốc (Harel & Carmeli, 2025, *Journal of Cybersecurity*, DOI [10.1093/cybsec/tyaf021](https://doi.org/10.1093/cybsec/tyaf021)) đề xuất một khung để Hội đồng quản trị (HĐQT) giám sát an ninh mạng theo 3 bước Scanning → Interpretation → Action, qua 3 giai đoạn Routine, Under Attack, Recovery, với 2 vai trò. Bài báo chỉ là khung lý thuyết, không có KPI, ngưỡng hay phép đo nào. DT149 biến một ô của khung (Routine) thành một hệ thống chạy được: lấy bằng chứng quét thật trong LAB, tính KPI theo ngưỡng đã khóa trước, đưa ra khuyến nghị cho HĐQT, và cho phép truy ngược từng con số về đúng dòng trong file gốc.

## 2. Luồng xử lý (pipeline)

```
VMware LAB (Kali → Metasploitable 2, mạng Host-only)
   │ Nmap 7.99 -sV, ngày 20/10/2026
   ▼
File XML + SHA-256 (data/raw/nmap/dt149_s03_official_20261020.xml)   ← nguồn dữ liệu chính
   │ parser Python (src/parsers/nmap_parser.py)
   ▼
24 finding = 24 port TCP đang mở trên 1 máy
   │ policy 1.2 đã khóa (config/policy.json)
   ▼
KPI-1 = 6 (vượt ngưỡng = 0) · KPI-2 = 91,67% (chưa có ngưỡng)
   │ quy tắc khuyến nghị
   ▼
R-S03 = VƯỢT mức chấp nhận → khuyến nghị O2 (khắc phục), O3 tạm chấp nhận, O1 không khuyến nghị
   │
   ├─► Dashboard A (chỉ kỹ thuật) / B (+ KPI, rủi ro) / C (+ khuyến nghị, truy vết)
   ├─► App thực nghiệm (đáp án khóa bằng hash)
   └─► Truy vết: phương án → rủi ro → KPI → finding → dòng XML + SHA-256
```

SQL Server DT149 thật **chỉ được đọc (SELECT)**. DB hiện vẫn lưu kết quả **policy 1.0, KPI-1 = 3**, **chưa đồng bộ** với policy 1.2 (người dùng không duyệt `init`/`ingest` ngày 15/12/2026). Demo và thực nghiệm dùng nguồn XML.

## 3. DT149 đã làm được gì (có bằng chứng)

| Hạng mục | Kết quả | Bằng chứng |
|---|---|---|
| Thu thập dữ liệu LAB | 1 lần quét chính thức, 24 port mở, 0 bản ghi trùng | `data/raw/nmap/`, `data/manifest/data_manifest.csv`, `data_quality.json` |
| KPI và mức chấp nhận rủi ro | KPI-1 = 6, ngưỡng = 0 khóa trước khi quét → VƯỢT | `config/policy.json`, `src/risk_engine.py` |
| Khuyến nghị cho HĐQT | O2, ổn định dưới cả 3 phiên bản policy | `src/decision.py`, `summary.md` của tech_eval |
| Truy vết bằng chứng | 30/30 lượt finding KPI-1 khớp dòng XML và SHA-256 (6 finding × 5 run) | tech_eval TH3a |
| Dashboard A/B/C | A 1 trang, B 3 trang, C 5 trang; C có đủ 4/4 mắt xích truy vết | `src/views.py`, ảnh trong `docs/final/screenshots/` |
| App thực nghiệm | Có phân nhóm, đồng hồ đơn điệu, đáp án S03 đã khóa | `src/experiment_app.py`, `experiments/answer_keys/S03.json` |
| Kiểm thử | 138 test: 137 PASS, 1 skip khi không có biến môi trường DB | `tests/` |

## 4. Làm thêm sau giữa kỳ

1. Sửa cách so khớp tên dịch vụ Nmap thành **policy 1.2** (exec/login/shell được Nmap đặt tên khác danh mục 1.0), giữ 1.0 làm mốc lịch sử và 1.3 (thêm bindshell 1524) làm biến thể độ nhạy.
2. Dashboard 3 mức A/B/C và trang truy vết đến từng dòng XML.
3. App thực nghiệm có giao thức khóa trước, đáp án khóa bằng hash, phiếu điều phối.
4. Lớp đọc DB chỉ SELECT, chặn mọi lệnh ghi; công cụ so lệch DB với policy.
5. **Thực nghiệm kỹ thuật tự động (15/12/2026):** giao thức khóa trước, 5 lần chạy độc lập, 7/7 giả thuyết kỹ thuật đạt (mục 5).
6. Data manifest, thống kê chất lượng dữ liệu, biểu đồ EDA (`python -m src.data_manifest`).
7. Kiểm tra DOI của tài liệu tham khảo trên Crossref và doi.org (`docs/final/doi_kiem_tra.csv`).

## 5. Thực nghiệm kỹ thuật (máy, không có người)

**Câu hỏi:** pipeline có tính KPI đúng, ổn định, truy vết được, phát hiện lỗi và đủ nhẹ không? Dashboard A/B/C khác nhau thế nào theo tiêu chí đo được bằng máy?

**Thiết kế:** giao thức `experiments/tech_eval/protocol.json` khóa trước bằng SHA-256 (`protocol.lock`); script từ chối chạy nếu giao thức bị sửa. Policy báo cáo là 1.2. Policy 1.0 là đối chứng (so khớp nguyên văn), 1.3 là phân tích độ nhạy. 5 lần chạy, mỗi lần là một tiến trình Python riêng. Pipeline tất định nên không cần seed; seed 149 chỉ dùng cho bootstrap.

| Giả thuyết | Tiêu chí khóa trước | Kết quả |
|---|---|---|
| TH1 KPI đúng | KPI pipeline = đếm độc lập bằng ElementTree, 100% | ĐẠT (15/15 cặp run × policy) |
| TH2 Ổn định | 1 digest / policy qua 5 run; trạng thái và khuyến nghị giống nhau giữa 3 policy | ĐẠT |
| TH3a Truy vết | 100% finding KPI-1 khớp dòng XML + SHA | ĐẠT (30/30) |
| TH3b Mắt xích A/B/C | A < B < C và C = 4/4 | ĐẠT (A 0/4, B 1/4, C 4/4) |
| TH3c Rò rỉ giữa điều kiện | A không lộ KPI/khuyến nghị, B không lộ khuyến nghị, số hiển thị = pipeline | ĐẠT (7 kiểm tra × 5 run) |
| TH4 Phát hiện lỗi | 8/8 lỗi tiêm F1–F8 | ĐẠT (5/5 run) |
| TH5 Chi phí | median < 1 s, bộ nhớ đỉnh < 50 MiB | ĐẠT (34,0 ms, 0,15 MiB với policy 1.2) |

| Policy | KPI-1 | Port tính vào | R-S03 | Khuyến nghị |
|---|---|---|---|---|
| 1.0 (đối chứng) | 3 | 21, 23, 2121 | VƯỢT | O2 |
| **1.2 (báo cáo)** | **6** | 21, 23, 512, 513, 514, 2121 | VƯỢT | O2 |
| 1.3 (độ nhạy) | 7 | thêm 1524 | VƯỢT | O2 |

**Đọc kết quả cho đúng:** sự khác nhau 3 → 6 → 7 là do định nghĩa trong policy, **không** chứng minh 1.2 "tốt hơn" 1.0. Đếm độc lập dùng chính văn bản policy nên chỉ kiểm tra code làm đúng policy, không kiểm tra policy đúng với thực tế. Với n = 5, khoảng tin cậy bootstrap gần như bằng min–max nên ít thông tin. Policy 1.0 luôn chạy đầu trong mỗi tiến trình nên thời gian của nó có thể bị cache nguội làm chậm hơn. Thời gian là **thời gian máy**, không phải thời gian ra quyết định của người.

## 5b. Thực nghiệm kỹ thuật vòng 2 (dữ liệu khác, đối chứng ngoài parser)

Giao thức `experiments/tech_eval2/protocol.json`, khóa trong `protocol.lock` (SHA `cbe1fd25…`) trước khi chạy. Kết quả lưu tại `experiments/tech_eval2/runs/20261215T080024Z/`, gồm 3 tiến trình riêng, seed 149, 150, 151. Script: `python -m src.tech_eval2`.

Tập dữ liệu:
- **D1**: quét chính thức.
- **D2**: quét thử, LAB thật, chưa dùng để đặt ngưỡng.
- **D3**: 300 scan tổng hợp mỗi run, có đáp án viết tay trong giao thức.
- **D4**: tổng hợp theo kích thước, 24 đến 5.000 port.

| Giả thuyết | Tiêu chí khóa trước | Kết quả |
|---|---|---|
| TH6 Đúng trên file LAB khác | XML khớp `.gnmap` (Nmap ghi riêng); KPI từ `.gnmap` = pipeline, 100% | ĐẠT. D1 24/24 port, D2 23/23; KPI-1 = 3 / 6 / 7 ở cả hai; KPI-2 lần lượt 91,67% và 91,30% |
| TH7 Đúng trên dữ liệu khác S03 | Tổng hợp = đáp án, 100% | ĐẠT: 2.700/2.700. Có nhánh WITHIN → O1 (94, 84, 83 scan theo policy 1.2) |
| TH8 Sửa file ngẫu nhiên | 100% bị phát hiện | ĐẠT: 600/600 lần sửa 1 byte, 300/300 lần cắt cụt |
| TH9 Chi phí theo kích thước | median 1.000 port < 1 s | ĐẠT: 294–425 ms, 2,15 MiB. 5.000 port mất 3,3–3,6 s |

Ghi nhận thêm (mô tả, không phải tiêu chí):
- Trong 600 lần sửa byte có 8 lần file vẫn đọc được nhưng KPI đổi; chỉ SHA-256 bắt được.
- Trên dữ liệu tổng hợp, quyết định của 1.0 khác 1.2 ở 9, 12 và 9 trên 300 scan; 1.2 khác 1.3 ở 1, 1 và 3 scan.

Giới hạn:
- `.gnmap` và XML sinh từ cùng một lần quét, nên chỉ kiểm tra parser, không kiểm tra Nmap.
- Đáp án viết từ văn bản policy.

Tham khảo thêm: threat model và kiểm tra dữ liệu ở `docs/final/08_threat_model_va_du_lieu.md`; nội dung cho báo cáo Word ở `docs/final/09_noi_dung_bao_cao.md`.

## 5c. Kiểm tra trực tiếp LAB ngày 18/12/2026, không dùng Nmap

**Mục đích:** kiểm tra độc lập với Nmap rằng trạng thái dịch vụ mà KPI đếm vẫn còn trên máy ảo thật, 59 ngày sau lần quét chính thức.

**Cách làm:**
- Trước khi bật máy, chụp snapshot `DT149_truoc_kiem_tra_20261218` cho VM `meta2` (MAC trùng với file quét) và Kali.
- Từ máy host qua mạng Host-only, mở kết nối TCP tới mọi port 1–65535 và đọc byte đầu tiên server gửi. Không đăng nhập, không gửi mật khẩu, không thay đổi gì trong máy ảo.
- Tiêu chí khóa trước trong `experiments/lab_verify*/protocol.json`. Script `src/lab_verify.py` từ chối chạy nếu IP nằm ngoài `192.168.182.0/24` hoặc MAC khác.
- Xong thì tắt máy ảo về trạng thái ban đầu.

| Tiêu chí | Đợt 1 (khóa trước, `experiments/lab_verify/runs/20261218T092317Z`) | Đợt 2 (bổ sung sau, khóa riêng, `experiments/lab_verify2/runs/20261218T100359Z`) |
|---|---|---|
| LV1 Đúng máy (MAC) | ĐẠT 3/3 | ĐẠT 3/3 |
| LV2 23 port cố định của D1 vẫn mở | KHÔNG ĐẠT: lượt 1 chỉ thấy 4 port vì VM đang khởi động; lượt 2–3 thấy 23/23 | ĐẠT 3/3 (30 port mở, giống nhau cả 3 lượt) |
| LV3 21, 23, 2121 xác minh được bằng byte của chính dịch vụ | KHÔNG ĐẠT: chờ 3 s chỉ nhận ra 21 (ftp) | KHÔNG ĐẠT: chờ 20 s nhận ra 21 (ftp) và 23 (telnet); 2121 (ProFTPD) không gửi gì trong 20 s |
| LV4 KPI-1 > 0 nên VƯỢT → O2 ở mọi lượt | KHÔNG ĐẠT: lượt 1 cho kết luận giả TRONG NGƯỠNG → O1 | ĐẠT 3/3 |

**Đọc kết quả:**
- Cả 6 port KPI-1 theo policy 1.2 (21, 23, 512, 513, 514, 2121) vẫn mở ở mọi lượt của đợt 2, nên trạng thái VƯỢT → O2 lặp lại được trên LAB.
- Theo luật đã khóa, chỉ 2/6 dịch vụ được xác minh bằng byte của chính dịch vụ (ftp 21, telnet 23).
- Port 512 và 514 trả về byte đầu `\x01` kèm thông báo lỗi, đúng kiểu báo lỗi của giao thức rexec/rsh. Luật khóa trước không có quy tắc cho kiểu trả lời này nên không tính. Đây là nhận xét sau khi xem dữ liệu.
- Port 1524 trả về dấu nhắc `root@metasploitable:/#` khi chưa đăng nhập. Điều này xác nhận độc lập phát hiện bindshell mà biến thể 1.3 đếm (không gửi lệnh nào).
- Có 7 port mở không có trong D1: 3632, 6697, 8787 và 4 port số cao (39093, 45725, 50308, 59017, có thể là RPC cấp động, chưa xác minh). Nmap mặc định chỉ quét 1.000 port phổ biến nên không thấy chúng. Theo quy ước số port, 3632 là distcc, 6697 là IRC, 8787 là dRuby. Không port nào trong số này thuộc danh mục rủi ro cao, nhưng nhận định này dựa trên quy ước, chưa xác minh.

**Phân tích sai sót:**
- Quét khi máy chưa khởi động xong cho kết luận sai O1. Đây là rủi ro quy trình đáng ghi vào báo cáo (xem `docs/final/10_ra_soat_quan_tri.md` mục 2).
- Đợt 2 đổi thiết lập sau khi đã thấy đợt 1, nên là bổ sung sau, không thay kết quả đợt 1.
- So sánh hai đợt với pipeline: `experiments/lab_verify2/so_sanh_hai_dot.png`.

**Chưa làm được:**
- Trạng thái "trong ngưỡng" và file Nmap mới. Cả hai cần đăng nhập vào VM, nên phải để người dùng làm (`docs/final/11_huong_dan_lab_trong_nguong.md`).

## 6. Còn thiếu (chưa làm)

1. **Thực nghiệm với người tham gia chưa chạy**: Decision Time, KPI Comprehension, Traceability của người chưa đo. App và đáp án đã sẵn sàng.
2. **Chỉ có kịch bản S03 (Routine).** S01, S02, S04 chưa có bằng chứng LAB nên chưa triển khai. Giai đoạn Under Attack và Recovery chưa có dữ liệu.
3. **DB thật chưa đồng bộ** (vẫn policy 1.0, KPI-1 = 3).
4. **Mục mở D2 (ngưỡng KPI-2) và D3 (tolerance) của policy: chưa chốt.** (Khác với tên tập dữ liệu D1–D4 ở mục 5b.)
5. Chỉ 2 file Nmap (chính thức + thử) trên 1 máy, cùng ngày 20/10/2026. Ngày 18/12/2026 đã kiểm tra lại LAB trực tiếp (mục 5c), nhưng chưa có file Nmap mới và chưa có trạng thái "trong ngưỡng" vì cần đăng nhập VM. Rubric ghi "No mandatory dataset".
6. Báo cáo Word chưa làm. Đã có video demo (`presentation/DT149_demo.mp4`, `.gif`); video dựng từ ảnh chụp app đang chạy, không phải quay màn hình liên tục và không có thuyết minh.
7. Thời gian dựng brief tăng nhanh hơn tuyến tính: 5.000 port mất khoảng 3,5 s (TH9 vẫn đạt ở 1.000 port).
8. Port 513 "login" chỉ được Nmap đoán theo số port (conf 3); bỏ nó thì KPI-1 = 5, khuyến nghị vẫn O2.

## 7. Ánh xạ yêu cầu trong file Excel (`docs/rubric/DT149.xlsx`)

PASS = đã làm và có bằng chứng · PARTIAL = làm một phần · NOT DONE = chưa làm.

| # | Yêu cầu trong Excel | Trạng thái | Bằng chứng / lý do |
|---|---|---|---|
| R1 | Phạm vi: chuyển rủi ro kỹ thuật thành KPI, kịch bản, phương án; có RQ, giả thuyết, đối tượng đánh giá | PASS | `docs/phase1/research_design_and_midterm_scope.md`, `experiments/protocol.json`, `experiments/tech_eval/protocol.json` |
| R2 | Đọc bài báo, trích phương pháp, dữ liệu, metric, ≥ 5 hạn chế | PASS | `docs/phase1/paper_replication_sheet.md` mục 14–18 (3 hạn chế tác giả nêu + 5 do DT149 nhận diện) |
| R3 | Dữ liệu: version/ngày, điều khoản, checksum/manifest, khử trùng, chống rò rỉ train-test | PASS | `data/manifest/data_manifest.csv`, `data_quality.json` (0 trùng), `official_sha256.txt`; không huấn luyện mô hình nên không có train/test; rò rỉ giữa điều kiện dashboard kiểm tra ở TH3c |
| R4 | Lõi: risk appetite, metric, kịch bản HĐQT, dashboard, bài tập quyết định; baseline rõ + ≥ 1 biến thể | PARTIAL | Đủ cho S03 (policy 1.2 baseline, 1.0 và 1.3 biến thể, dashboard A/B/C, app thực nghiệm). Chỉ 1/4 kịch bản |
| R5 | Thực nghiệm ≥ 3 lần hoặc CV; seed cố định; lưu config, log, artifact; không chỉ Accuracy | PASS (kỹ thuật) | v1: 5 run (`experiments/tech_eval/runs/20261215T060131Z/`); v2: 3 run, seed 149–151 (`experiments/tech_eval2/runs/20261215T080024Z/`); mỗi run lưu log, kết quả thô, bản sao giao thức và policy |
| R6 | Đánh giá: Decision Time, KPI Comprehension, Traceability | NOT DONE (người) / PARTIAL (máy) | Chưa có người tham gia, không báo cáo số liệu người. Truy vết kỹ thuật: TH3a 30/30, TH3b; trạng thái port của 6 finding KPI-1 kiểm tra lại trực tiếp trên LAB (mục 5c). Thời gian máy không thay cho Decision Time |
| R7 | Phân tích lỗi, độ ổn định, giới hạn, chi phí tính toán/triển khai | PASS | TH2, TH4 (F1–F8), TH5, TH8 (900 lần sửa file), TH9 (chi phí đến 5.000 port); finding độ tin cậy thấp 513; lỗi quy trình đo trên LAB (quét lúc khởi động → O1 sai; 2121 không gửi banner) ở mục 5c; giới hạn ở mục 5, 5b, 5c, 6 |
| R8 | Tái lập: code sạch, khóa requirements, README từ đầu, script chuẩn bị dữ liệu, bảng ánh xạ kết quả với bài báo | PASS | `requirements.txt`, `requirements-dev.txt`, `README.md`, `src/data_manifest.py`, `docs/final/02_anh_xa_bai_bao.md`, `MANIFEST.sha256` |
| R9 | Báo cáo 20–30 trang, nêu đóng góp riêng, không tuyên bố hơn bài báo khi chưa kiểm định | NOT DONE | Theo yêu cầu, chưa viết Word. Slide và file này không tuyên bố vượt bài báo |
| R10 | An toàn/đạo đức: chỉ dữ liệu công khai và VM được phép, không quét mục tiêu thật | PASS | Chỉ VM meta2 trên Host-only; script chặn IP ngoài `192.168.182.0/24` và MAC khác; snapshot trước khi bật; không đăng nhập, không thay đổi VM; không có dữ liệu cá nhân |
| B1 | Bước 1 – Replication sheet | PASS | `docs/phase1/paper_replication_sheet.md` |
| B2 | Bước 2 – Chuẩn bị dữ liệu (nguồn, giấy phép, version, checksum, schema, thống kê chất lượng) | PASS | `data/manifest/` |
| B3 | Bước 3 – Môi trường (khóa version, thư mục, seed, phần cứng) | PASS | `requirements*.txt`, mục "environment" trong `summary.json` |
| B4 | Bước 4 – EDA / threat model (rò rỉ, mất cân bằng lớp, riêng tư, trust boundary, tiêu chí thành công trước triển khai) | PASS | `docs/final/08_threat_model_va_du_lieu.md` (tài sản, trust boundary, STRIDE rút gọn, rò rỉ, mất cân bằng lớp, riêng tư, tiêu chí khóa trước), EDA `data/manifest/eda/`. Viết sau khi có dữ liệu, nhưng tiêu chí đã khóa trước từng thực nghiệm |
| B5 | Bước 5 – Baseline, risk appetite, unit/integration/negative test | PASS | 138 test: 137 PASS, 1 skip khi không có biến môi trường DB (gồm `tests/test_tech_eval.py`, `test_tech_eval2.py`, `test_lab_verify.py`, `test_package.py`) |
| B6 | Bước 6 – Ma trận thực nghiệm có kiểm soát, kết quả thô, thời gian, tài nguyên, đủ tham số, không chọn lọc | PASS (kỹ thuật) | v1: 3 policy × 5 run; v2: 3 policy × 4 tập dữ liệu × 3 seed; LAB: 2 đợt × 3 lượt, giữ cả đợt không đạt; mọi run được lưu kèm log và `SHA256SUMS.txt` |
| B7 | Bước 7 – Tính Decision Time, Comprehension, Traceability; so với baseline/bài báo; kiểm định hoặc CI; phân tích lỗi, ablation | PARTIAL | Phần máy: so baseline với biến thể trên 2 file LAB và 2.700 kết quả tổng hợp, CI bootstrap (v1), lỗi tiêm và sửa file, ablation theo policy, độ nhạy bỏ finding 513. Phần người chưa có. Bài báo không có số liệu để so |
| B8 | Bước 8 – Đóng gói demo, code, dữ liệu dẫn xuất, báo cáo, slide/video, hướng dẫn tái lập, xóa secret | PARTIAL | Có demo, code, slide, video demo (`presentation/DT149_demo.mp4`), README chạy từ đầu, gói nộp `python -m src.package` (kiểm manifest, chặn file secret). Chưa có báo cáo Word |

## 8. Cách chạy lại

```powershell
$env:DT149_DATA_SOURCE = "xml"
python -m pytest -q
python -m src.data_manifest
python -m src.tech_eval            # chạy 5 run mới, lưu vào experiments/tech_eval/runs/<thời điểm>/
python -m src.tech_eval2           # vòng 2: 3 run (seed 149-151), lưu vào experiments/tech_eval2/runs/<thời điểm>/
python -m src.lab_verify --study lab_verify2   # cần bật VM meta2; kiểm tra LAB trực tiếp
python -m src.lab_verify --report  # biểu đồ so sánh hai đợt
python -m src.package              # gói nộp vào dist/
python presentation/final/make_figures.py   # cắt Bảng 1, Bảng 2 từ PDF bài báo
streamlit run src/app.py
```
