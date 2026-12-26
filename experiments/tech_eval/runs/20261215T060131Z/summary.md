# Thực nghiệm kỹ thuật DT149 – tổng hợp 5 run

- Protocol `DT149-TECH-EVAL` v1.0 (SHA-256 `a6ece203257278f2…`, khóa trước khi chạy)
- Bằng chứng: `dt149_s03_official_20261020.xml` (SHA-256 `7b772ca24aa6baa2…`) · nguồn XML · không ghi SQL Server
- Mỗi run là một tiến trình riêng (PID 2472, 7372, 10284, 9540, 19188)
- Môi trường: Python 3.13.2 · Windows-11-10.0.26200-SP0
- **Không đo** Decision Time, KPI Comprehension, Traceability của người; thời gian dưới đây là thời gian máy.

## Kết quả theo giả thuyết

| Giả thuyết | Tiêu chí (khóa trước) | Kết quả |
|---|---|---|
| TH1 | KPI-1 và KPI-2 của pipeline = đếm độc lập, cho cả 3 policy, ở mọi run. (100% khớp) | **ĐẠT** |
| TH2 | Cùng digest Decision Brief ở mọi run; R-S03 và khuyến nghị giống nhau giữa 3 policy. (5/5 run cùng digest; 3/3 policy cùng trạng thái và khuyến nghị) | **ĐẠT** |
| TH3a | Tỷ lệ finding góp vào KPI-1 có dòng XML khớp port + tên dịch vụ và SHA-256 khớp. (100%) | **ĐẠT** |
| TH3b | Số mắt xích truy vết L1–L4 xuất hiện trong nội dung render của từng dashboard: kỳ vọng A < B < C và C = 4/4. (A < B < C, C = 4) | **ĐẠT** |
| TH3c | Kiểm tra rò rỉ giữa điều kiện: A không hiển thị KPI/trạng thái/khuyến nghị; B không hiển thị khuyến nghị; số KPI hiển thị trên B/C bằng giá trị pipeline. (Không rò rỉ, 100% khớp) | **ĐẠT** |
| TH4 | Tỷ lệ lỗi tiêm được phát hiện (F1–F8). (8/8 ở mọi run) | **ĐẠT** |
| TH5 | Thời gian dựng Decision Brief (median theo run) và bộ nhớ đỉnh Python. (median < 1 s, đỉnh < 50 MiB) | **ĐẠT** |

## KPI theo phiên bản policy (pipeline so với đếm độc lập)

| Policy | KPI-1 | Đếm độc lập | KPI-2 | Đếm độc lập | Port tính vào KPI-1 | Khớp (run) | R-S03 | Khuyến nghị | Digest |
|---|---|---|---|---|---|---|---|---|---|
| 1.0 | 3 | 3 | 91.67 | 91.67 | 21, 23, 2121 | 5/5 | EXCEEDED | O2 | 1 digest |
| 1.2-nmap-service-alias | 6 | 6 | 91.67 | 91.67 | 21, 23, 512, 513, 514, 2121 | 5/5 | EXCEEDED | O2 | 1 digest |
| 1.3-bindshell-variant | 7 | 7 | 91.67 | 91.67 | 21, 23, 512, 513, 514, 1524, 2121 | 5/5 | EXCEEDED | O2 | 1 digest |

Truy vết (policy báo cáo): 30/30 lượt finding KPI-1 khớp dòng XML, tên dịch vụ và SHA-256.

## Dashboard A/B/C (đo trên nội dung render, mọi trang của từng mức)

| Mức | Số trang | L1 | L2 | L3 | L4 | Tổng mắt xích | Ký tự hiển thị |
|---|---|---|---|---|---|---|---|
| A | 1 | 0/5 | 0/5 | 0/5 | 0/5 | 0/4 | 8,279 |
| B | 3 | 0/5 | 5/5 | 0/5 | 0/5 | 1/4 | 33,063 |
| C | 5 | 5/5 | 5/5 | 5/5 | 5/5 | 4/4 | 54,293 |

Kiểm tra rò rỉ giữa điều kiện (số run đạt): A_hides_kpi 5/5, A_hides_risk_status 5/5, A_hides_recommendation 5/5, B_hides_recommendation 5/5, B_shows_pipeline_kpi 5/5, C_shows_pipeline_kpi 5/5, C_shows_recommendation 5/5

## Lỗi tiêm (số run phát hiện)

| Mã | Lỗi | Phát hiện |
|---|---|---|
| F1 | Sửa 1 byte trong bản sao file XML (giả lập bằng chứng bị chỉnh) | 5/5 |
| F2 | Xóa file XML trong bản sao thư mục bằng chứng | 5/5 |
| F3 | XML hỏng (thiếu thẻ đóng) | 5/5 |
| F4 | Policy sai (toán tử ngưỡng không hợp lệ) | 5/5 |
| F5 | Dữ liệu dạng SQL còn lưu kết quả policy 1.0 (mô phỏng DB thật chưa đồng bộ) | 5/5 |
| F6 | Finding bị nhân đôi | 5/5 |
| F7 | Sửa file cấu hình thực nghiệm sau khi khóa đáp án | 5/5 |
| F8 | Câu lệnh ghi đi qua tầng truy vấn dashboard | 5/5 |

## Chi phí tính toán (thời gian máy)

| Policy | Median (ms) | CI 95% bootstrap (ms) | Min–max (ms) | Bộ nhớ đỉnh (MiB) |
|---|---|---|---|---|
| 1.0 | 50.5 | 41.6–70.9 | 41.6–70.9 | 0.23 |
| 1.2-nmap-service-alias | 34.0 | 28.8–74.3 | 28.8–74.3 | 0.15 |
| 1.3-bindshell-variant | 37.4 | 24.5–173.0 | 24.5–173.0 | 0.15 |

Render toàn bộ trang A/B/C bằng Streamlit AppTest mỗi run: 5.6, 4.9, 4.5, 3.9, 5.9 s.

Biểu đồ: `charts/kpi1_policy.png`, `charts/trace_links_abc.png`, `charts/build_time_runs.png`.
