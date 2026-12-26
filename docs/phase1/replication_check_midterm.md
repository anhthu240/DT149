# DT149 – Đối chiếu tái hiện giữa kỳ (R1–R5, N1–N7)

> Ngày kiểm tra: 2026-11-10. Phạm vi: **S03 – Network Exposure, phase Routine, vai trò Advising & Guidance** (theo `research_design_and_midterm_scope.md`, mục 8).
> Căn cứ: `paper_replication_sheet.md` (mục 20–22) và Harel & Carmeli (2025), Table 1 (p. 3), Table 2 (p. 5), văn bản p. 4.
> Nội dung do DT149 tự đề xuất được đánh dấu **[DT149]**.

**Kết luận:** lát cắt S03 / Routine / Advising & Guidance đã có đủ ba bước Scanning → Interpretation → Action của paper, mỗi bước có key practice và key inquiry gốc của Table 2. Đây là **tái hiện có chọn lọc một ô** của khung (1 phase × 1 vai trò), **không phải** tái hiện đầy đủ khung 3 phase × 2 vai trò. Còn một số điểm chưa đạt, liệt kê ở cuối.

## 1. Những gì đã hoàn thiện lần này

| Hạng mục | Thay đổi | File |
|---|---|---|
| Interpretation – business impact | `risk.business_impact` của R-S03 trước đây là `null`, nay có mô tả định tính, ghi rõ là tác động tiềm ẩn, không có ước lượng tài chính | `config/policy.json` |
| Interpretation – mức quan trọng / tolerance | Thêm `asset_context` theo 4 tiêu chí paper nêu ở p. 4 (mức quan trọng của tài sản, mức nhạy cảm thông tin, quy trình, tolerance), kèm cột căn cứ. Chỗ nào evidence không cho biết thì ghi "chưa xác định", không tự đặt số | `config/policy.json` |
| Action – khuyến nghị | Thêm `recommendation_rule` và hàm `recommend()`: KPI-1 WITHIN → O1; EXCEEDED → O2 (O3 chấp nhận được tạm thời, O1 không khuyến nghị); trạng thái khác → không khuyến nghị. Mỗi luật có lý do và hệ quả dự kiến. Hàm chỉ trả kết quả, không thực thi hành động kỹ thuật, không ghi DB | `src/risk_engine.py`, `config/policy.json` |
| Dashboard theo S → I → A | 5 trang: Tổng quan (tóm tắt 3 bước), Scanning, Interpretation, Action, Truy vết. Mỗi trang Scanning/Interpretation/Action hiển thị key practice và key inquiry của Routine, trích nguyên văn Table 2 (p. 5) | `src/app.py` |

Không đổi: dữ liệu Nmap gốc, ID (R-S03, KPI-1, KPI-2, S03, S03-O1..O3), danh sách `high_risk_services`, `approved_service_baseline`, công thức và ngưỡng KPI, `policy_version`, `src/db.py`, `sql/schema.sql`, `.env`.

Kết quả hiện tại với official scan `dt149_s03_official_20261020.xml` (tính lại từ file XML, không qua DB): 24 dịch vụ mở; KPI-1 = 3 (VƯỢT appetite); KPI-2 = 91,67% (chưa có ngưỡng); R-S03 = EXCEEDED; khuyến nghị = **O2 – Remediate**.

## 2. Đối chiếu R1–R5 (những gì DT149 cam kết tái hiện)

| Mã | Tiêu chí | Kết quả | Bằng chứng |
|---|---|---|---|
| R1 | Scanning → Interpretation → Action là khung tổ chức dashboard | **Đạt** (cho lát cắt S03) | `src/app.py`: `PAGES` có trang Scanning / Interpretation / Action; thanh `sia_flow()` hiện trên mọi trang; trang Tổng quan có 3 thẻ tóm tắt theo 3 bước |
| R2 | Giữ 3 phase; mỗi scenario được gán phase | **Đạt một phần** | S03 gán `Routine` (`policy.json → scenario.phase`), hiện ở trang Action và sidebar. Under Attack / Recovery chưa có scenario nào: đúng phạm vi giữa kỳ, để cuối kỳ (S02, S04) |
| R3 | Giữ 2 vai trò board; mỗi scenario **và decision option** được gán vai trò | **Đạt một phần** | S03 gán `Advising & Guidance`. Decision option chưa có trường vai trò riêng, chỉ kế thừa từ scenario. Controlling & Monitoring chưa xuất hiện (thuộc S01, S02, cuối kỳ) |
| R4 | Dùng key inquiry của Table 2 làm câu hỏi định hướng | **Đạt** (ô Routine) | `src/app.py → TABLE2_ROUTINE`: key practice + key inquiry nguyên văn p. 5 cho cả 3 bước, hiện bằng `paper_box()` trên từng trang. Câu hỏi board của S03 là câu do DT149 viết, ghi riêng |
| R5 | "What, not how": board view trình bày tác động, appetite, lựa chọn | **Đạt** | Trang Tổng quan, Interpretation, Action chỉ hiện KPI, trạng thái appetite, business impact, phương án. Chi tiết kỹ thuật (port, version) nằm ở trang Scanning và Truy vết |

