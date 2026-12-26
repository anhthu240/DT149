# Lần chạy tái lập pipeline (2026-12-14T15:53:59+00:00)

- Số lần chạy mỗi nguồn: 3 · nguồn: xml, sqlserver
- Policy 1.2-nmap-service-alias (SHA-256 7be74cd9c276…) · Python 3.13.2 · Windows-11-10.0.26200-SP0

| Run | Nguồn | KPI | Rủi ro | Khuyến nghị | Toàn vẹn | Lệch DB | Thời gian (s) | Bộ nhớ đỉnh (MiB) | Digest |
|---|---|---|---|---|---|---|---|---|---|
| 1 | xml | {'KPI-1': 6.0, 'KPI-2': 91.67} | EXCEEDED | O2 | OK | 0 | 0.0305 | 0.22 | 607d8733f880 |
| 2 | xml | {'KPI-1': 6.0, 'KPI-2': 91.67} | EXCEEDED | O2 | OK | 0 | 0.0239 | 0.17 | 607d8733f880 |
| 3 | xml | {'KPI-1': 6.0, 'KPI-2': 91.67} | EXCEEDED | O2 | OK | 0 | 0.0234 | 0.17 | 607d8733f880 |
| 1 | sqlserver | {'KPI-1': 6.0, 'KPI-2': 91.67} | EXCEEDED | O2 | OK | 4 | 0.1467 | 0.28 | 607d8733f880 |
| 2 | sqlserver | {'KPI-1': 6.0, 'KPI-2': 91.67} | EXCEEDED | O2 | OK | 4 | 0.0346 | 0.2 | 607d8733f880 |
| 3 | sqlserver | {'KPI-1': 6.0, 'KPI-2': 91.67} | EXCEEDED | O2 | OK | 4 | 0.0341 | 0.2 | 607d8733f880 |

- Kết quả giống hệt nhau giữa các lần chạy: {'xml': True, 'sqlserver': True}
- KPI và khuyến nghị giống nhau giữa các nguồn: True

## Độ nhạy theo phiên bản policy (tính lại từ cùng bằng chứng)

| Policy | Vai trò | KPI | Giá trị | Port | Rủi ro | Khuyến nghị |
|---|---|---|---|---|---|---|
| 1.0 (so khớp nguyên văn tên Nmap) | lịch sử | KPI-1 | 3 | 21, 23, 2121 | EXCEEDED | O2 |
| 1.2-nmap-service-alias | BASELINE | KPI-1 | 6 | 21, 23, 512, 513, 514, 2121 | EXCEEDED | O2 |
| 1.3-bindshell-variant | biến thể | KPI-1 | 7 | 21, 23, 512, 513, 514, 1524, 2121 | EXCEEDED | O2 |
