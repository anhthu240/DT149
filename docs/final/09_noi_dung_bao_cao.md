# DT149 – Nội dung đã kiểm chứng cho báo cáo Word (khung 20–30 trang)

> Ngày 15/12/2026. File này **chưa phải báo cáo Word**. Mỗi mục ghi nội dung đã kiểm chứng, nguồn bằng chứng và số trang dự kiến (tổng khoảng 26 trang, giới hạn 45). Số liệu lấy từ:
> - v1: `experiments/tech_eval/runs/20261215T060131Z/summary.json`
> - v2: `experiments/tech_eval2/runs/20261215T080024Z/summary.json`
> - dữ liệu: `data/manifest/data_quality.json`
>
> **Chưa có thực nghiệm với người.** Decision Time, KPI Comprehension, Traceability của người: **chưa đo**.

## Chương 1. Bài toán và khoảng trống (≈ 3 trang)

**Bài toán.** HĐQT phải giám sát rủi ro an ninh mạng, nhưng báo cáo nhận được thường nặng chỉ số kỹ thuật, ít nói tác động kinh doanh. Bài gốc (Harel & Carmeli, 2025, tr. 2) nêu điều này như một nguyên nhân khiến giám sát kém hiệu quả. Câu hỏi thực tế: làm sao từ một file quét kỹ thuật (24 port mở) đi tới câu trả lời cho HĐQT: rủi ro có vượt mức chấp nhận không, chọn phương án nào, con số có tin được không.

**Hạn chế do tác giả tự nêu** (bài gốc tr. 9; replication sheet mục 18):
- L1: khung chưa được kiểm định thực nghiệm.
- L2: dùng dữ liệu thứ cấp từ case công khai.
- L3: khó quan sát quá trình thảo luận thật của HĐQT.

**Khoảng trống do DT149 tự xác định** (không phải lời tác giả):
- L4: không có KPI, công thức, ngưỡng hay thang đo nào.
- L5: thủ tục phân tích không đủ để tái lập (số case, cách mã hóa).
- L6: thiên lệch chọn mẫu về các vụ lớn, được báo chí đưa tin.
- L7: không chỉ ra cách chuyển bằng chứng kỹ thuật thành thông tin cấp HĐQT.
- L8: phần điều chỉnh xuyên văn hóa chỉ ở mức đề xuất.

DT149 nhắm vào L4, L7 và một phần L1. L2, L3, L5, L6, L8 nằm ngoài phạm vi.

## Chương 2. Nghiên cứu liên quan (≈ 4 trang)

Chỉ dùng nguồn đã xuất bản chính thức. DOI kiểm tra trên Crossref và doi.org (`docs/final/doi_kiem_tra.csv`).

| Năm | Công trình | Loại | Phục vụ | Nội dung chính |
|---|---|---|---|---|
| 1993 | Thomas, Clark, Gioia – AMJ | Thực nghiệm (path analysis, dữ liệu 156 bệnh viện) | Lãnh đạo tổ chức | Scanning → Interpretation → Action liên hệ với kết quả hoạt động |
| 1999 | Forbes, Milliken – AMR | Lý thuyết | HĐQT | HĐQT là nhóm ra quyết định chiến lược |
| 2009 | Kraemer, Carayon, Clem – Computers & Security | Định tính | Đội an ninh | Yếu tố con người và tổ chức dẫn tới lỗ hổng |
| 2020 | NIST IR 8286 | Hướng dẫn | Lãnh đạo, quản trị rủi ro | Gắn rủi ro an ninh mạng vào ERM |
| 2021 | Strupczewski – Safety Science | Lý thuyết | Nhà nghiên cứu, bảo hiểm | Định nghĩa rủi ro mạng |
| 2023 | Goh et al. – J. Cybersecurity | Thực nghiệm (LASSO) | Nhà phân tích | Dự đoán loại hậu quả của vụ vi phạm |
| 2024 | Mott et al. – J. Cybersecurity | Định tính | Tổ chức bị tấn công | Tác hại của ransomware |
| 2024 | NIST CSF 2.0 | Hướng dẫn | Mọi tổ chức | Thêm chức năng GOVERN cho lãnh đạo |
| 2025 | Harel & Carmeli – J. Cybersecurity | Khung (case study) | HĐQT | Khung giám sát 3 bước × 3 giai đoạn × 2 vai trò |

