# DT149 – ĐỌC TRƯỚC (bàn giao để viết báo cáo Word và slide)

> Cập nhật 18/12/2026. Mọi con số trong thư mục này lấy từ kết quả chạy thật đã lưu. Bảng tổng hợp: `06_ket_qua_thuc_nghiem/bang_so_lieu.csv`; mỗi dòng ghi file nguồn (đường dẫn trong dự án gốc; bản sao `summary.json` tương ứng nằm trong `06_ket_qua_thuc_nghiem/<đợt>/`) và trường dữ liệu.
> **Không tự thêm số, không làm tròn khác đi, không bịa người tham gia hay tác động kinh doanh.**

## 1. Dự án làm gì

DT149 chuyển bằng chứng kỹ thuật thật từ một LAB ảo thành thông tin cho Hội đồng quản trị (HĐQT). Bằng chứng là kết quả quét Nmap của máy Metasploitable 2. Chuỗi xử lý: file quét → KPI → so với mức chấp nhận rủi ro → khuyến nghị O1/O2/O3. Mỗi con số truy ngược được về dòng XML và SHA-256 của file gốc.

Cơ sở lý thuyết: Harel & Carmeli (2025), *A strategic cybersecurity oversight framework: a board's imperative*, Journal of Cybersecurity, DOI 10.1093/cybsec/tyaf021. Bài gốc là khung quản trị, không có số liệu định lượng. DT149 vận hành hóa ô "Routine" (Scanning → Interpretation → Action) cho kịch bản S03 (phơi lộ dịch vụ mạng).

Đề bài và tiêu chí chấm: `01_yeu_cau_excel/` (file Excel gốc và bản chép `yeu_cau_excel.md`).

## 2. Đã hoàn thành

| Hạng mục | Minh chứng |
|---|---|
| Phiếu tái lập bài báo, ánh xạ khung → hệ thống, 3 hạn chế tác giả nêu + 5 khoảng trống DT149 tự xác định | `02_bai_bao_goc/` |
| Kiến trúc, công thức KPI, ngưỡng, luật khuyến nghị, policy 1.0 / 1.2 / 1.3 | `04_kien_truc_cong_thuc/kien_truc_va_cong_thuc.md`, `policy.json` |
| Bằng chứng LAB gốc + checksum: D1 quét chính thức 20/10/2026 (24 port mở), D2 quét thử cùng ngày (23 port mở) | `05_du_lieu_goc_va_checksum/` |
| Dashboard A/B/C, truy vết bằng chứng, app thực nghiệm với người (đáp án đã khóa) | `08_anh_dashboard_lab/` |
| Thực nghiệm kỹ thuật v1: 5 lần chạy, 7/7 giả thuyết đạt | `06_ket_qua_thuc_nghiem/v1_tech_eval/` |
| Thực nghiệm kỹ thuật v2: file khác, đối chứng .gnmap, 2.700 kết quả tổng hợp, sửa file ngẫu nhiên, chi phí; 4/4 đạt | `06_ket_qua_thuc_nghiem/v2_tech_eval2/` |
| Kiểm tra LAB trực tiếp 18/12/2026 (không dùng Nmap): đợt 1 khóa trước đạt 1/4; đợt 2 bổ sung sau đạt 3/4 | `06_ket_qua_thuc_nghiem/lab_dot1_khoa_truoc/`, `lab_dot2_bo_sung/` |
| Threat model, rà soát quản trị, bảng đối chiếu rubric | `03_doi_chieu_yeu_cau/` |
| 138 test tự động (137 đạt, 1 bỏ qua vì không có biến môi trường DB) | `03_doi_chieu_yeu_cau/07_mo_ta_de_tai.md` mục 7, hàng B5 |
| 9 tài liệu tham khảo, DOI kiểm tra trên Crossref và doi.org | `09_nguon_va_doi/doi_kiem_tra.csv` |

**Bảng đối chiếu yêu cầu Excel đầy đủ:** `03_doi_chieu_yeu_cau/07_mo_ta_de_tai.md`, mục 7. Tóm tắt:

| Trạng thái | Yêu cầu |
|---|---|
| PASS | R1, R2, R3, R5, R7, R8, R10, B1–B6 |
| PARTIAL | R4 (mới có 1/4 kịch bản), B7, B8 (chưa có báo cáo Word) |
| R6 | Phần người: NOT DONE. Phần máy: PARTIAL |
| NOT DONE | R9 (báo cáo Word 20–30 trang) |

## 3. Còn thiếu (phải ghi rõ trong báo cáo, không được che)

1. **Chưa có người tham gia.** Decision Time, KPI Comprehension, Traceability của người: **CHƯA ĐO**. Chỉ được mô tả thiết kế (`06_ket_qua_thuc_nghiem/thuc_nghiem_nguoi_CHUA_CHAY/`), không được đưa số.
2. Chỉ có kịch bản S03 và giai đoạn Routine. S01, S02, S04 chưa có bằng chứng.
3. Chỉ 1 máy mục tiêu và 2 file Nmap cùng ngày. Chưa có trạng thái LAB "trong ngưỡng" (KPI-1 = 0 → O1) vì cần đăng nhập vào máy ảo (`03_doi_chieu_yeu_cau/11_huong_dan_lab_trong_nguong.md`).
4. Ngưỡng KPI-2, mức chịu đựng gián đoạn, mức nhạy cảm thông tin và chi phí từng phương án: **chưa chốt**. Bối cảnh tài sản là giả định, được thêm sau lần quét chính thức (`10_ra_soat_quan_tri.md`).
5. SQL Server thật chưa đồng bộ: vẫn ở policy 1.0, KPI-1 = 3. Demo dùng nguồn XML.
6. Chưa có báo cáo Word.