## 3. Đối chiếu N1–N7 (những gì DT149 chủ động không tái hiện)

| Mã | Nội dung không tái hiện | Kết quả | Bằng chứng |
|---|---|---|---|
| N1 | Multiple case study, theoretical sampling, narrative analysis | **Đúng phạm vi** | Không có module/dữ liệu case study nào trong `src/`, `data/` |
| N2 | Các case thật (SolarWinds, Colonial Pipeline…) | **Đúng phạm vi** | Dashboard không dẫn case thật; chỉ trích key practice/inquiry, không trích phần Example của Table 2 |
| N3 | Điều chỉnh xuyên văn hóa | **Đúng phạm vi** | Không có trong code |
| N4 | Khuyến nghị cơ cấu quản trị (ủy ban, onboarding 90 ngày) | **Đúng phạm vi** | Không có trong code |
| N5 | Nghiên cứu dọc, khảo sát, quan sát board thật | **Đúng phạm vi** | Chưa có participant; thí nghiệm là việc cuối kỳ |
| N6 | Các con số trích dẫn (67%, 19%, 73%…) | **Đúng phạm vi** | Không xuất hiện trong dashboard |
| N7 | Quyết định thật (ransom, công bố SEC) | **Đúng phạm vi** | O1–O3 là phương án giả lập; dashboard ghi rõ "chỉ khuyến nghị, không thực thi hành động kỹ thuật" |

## 4. Còn thiếu hoặc cần thu quyết định

1. **DB chưa có business_impact.** Code đọc business impact từ `policy.json`. Để cột `dbo.risks.business_impact` cũng có giá trị, chạy `python -m src.db init` trên máy (lệnh này chỉ upsert định nghĩa, không đụng evidence hay KPI). Mình không chạy lệnh này.
2. **Quy tắc khuyến nghị và asset_context được thêm sau official scan.** Đã ghi rõ trong `policy.json → policy_addendum`. Quy tắc chỉ dựa trên ngưỡng KPI-1 = 0 đã khóa từ trước, nhưng khi báo cáo cần nói thẳng thứ tự này.
3. **Mức quan trọng "Cao" của asset là giả định kịch bản**, không đo được trong lab. Mức nhạy cảm thông tin và tolerance thời gian (kiểu 4 giờ / 4 ngày ở p. 4) đang để "chưa xác định" vì không có căn cứ.
4. **KPI-2 chưa có ngưỡng appetite**, nên chỉ để tham khảo.
5. **Có thể KPI-1 đang đếm thiếu (chưa sửa, cần thu quyết định).** Policy so khớp theo tên dịch vụ `rsh`, `rlogin`, `rexec`, nhưng Nmap đặt tên các port 512/513/514 là `exec`, `login`, `shell`. Vì vậy hiện KPI-1 = 3 chỉ gồm telnet và 2 ftp. Port 1524 (`bindshell`) cũng không nằm trong danh sách. Sửa danh sách sẽ đổi giá trị KPI đã khóa, nên mình chưa đụng vào.
6. **Decision option chưa có vai trò board riêng** (R3 mới đạt một phần).
7. **Slide giữa kỳ chưa cập nhật** theo dashboard mới.

## 5. Cách đã kiểm tra

- Chạy 5 trang bằng Streamlit `AppTest` trên một bản sao tạm: (a) không có DB → mọi trang hiện "Waiting for authorized LAB evidence", không lỗi; (b) thay lớp DB bằng bảng dựng từ chính file official XML (chỉ trong bản sao tạm, không đưa vào project) → không exception, trang Action hiện O2 là khuyến nghị. Có chụp màn hình để kiểm tra bố cục.
- **Chưa** chạy với SQL Server thật trên máy thu.