Dòng Thomas 1993 lấy theo abstract (bản ghi OpenAlex của DOI 10.2307/256522).

Nhận xét: các công trình trên là khung, định nghĩa, hướng dẫn hoặc phân tích hậu quả. Không công trình nào công bố một chỉ số đo được ở cấp HĐQT để DT149 so trực tiếp.

**Dữ liệu liên quan:**
- Bài gốc: case công khai (SEC 8-K, báo cáo năm, tin tức), không có tập dữ liệu mở.
- DT149: tự tạo trong LAB, gồm Nmap XML của Kali → Metasploitable 2 (máy ảo cố ý có lỗ hổng của Rapid7), mạng Host-only. Rubric ghi "No mandatory dataset".

## Chương 3. Mục tiêu và phương pháp (≈ 3 trang)

**Mục tiêu:**
- MT1: vận hành hóa ô Routine của khung, từ bằng chứng quét LAB tới KPI, mức chấp nhận rủi ro và khuyến nghị, có thể tái lập.
- MT2: chứng minh bằng thực nghiệm máy rằng con số trên dashboard đúng, ổn định, truy ngược được về bằng chứng gốc, và hệ thống phát hiện được dữ liệu sai.

**Câu hỏi nghiên cứu với người** (đã thiết kế, **chưa chạy**): RQ1/H1 Comprehension(B) > A; RQ2/H2 Decision Time(C) < A, chất lượng quyết định không thấp hơn (`experiments/protocol.json`).

**Câu hỏi kỹ thuật** (đã chạy): TQ1–TQ5 (v1), TQ6–TQ9 (v2).

**Mô hình gốc:**
- Bảng 1 (tr. 3) là ma trận 2 vai trò HĐQT (Controlling & Monitoring; Advising & Guidance) × 3 giai đoạn (Routine, Under Attack, Recovery).
- Bảng 2 (tr. 5–7) là khung 3 giai đoạn × 3 bước Scanning, Interpretation, Action. Mỗi ô có key practice, key inquiry và ví dụ case.
- Ô Routine: Scanning là "xác định tài sản, quy trình quan trọng và mối đe dọa tương ứng". Interpretation là "xác định cách tiếp cận chiến lược và tác động lên mục tiêu, tài sản". Action là "đưa ra định hướng chiến lược và thứ tự ưu tiên".

**Ánh xạ DT149:**

| Bước của khung | Thành phần DT149 |
|---|---|
| Scanning | Quét Nmap, parser, 24 finding |
| Interpretation | KPI-1, KPI-2 so với ngưỡng khóa trước → R-S03 |
| Action | Khuyến nghị O1/O2/O3, chỉ khuyến nghị, không thực thi |

Bảng ánh xạ đầy đủ: `docs/final/02_anh_xa_bai_bao.md`.

## Chương 4. Dữ liệu, công thức, kiến trúc (≈ 4 trang)

- **Dữ liệu:** `data/manifest/`, `docs/final/08_threat_model_va_du_lieu.md` mục 6.
  - D1: 1 máy, 24 port mở, 0 trùng, quét ngày 20/10/2026, SHA-256 `7b772ca2…`.
  - D2 (quét thử): 23 port mở.
  - Không có chia train/test.
- **Công thức (policy 1.2, khóa trước khi quét):**
  - KPI-1 = số dịch vụ mở thuộc {telnet, ftp, rsh, rlogin, rexec}, sau khi chuẩn hóa tên Nmap exec/login/shell → rexec/rlogin/rsh. Ngưỡng = 0.
  - KPI-2 = % dịch vụ mở ngoài {ssh, http, https}; http qua ssl tính là https. Ngưỡng chưa chốt (mục mở D2 của policy).
  - R-S03 = VƯỢT khi có KPI có ngưỡng bị vượt. Vượt → O2, O3 tạm chấp nhận, O1 không khuyến nghị. Trong ngưỡng → O1.
