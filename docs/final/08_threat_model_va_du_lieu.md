# DT149 – Threat model, ranh giới tin cậy và kiểm tra dữ liệu (Bước 4 của rubric)

> Ngày 15/12/2026. Viết sau khi đã có dữ liệu, nhưng mọi tiêu chí thành công liệt kê ở mục 5 đã được khóa trong các file giao thức **trước** khi chạy thực nghiệm tương ứng (`experiments/protocol.json`, `experiments/tech_eval/protocol.json`, `experiments/tech_eval2/protocol.json`).

## 1. Tài sản cần bảo vệ trong hệ thống DT149

| Tài sản | Vì sao quan trọng | Bảo vệ hiện có |
|---|---|---|
| File bằng chứng Nmap (`data/raw/nmap/*.xml`) | Mọi KPI và khuyến nghị đều tính từ đây | SHA-256 trong `official_sha256.txt`, tính lại mỗi lần dựng brief; trang truy vết hiện dòng XML |
| Policy đã khóa (`config/policy.json`) | Quyết định ngưỡng và danh mục dịch vụ | Hash trong khóa đáp án `experiments/answer_keys/S03.json`; bản sao trong mỗi thư mục run |
| Giao thức và đáp án thực nghiệm | Tránh chỉnh tiêu chí sau khi thấy kết quả | `protocol.lock`, script từ chối chạy khi hash khác |
| Database SQL Server thật | Nguồn dữ liệu của bản triển khai | Tầng dashboard chỉ cho phép SELECT (`db.assert_read_only`), test chặn câu lệnh ghi |

## 2. Ranh giới tin cậy (trust boundary)

```
[VM Kali] --quét--> [VM Metasploitable 2]   (mạng Host-only VMware, không ra Internet)
     │ file .xml/.nmap/.gnmap (chép thủ công sang máy chủ)
     ▼  ── ranh giới 1: file từ LAB vào máy phân tích → kiểm SHA-256
[data/raw/nmap] ──parser──> [risk engine + policy đã khóa] ──> [Decision Brief]
     ▼  ── ranh giới 2: người xem dashboard, chỉ đọc
[Dashboard A/B/C, app thực nghiệm]          [SQL Server: chỉ SELECT]  ── ranh giới 3
```

- Ranh giới 1: file từ LAB có thể bị sửa khi chép. Kiểm tra: SHA-256 so với `official_sha256.txt`. Thực nghiệm v2 (E3) thử 600 lần sửa 1 byte và 300 lần cắt cụt, tất cả đều bị phát hiện.
- Ranh giới 2: người xem không được thay đổi dữ liệu. Dashboard không có lệnh hệ thống, lệnh mạng hay lệnh ghi (test trong `tests/test_decision.py`).
- Ranh giới 3: DB thật hiện còn lưu kết quả policy 1.0. Hệ thống phát hiện lệch và cảnh báo (lỗi tiêm F5), không tự sửa DB.

## 3. Mối đe dọa được xét (STRIDE rút gọn)

| Mối đe dọa | Ví dụ trong DT149 | Phát hiện / chặn | Bằng chứng |
|---|---|---|---|
| Sửa dữ liệu (Tampering) | Sửa 1 byte trong XML | SHA-256 khác → integrity MISMATCH | v1 F1; v2 E3 |
| Mất dữ liệu | Xóa file XML | integrity MISSING, truy vết không có dòng | v1 F2 |
| Dữ liệu sai định dạng | XML hỏng, thiếu portid | Parser báo lỗi | v1 F3, `test_parser.py` |
| Cấu hình sai | Toán tử ngưỡng không hợp lệ | `validate_policy` báo lỗi | v1 F4 |
| Dữ liệu cũ | DB còn kết quả policy 1.0 | Báo 4 điểm lệch | v1 F5 |
| Chỉnh tiêu chí sau khi thấy kết quả | Sửa protocol hoặc đáp án | Khóa hash từ chối chạy | v1 F7, `test_tech_eval.py` |
| Nâng quyền ghi | Câu UPDATE qua tầng dashboard | `ReadOnlyViolation` | v1 F8 |
| Path traversal | Tên file `../x` | `evidence.resolve` từ chối | `tests/test_decision.py` |

Không xét: kẻ tấn công có quyền sửa cả file XML lẫn `official_sha256.txt` (cần ký số hoặc lưu checksum ở nơi khác, ngoài phạm vi môn học).

## 4. Rò rỉ, mất cân bằng lớp, riêng tư

- **Rò rỉ train-test:** không có, vì DT149 không huấn luyện mô hình. Hai loại rò rỉ có thể xảy ra đã được chặn: (1) đặt ngưỡng sau khi thấy dữ liệu: danh mục và ngưỡng khóa ở policy 1.0 trước lần quét chính thức, lần quét thử bị loại; (2) rò rỉ giữa điều kiện dashboard: A không hiện KPI, B không hiện khuyến nghị (TH3c, 7 kiểm tra × 5 run).
- **Mất cân bằng lớp:** trong 24 dịch vụ của D1 có 6 rủi ro cao, 2 trong danh mục cho phép, 16 khác. Dữ liệu LAB chỉ có nhánh EXCEEDED, chưa bao giờ có nhánh WITHIN → O1. Vì vậy thực nghiệm v2 dùng dữ liệu tổng hợp có 28–31% scan ở trạng thái WITHIN (theo policy 1.2: 94, 84 và 83 trên 300 scan ở 3 seed) để kiểm tra nhánh này.
- **Riêng tư:** không có dữ liệu cá nhân. File XML chứa IP nội bộ Host-only và địa chỉ MAC của máy ảo VMware. Không có người tham gia nên không có dữ liệu khảo sát.

## 5. Tiêu chí thành công khóa trước

| Giao thức | Tiêu chí | Khóa ở |
|---|---|---|
| Thực nghiệm với người (chưa chạy) | H1: Comprehension(B) > A; H2: Decision Time(C) < A, chất lượng quyết định không thấp hơn | `experiments/protocol.json`, khóa đáp án 14/12/2026 |
| Kỹ thuật v1 | TH1–TH5 | `experiments/tech_eval/protocol.lock` |
| Kỹ thuật v2 | TH6–TH9 | `experiments/tech_eval2/protocol.lock` |

## 6. Kiểm tra dữ liệu (EDA)

Xem `data/manifest/data_manifest.csv`, `data_quality.json`, `eda/*.png` (tạo bằng `python -m src.data_manifest`).

| | D1 (chính thức) | D2 (quét thử) |
|---|---|---|
| Máy | 1 | 1 |
| Port mở | 24 | 23 |
| Trùng (ip, giao thức, port) | 0 | 0 |
| Không có tên dịch vụ | 1 (8180) | 1 |
| Nhận diện chỉ theo số port (method=table) | 1 (513 login, conf 3) | 2 |
| Nmap ghi `?` trong .gnmap (không chắc) | 513 login | 25 smtp, 513 login |

**Điểm cần lưu ý:** 1 trong 6 finding của KPI-1 (port 513, "login") chỉ được Nmap đoán theo số port (method=table, conf 3), không phải nhận diện bằng probe. Nếu loại finding này thì KPI-1 = 5, trạng thái và khuyến nghị không đổi. Dashboard đã đánh dấu finding độ tin cậy thấp.