## 4. Số liệu được phép đưa vào báo cáo

Lấy nguyên từ `bang_so_lieu.csv`. Các số chính:

**Trên D1 (LAB thật)**
- KPI-1: 3 (policy 1.0), **6 (policy 1.2, baseline)**, 7 (policy 1.3).
- KPI-2 = 91,67%. R-S03 VƯỢT, khuyến nghị **O2**.
- Port 513 "login" chỉ được Nmap đoán theo số port (độ tin cậy 3/10). Bỏ finding này thì KPI-1 = 5, khuyến nghị vẫn O2.

**v1 (5 lần chạy)**
- KPI khớp đếm độc lập 15/15.
- Truy vết 30/30.
- Dashboard: A có 0/4 mắt xích truy vết, B 1/4, C 4/4.
- Lỗi tiêm 8/8 ở mỗi lần chạy.

**v2**
- XML khớp .gnmap: D1 24/24 port, D2 23/23 port. KPI-1 = 3 / 6 / 7 ở cả hai.
- **Dữ liệu tổng hợp** khớp đáp án 2.700/2.700.
- Sửa 1 byte bị phát hiện 600/600, cắt cụt bị phát hiện 300/300. 8 lần sửa byte làm KPI đổi mà file vẫn đọc được.
- 1.000 port: 294–425 ms. 5.000 port: khoảng 3,3–3,6 s (thời gian máy).

**LAB 18/12/2026**
- Đợt 1 có một lượt quét lúc máy đang khởi động, cho kết luận sai O1.
- Đợt 2: 6/6 port KPI-1 vẫn mở, khuyến nghị O2 ở cả 3 lượt. Chỉ 2/6 dịch vụ xác minh được bằng banner.

**Quy tắc khi viết:**
- Luôn ghi rõ con số là dữ liệu **LAB thật** hay **tổng hợp**. Cột `loai_du_lieu` trong bảng số liệu đã ghi sẵn.
- Không gọi 3 → 6 → 7 là "cải thiện độ chính xác".
- Thời gian máy **không phải** Decision Time của HĐQT.
- Đợt LAB 2 là **bổ sung sau** khi thấy đợt 1 không đạt. Phải báo cả hai đợt.
- Không tuyên bố vượt bài gốc.

## 5. Bản đồ thư mục

| Thư mục | Nội dung |
|---|---|
| `01_yeu_cau_excel/` | Đề bài và rubric |
| `02_bai_bao_goc/` | PDF bài báo, phiếu tái lập, ánh xạ, ảnh cắt Bảng 1 và Bảng 2 |
| `03_doi_chieu_yeu_cau/` | Mô tả đề tài + bảng rubric (07), threat model (08), rà soát quản trị (10), việc còn cần người dùng (11) |
| `04_kien_truc_cong_thuc/` | Kiến trúc, công thức, policy, kịch bản, thiết kế nghiên cứu, giao thức thực nghiệm |
| `05_du_lieu_goc_va_checksum/` | Nmap XML/.nmap/.gnmap gốc, `official_sha256.txt`, manifest dữ liệu, `MANIFEST.sha256` của dự án |
| `06_ket_qua_thuc_nghiem/` | `bang_so_lieu.csv`, giao thức đã khóa, summary và log tóm tắt từng đợt |
| `07_bieu_do/` | Biểu đồ kết quả và EDA (PNG) |
| `08_anh_dashboard_lab/` | Ảnh dashboard, khung hình demo từ app đang chạy, GIF demo |
| `09_nguon_va_doi/` | Danh sách nguồn và DOI đã kiểm tra |
| `10_tai_lieu_tham_khao_cho_viet/` | Khung nội dung báo cáo (09), câu hỏi bảo vệ, tổng kết, slide hiện có |
| `CHECKSUMS.sha256` | SHA-256 của mọi file trong gói này |

**Không có trong gói (để gói gọn nhẹ):**
- Mã nguồn đầy đủ và test.
- 3 file `run_seed*_synthetic.jsonl` (khoảng 3,6 MB) của v2.
- Video MP4 demo.
- Các file `run_k.json` của v1.

Tất cả nằm trong dự án gốc `D:\Projects\DT149`. Kết quả tổng hợp của chúng đã có trong `summary.json`.

## 6. Tài liệu tham khảo (DOI đã kiểm tra)

1. Harel, Carmeli (2025). Journal of Cybersecurity, 11, tyaf021. https://doi.org/10.1093/cybsec/tyaf021
2. Thomas, Clark, Gioia (1993). Academy of Management Journal, 36, 239–270. https://doi.org/10.2307/256522
3. Forbes, Milliken (1999). Academy of Management Review, 24, 489–505. https://doi.org/10.2307/259138
4. Kraemer, Carayon, Clem (2009). Computers & Security, 28, 509–520. https://doi.org/10.1016/j.cose.2009.04.006
5. Stine et al. (2020). NIST IR 8286. https://doi.org/10.6028/NIST.IR.8286
6. Strupczewski (2021). Safety Science, 135, 105143. https://doi.org/10.1016/j.ssci.2020.105143
7. Goh et al. (2023). Journal of Cybersecurity, 9, tyad015. https://doi.org/10.1093/cybsec/tyad015
8. Mott et al. (2024). Journal of Cybersecurity, 10, tyae013. https://doi.org/10.1093/cybsec/tyae013
9. NIST (2024). The NIST Cybersecurity Framework (CSF) 2.0. https://doi.org/10.6028/NIST.CSWP.29

Lưu ý: trong danh mục tham khảo, bài gốc ghi DOI của Thomas 1993 là 10.5465/256522. DOI này chuyển hướng tới 10.2307/256522.