- **Baseline và biến thể:** 1.2 là bản báo cáo; 1.0 so khớp nguyên văn (đối chứng); 1.3 thêm bindshell (độ nhạy). Lý do không đưa 1524 vào baseline: `docs/final/05_tong_ket_cuoi_ky.md` mục 2.3.
- **Kiến trúc:** `README.md`. Gồm pipeline XML → parser → risk engine → Decision Brief → dashboard A/B/C, app thực nghiệm, truy vết. SQL Server chỉ SELECT, hiện vẫn ở policy 1.0 với KPI-1 = 3, chưa đồng bộ.
- **Threat model:** `docs/final/08_threat_model_va_du_lieu.md`.

## Chương 5. Thiết kế thực nghiệm (≈ 3 trang)

| | v1 (`experiments/tech_eval`) | v2 (`experiments/tech_eval2`) |
|---|---|---|
| Dữ liệu | D1 | D1, D2 (LAB thật), D3 (300 scan tổng hợp mỗi run), D4 (tổng hợp, 24–5000 port) |
| Đối chứng | Đếm độc lập bằng ElementTree theo văn bản policy | File .gnmap do Nmap ghi riêng; bảng nhãn viết tay trong protocol |
| Run | 5 tiến trình riêng | 3 tiến trình riêng, seed 149, 150, 151 |
| Giả thuyết | TH1–TH5 | TH6–TH9 |
| Khóa | `protocol.lock` SHA `a6ece203…` | `protocol.lock` SHA `cbe1fd25…` |

Hai giới hạn của đối chứng:
1. Bảng nhãn và đếm độc lập đều viết từ văn bản policy. Chúng kiểm tra code làm đúng policy, không kiểm tra policy đúng với thực tế.
2. File .gnmap và XML cùng sinh ra từ một lần quét. Chúng kiểm tra parser, không kiểm tra Nmap nhận diện đúng dịch vụ.

## Chương 6. Kết quả và phân tích (≈ 5 trang)

**Tính đúng:**
- v1: KPI khớp đếm độc lập 15/15 (3 policy × 5 run).
- v2 với LAB thật: tập port và dịch vụ của XML trùng .gnmap ở D1 (24/24) và D2 (23/23). KPI theo 3 policy khớp ở cả hai file.
  - D1: KPI-1 = 3 / 6 / 7, KPI-2 = 91,67%.
  - D2: KPI-1 = 3 / 6 / 7, KPI-2 = 91,30%.
- v2 với dữ liệu tổng hợp: 2.700/2.700 kết quả khớp đáp án (300 scan × 3 policy × 3 seed). Có cả nhánh WITHIN → O1, nhánh này chưa từng xuất hiện trong LAB (theo policy 1.2: 94, 84 và 83 scan ở 3 seed).

**Độ ổn định:**
- v1: 1 digest cho mỗi policy qua 5 run.
- v2: E1 giống hệt nhau qua 3 run.

**Độ nhạy theo định nghĩa** (mô tả, không phải độ chính xác):
- Trên dữ liệu LAB, cả 3 policy đều cho khuyến nghị O2.
- Trên dữ liệu tổng hợp, quyết định của 1.0 khác 1.2 ở 9, 12 và 9 trên 300 scan; 1.2 khác 1.3 ở 1, 1 và 3 scan. Policy chỉ đổi quyết định khi một scan chỉ có exec/login/shell (hoặc chỉ có bindshell) mà không có dịch vụ rủi ro cao nào khác.

**Sai sót và độ tin cậy dữ liệu:**
- Port 513 "login" được Nmap đoán theo số port (method=table, conf 3; .gnmap ghi `login?`). Loại nó ra thì KPI-1 = 5, khuyến nghị vẫn O2.
- Port 8180 không có tên dịch vụ.

**Phát hiện lỗi:**
- v1: 8/8 lỗi tiêm × 5 run.
- v2: 600/600 lần sửa 1 byte và 300/300 lần cắt cụt đều bị phát hiện, cả khi kiểm bằng SHA đã lưu lẫn bằng `official_sha256.txt`.
  - Trong 600 lần sửa byte có 437 lần parser báo lỗi.
  - Có 8 lần (3, 1, 4 theo seed) KPI sẽ thay đổi mà vẫn đọc được file. Chỉ kiểm tra SHA mới bắt được những trường hợp này.

**Truy vết:**
- 30/30 lượt finding KPI-1 khớp dòng XML và SHA.
- Dashboard A có 0/4 mắt xích, B có 1/4, C có 4/4.

