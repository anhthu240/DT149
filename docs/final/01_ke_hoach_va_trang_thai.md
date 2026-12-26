# DT149 – Kế hoạch cuối kỳ P0/P1/P2 và trạng thái

> Cập nhật 2026-12-14. "Xong" = có mã nguồn + test PASS. "Chưa" = chưa thực hiện, không có kết quả.

## 1. Khảo sát đầu giai đoạn (trước khi sửa)

| Hạng mục | Hiện trạng giữa kỳ | Vấn đề |
|---|---|---|
| Pipeline S03 | Chạy thật: 1 evidence (SHA khớp `official_sha256.txt`), 24 finding, KPI-1 = 3, KPI-2 = 91,67%, R-S03 = EXCEEDED trong DB | — |
| Đếm dịch vụ mở | 1 finding = 1 port `state="open"` theo (evidence, asset, protocol, port) | Đúng; cần ghi rõ đơn vị là *port đang mở* (ftp 21 và 2121 tính 2) |
| Tên dịch vụ 512–514 | Policy ghi `rsh/rlogin/rexec`, Nmap ghi `shell/login/exec` | **KPI-1 đếm thiếu 3** |
| Port 513 | Nmap `method="table" conf="3"` (đoán theo số cổng) | Không được gắn cờ |
| Port 1524 | `bindshell` (root shell) | Không thuộc danh sách đã khóa → đã đánh giá (D1): tách thành biến thể 1.3, không đổi baseline |
| Port 8180 | Không có thẻ `<service>` | Được tính vào KPI-2 (ngoài baseline) – đúng công thức, cần ghi rõ |
| KPI-2 | Chưa có ngưỡng | Chỉ tham khảo (D2) |
| Dashboard | 1 view (≈ C), đọc KPI lưu sẵn | Không đối chiếu DB với policy/file gốc; không có A/B |
| Truy vết | Option → Risk → KPI → Finding → tên file + SHA lưu trong DB | Không xác minh lại SHA, không chỉ vị trí trong XML |
| Phân quyền | Không có kiểm soát | Login dashboard có quyền ALTER/INSERT |
| Test / README | Không có | — |

## 2. Kế hoạch và kết quả

| Ưu tiên | Việc | Gắn với yêu cầu đề tài | Trạng thái |
|---|---|---|---|
| P0 | Policy 1.2: chuẩn hóa tên dịch vụ Nmap (exec/login/shell, ssl/http), giữ tính lại được 1.0 | KPI, risk appetite | Xong |
| P0 | Kiểm tra policy (toán tử, ngưỡng, mã phương án, KPI điều khiển) | Negative tests | Xong |
| P0 | Decision Brief S→I→A + giải thích; tách tầng HĐQT / kỹ thuật | Mô hình quản trị | Xong |
| P0 | Truy vết có xác minh SHA-256 + dòng `<port>` trong XML; chống path traversal | Traceability | Xong |
| P0 | Đối chiếu DB ↔ policy ↔ evidence; chặn câu lệnh ghi ở tầng dashboard | Nhất quán, phân quyền | Xong |
| P0 | Vai trò HĐQT cho từng phương án + vai trò theo dõi | R3 (giữa kỳ "đạt một phần") | Xong |
| P1 | Dashboard A/B/C dùng chung snapshot, nền trắng, nhấn xanh dương | Baseline + biến thể | Xong |
| P1 | App thực nghiệm, protocol khóa trước, đáp án khóa bằng hash, JSONL, phân tích | Decision exercise, 3 metric | Xong (chưa có người tham gia) |
| P1 | Chạy tái lập pipeline ≥ 3 lần, đo thời gian/bộ nhớ, độ nhạy | ≥ 3 runs, chi phí, độ ổn định | Xong |
| P2 | Danh mục S01/S02/S04, ánh xạ phase/vai trò, giao thức thu bằng chứng | Mở rộng kịch bản | Xong phần thiết kế; **chưa ingest** (chưa có bằng chứng) |
| P2 | README, manifest, tài liệu báo cáo | Tái lập, báo cáo | Xong |
| P0 | Kiểm chứng `init`/`ingest` trên DB thử nghiệm riêng (LocalDB), chạy lặp, so với XML | Nhất quán dữ liệu | Xong (9/9 kiểm tra đạt) |
| P0 | Chốt policy: 1.2 baseline, 1.3 bindshell là biến thể, D2/D3 chưa xác định | KPI, risk appetite | Xong |
| P1 | Khóa đáp án thực nghiệm + bộ tài liệu buổi thử | Decision exercise | Xong (chưa có người tham gia) |

## 3. Việc còn lại cần người làm đề tài thực hiện

1. DB thật: **không đồng bộ** (quyết định 15/12/2026). Giữ dữ liệu policy 1.0 (KPI-1 = 3), chỉ SELECT. Demo và thực nghiệm dùng nguồn XML (KPI-1 = 6, policy 1.2).
2. D2, D3: chỉ đặt số khi có căn cứ; nếu đặt phải tăng `policy_version`, ghi `policy_history` và **khóa lại đáp án trước người tham gia đầu tiên**.
3. Tạo login SQL Server chỉ đọc cho dashboard (khuyến nghị).
4. Mời người tham gia, chạy ≥ 3 run (khuyến nghị 9), chạy phân tích: [06_bo_tai_lieu_buoi_thu_nghiem.md](06_bo_tai_lieu_buoi_thu_nghiem.md).
5. Nếu còn thời gian: thu bằng chứng S01 (dễ nhất) theo [04_mo_rong_kich_ban.md](04_mo_rong_kich_ban.md).