**Chi phí** (thời gian máy, policy 1.2):

| Kích thước | Median | Bộ nhớ đỉnh |
|---|---|---|
| 24 port | 12,8–28,5 ms | 0,1 MiB |
| 1.000 port | 294–425 ms | 2,15 MiB |
| 5.000 port | 3,3–3,6 s | 11 MiB |

Thời gian tăng nhanh hơn tuyến tính, khoảng n^1,4 từ 1.000 lên 5.000 port. Với quy mô LAB thì không đáng kể, nhưng là giới hạn nếu dùng cho mạng lớn. Render đủ 3 dashboard: 3,9–5,9 s mỗi run.

**Kiểm tra LAB trực tiếp ngày 18/12/2026** (không dùng Nmap; dữ liệu LAB thật). Nguồn: `experiments/lab_verify*/`, `docs/final/07_mo_ta_de_tai.md` mục 5c.
- Đợt 1 (tiêu chí khóa trước) chỉ đạt 1/4 tiêu chí. Lượt đầu quét khi VM đang khởi động, chỉ thấy 4 port và cho kết luận sai "trong ngưỡng → O1". Thời gian chờ banner 3 s quá ngắn.
- Đợt 2 là bổ sung sau, khóa riêng: chờ VM ổn định 10 phút, chờ banner 20 s. Kết quả đạt 3/4 tiêu chí:
  - 23/23 port cố định của D1 vẫn mở, 6/6 port KPI-1 vẫn mở, khuyến nghị O2 ở cả 3 lượt.
  - Chỉ 2/6 dịch vụ KPI-1 xác minh được bằng byte của chính dịch vụ (ftp 21, telnet 23). Port 2121 không gửi gì trong 20 s.
- Biểu đồ: `experiments/lab_verify2/so_sanh_hai_dot.png`.
- Ý nghĩa: trạng thái VƯỢT → O2 lặp lại được trên LAB sau 59 ngày. Thời điểm quét là một nguồn sai có thể đảo kết luận.

**Chưa đo:** Decision Time, KPI Comprehension, Traceability của người.

## Chương 7. Đóng góp, hạn chế, kết luận (≈ 2 trang)

**Đóng góp:**
1. Vận hành hóa ô Routine của khung thành một pipeline tái lập được.
2. KPI và ngưỡng được khóa trước khi quét, có truy vết tới dòng XML và SHA.
3. Bộ thực nghiệm kỹ thuật hai tầng, có giao thức khóa trước, dữ liệu thứ hai, đối chứng ngoài parser, dữ liệu tổng hợp có đáp án và lỗi ngẫu nhiên.
4. App thực nghiệm với người đã sẵn sàng, đáp án được khóa.

**Hạn chế:**
- Chưa tạo được trạng thái LAB "trong ngưỡng" và chưa có file Nmap mới (cần đăng nhập VM, `docs/final/11_huong_dan_lab_trong_nguong.md`).
- Bối cảnh tài sản, mức nhạy cảm, mức chịu đựng, chi phí phương án còn thiếu hoặc là giả định (`docs/final/10_ra_soat_quan_tri.md`).
- Chưa có người tham gia.
- 1 máy mục tiêu, 2 lần quét cùng ngày.
- Chỉ có giai đoạn Routine.
- Danh mục dịch vụ do nhóm chọn.
- Ngưỡng KPI-2 và mức chịu đựng (tolerance) chưa chốt (mục mở D2, D3 trong policy; không liên quan tên tập dữ liệu D2, D3).
- DB thật chưa đồng bộ.
- Chi phí tăng nhanh hơn tuyến tính.
- Đối chứng dựa trên văn bản policy.

**Kết luận:** MT1 đạt cho S03. MT2 đạt ở mức kỹ thuật. Không tuyên bố vượt bài gốc vì bài gốc không có số liệu định lượng.

## Phụ lục và tài liệu tham khảo (≈ 2 trang)

- 9 tài liệu, DOI trong `docs/final/doi_kiem_tra.csv`.
- Phụ lục:
  - cách chạy lại (`README.md`)
  - manifest (`MANIFEST.sha256`)
  - bảng ánh xạ rubric (`docs/final/07_mo_ta_de_tai.md` mục 7)
