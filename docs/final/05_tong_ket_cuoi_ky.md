# DT149 – Tổng kết cuối kỳ (phương pháp, kết quả, lỗi, hạn chế, chi phí, đóng góp)

> Ngày 2026-12-14. Mọi con số dưới đây được tính từ bằng chứng lab thật hoặc từ lần chạy thật có lưu artifact. **Chưa có số liệu thực nghiệm với người tham gia.**
>
> Phạm vi hoàn thành: **S03 đã hoàn thành** (bằng chứng thật, KPI, rủi ro, khuyến nghị, truy vết, dashboard A/B/C, công cụ thực nghiệm đã khóa đáp án). **S01, S02, S04 chưa triển khai** vì chưa có bằng chứng lab; chỉ có danh mục và giao thức thu thập ([04](04_mo_rong_kich_ban.md)).

## 1. Phương pháp

1. **Bằng chứng:** Nmap 7.99 `-sV` từ Kali tới Metasploitable 2 (Host-only, 2026-10-20). File `dt149_s03_official_20261020.xml`, SHA-256 `7b772ca2…b005d7`, khớp `official_sha256.txt`.
2. **Finding:** mỗi port `state="open"` là 1 finding (đơn vị: port đang mở; ftp 21 và 2121 tính 2). Parser được kiểm chéo với file `.nmap` cùng lần quét (test `test_official_xml_matches_nmap_companion`).
3. **KPI và mức chấp nhận rủi ro (policy 1.2, baseline chính thức):** KPI-1 = số finding có dịch vụ thuộc `high_risk_services` (sau chuẩn hóa tên Nmap), ngưỡng `= 0` khóa trước khi quét. KPI-2 = % finding ngoài `approved_service_baseline`, chưa có ngưỡng.
4. **Interpretation:** R-S03 vượt ngưỡng khi bất kỳ KPI có ngưỡng nào vượt; tác động kinh doanh và bối cảnh tài sản là giả định kịch bản.
5. **Action:** quy tắc khuyến nghị theo trạng thái KPI-1 (WITHIN → O1, EXCEEDED → O2, O3 chấp nhận tạm thời). Chỉ khuyến nghị, không thực thi.
6. **Truy vết:** Phương án → R-S03 → KPI → Finding → file gốc, có tính lại SHA-256 và vị trí dòng `<port>` trong XML.
7. **Dashboard A/B/C và thực nghiệm:** xem [03_giao_thuc_thuc_nghiem.md](03_giao_thuc_thuc_nghiem.md).

## 2. Kết quả thật đến thời điểm này

### 2.1 Kịch bản S03 theo baseline 1.2 (tính lại từ file XML; trùng với DB thử nghiệm sau `init` + `ingest`)

| Chỉ số | Giá trị | Ngưỡng | Trạng thái |
|---|---|---|---|
| Dịch vụ mở | 24 trên 1 tài sản | — | — |
| KPI-1 | 6 (ftp 21, telnet 23, exec 512, login 513, shell 514, ftp 2121) | = 0 | VƯỢT |
| KPI-2 | 91,67% (22/24) | chưa có | tham khảo |
| R-S03 | — | — | VƯỢT mức chấp nhận |
| Khuyến nghị | O2 – Khắc phục; O3 chấp nhận tạm thời; O1 không khuyến nghị | | |

### 2.2 Ba lần chạy tái lập pipeline (`experiments/pipeline_runs/20261214T155359Z/`)

| Nguồn | Số lần | Kết quả giống hệt nhau | Thời gian/lần | Bộ nhớ đỉnh |
|---|---|---|---|---|
| XML | 3 | Có (digest `607d8733…`) | 0,023–0,031 s | ≤ 0,22 MiB |
| SQL Server thật (SELECT) | 3 | Có (digest `607d8733…`) | 0,034–0,147 s (lần đầu gồm mở kết nối) | ≤ 0,28 MiB |

Hai nguồn cho cùng digest (digest không còn chứa `finding_id` của DB). Ở nguồn SQL Server thật, dashboard tính lại từ 24 finding nên ra KPI-1 = 6, nhưng báo **4 điểm lệch** vì DB còn lưu kết quả policy 1.0 (xem 2.6). Pipeline tất định nên không cần seed; seed 149 chỉ dùng cho phân nhóm người tham gia và bootstrap.

### 2.3 Độ nhạy theo phiên bản policy (tính lại từ cùng bằng chứng, `decision.sensitivity`)

| Policy | Vai trò | KPI-1 | Port tính vào | R-S03 | Khuyến nghị |
|---|---|---|---|---|---|
| 1.0 (so khớp nguyên văn tên Nmap) | Lịch sử, giữ nguyên | 3 | 21, 23, 2121 | VƯỢT | O2 |
| **1.2-nmap-service-alias** | **Baseline chính thức** | **6** | 21, 23, 512, 513, 514, 2121 | VƯỢT | O2 |
| 1.3-bindshell-variant | Biến thể phân tích, không phải baseline | 7 | thêm 1524 | VƯỢT | O2 |

Kết luận: quyết định ổn định với cả 3 phiên bản; chỉ độ lớn KPI-1 thay đổi.

**Đánh giá kỹ thuật port 1524 (D1).** Nmap nhận diện bằng probe (conf 10), product "Metasploitable root shell": một cổng trả về shell root không xác thực, truyền dạng rõ. Về tính chất nó thỏa tiêu chí của nhóm rủi ro cao. Tuy vậy nó **không** được đưa vào baseline vì (1) danh sách đã khóa ở 1.0, thêm sau khi thấy kết quả là thay đổi hậu nghiệm; (2) trong tổ chức thật, một bind shell đang lắng nghe là dấu hiệu bị cài backdoor, thuộc giai đoạn Under Attack và vai trò Controlling & Monitoring, chứ không chỉ là phơi lộ dịch vụ ở giai đoạn Routine. Biến thể 1.3 được khai báo riêng trong `policy.variants`, không dùng cho dashboard chính, đáp án thực nghiệm hay DB.

**D2 (ngưỡng KPI-2) và D3 (tolerance): chưa xác định.** Bài báo không cho thang đo và lab không có căn cứ; KPI-2 chỉ để tham khảo và không quyết định trạng thái R-S03.

**Kiểm tra quy tắc R-S03 và O1/O2/O3.** R-S03 = VƯỢT khi bất kỳ KPI có ngưỡng nào vượt; hiện chỉ KPI-1 có ngưỡng (`= 0`), nên R-S03 phụ thuộc duy nhất KPI-1. Quy tắc: WITHIN → O1 khuyến nghị; EXCEEDED → O2 khuyến nghị, O3 chấp nhận tạm thời, O1 không khuyến nghị. Với KPI-1 = 3, 6 hay 7 đều cho cùng kết quả (test `test_sensitivity_counts_match_evidence`).

### 2.4 Kiểm thử

119 test (unit, integration, negative): **118 PASS, 1 skip** khi không có SQL Server; **119 PASS** khi chạy với SQL Server thật (chỉ SELECT). Chạy lại ngày 14/12/2026 sau mọi thay đổi. Gồm: parser (XML hỏng, sai root, thiếu portid), policy sai (toán tử, kiểu ngưỡng, phương án không tồn tại, KPI điều khiển không có ngưỡng), dữ liệu thiếu/trùng/không open, file bằng chứng bị sửa/mất, path traversal, DB lệch policy, chặn câu lệnh ghi, không có lệnh hệ thống/mạng trong tầng trình bày, phân nhóm cân bằng và tái lập, khóa đáp án phát hiện thay đổi, file kết quả hỏng, phân tích khi không có dữ liệu, một buổi pilot end-to-end qua app, buổi chính thức bị từ chối khi chưa khóa và được chấp nhận với đáp án đã khóa, biến thể policy không làm đổi baseline, số đếm độ nhạy khớp bằng chứng, digest giống nhau giữa XML và SQL, khóa phát hiện file cấu hình bị sửa, `sync_check` từ chối DB không phải DB thử nghiệm.

### 2.5 Thực nghiệm với người tham gia

**Chưa thực hiện.** Không có Decision Time, Comprehension, Traceability nào được đo. Không có file `experiments/results/raw_results.jsonl`. Đáp án S03 đã khóa ngày 14/12/2026 (`experiments/answer_keys/S03.json`, policy 1.2, digest đáp án `7a1b94d8…`); app đã được kiểm tra ở chế độ chính thức: khóa hợp lệ, phân nhóm P03 → C (ảnh `experiment_dieu_phoi_khoa_OK.jpg`). Bộ tài liệu buổi thử: [06](06_bo_tai_lieu_buoi_thu_nghiem.md).

### 2.6 Đồng bộ dữ liệu XML ↔ SQL Server

| Kiểm tra | Kết quả |
|---|---|
| DB thật (chỉ SELECT, xuất ở `experiments/db_snapshots/`) | 1 evidence, 24 finding, KPI-1 = 3 và KPI-2 = 91,67 ghi theo policy `1.0-locked-pre-official-scan`, R-S03 VƯỢT, 25 liên kết KPI→Finding. **Chưa đồng bộ 1.2**, chưa chạy `init`/`ingest` vì cần phê duyệt riêng |
| DB thử nghiệm riêng (LocalDB `DT149_TEST_SYNC`, tạo rồi xóa sau khi kiểm, `experiments/db_sync_tests/20261214T155121Z/`) | 9/9 đạt: lệnh chạy thành công; chạy `init`+`ingest` hai lần cho cùng trạng thái; không nạp trùng evidence; DB khớp policy; KPI, trạng thái rủi ro và digest trùng với XML; trạng thái policy 1.0 dựng lại trên DB thử trùng với DB thật và bị phát hiện lệch (4 điểm) trước khi đồng bộ |

**Quyết định 15/12/2026:** không đồng bộ DB thật. Nguồn dữ liệu chính cho demo và thực nghiệm cuối kỳ là **file XML** (`DT149_DATA_SOURCE=xml`). DB thật vẫn giữ dữ liệu policy 1.0 (KPI-1 = 3), chưa đồng bộ, chỉ được đọc bằng SELECT. Mọi số liệu, ảnh màn hình (trừ trang Kiểm tra hệ thống, cố ý chụp DB thật để minh chứng độ lệch) và đáp án thực nghiệm trong báo cáo đều theo nguồn XML. Nếu sau này đồng bộ, theo kiểm chứng trên DB thử nghiệm, KPI-1 trong DB sẽ thành 6 và evidence, 24 finding được giữ nguyên.

## 3. Phân tích lỗi (đã phát hiện và xử lý)

| Lỗi | Nguyên nhân | Ảnh hưởng | Xử lý |
|---|---|---|---|
| KPI-1 đếm thiếu 3 | Policy dùng tên rsh/rlogin/rexec, Nmap dùng shell/login/exec | KPI-1 = 3 thay vì 6; trạng thái không đổi | Policy 1.2 thêm bảng ánh xạ; giữ tính lại được 1.0 |
| Port 513 nhận diện yếu | Nmap chỉ đoán theo số cổng (conf 3) | Có thể sai tên dịch vụ | Gắn cờ trong bảng kỹ thuật, truy vết và giải thích |
| DB lưu giá trị cũ | Policy đổi nhưng DB chưa ingest lại | Dashboard có thể hiện số cũ | Dashboard tính lại từ findings và báo lệch; `store_evaluation` nay ghi `policy_version` |
| Không xác minh file gốc | Truy vết chỉ đọc SHA lưu trong DB | Không phát hiện file bị sửa | Tính lại SHA-256, đối chiếu manifest và `official_sha256.txt` |
| Login dashboard có quyền ghi | Dùng chung login Windows (có ALTER/INSERT) | Rủi ro ghi nhầm | Chặn ở `assert_read_only`; khuyến nghị login db_datareader |
| Lỗi app thực nghiệm | Tên khóa `keys` trùng phương thức session_state | Không lưu được bản ghi | Phát hiện bởi test end-to-end, đã sửa |
| Digest phụ thuộc nguồn dữ liệu | Brief từ SQL chứa `finding_id` | Đáp án khóa từ XML bị từ chối khi đọc SQL | Bỏ `finding_id` khỏi digest; test `test_digest_same_for_xml_and_sql_frames` |
| Khóa đáp án không bắt sửa cấu hình | Lock chỉ so digest brief | Sửa câu hỏi/protocol sau khi khóa không bị phát hiện | Lock lưu thêm hash 4 file cấu hình; app chặn nếu khác |
| Cột "Finding ID" hiện "None" | Nguồn XML không có khóa DB | Gây khó hiểu cho người xem | Ẩn cột khi rỗng |

## 4. Hạn chế

Xem [02_anh_xa_bai_bao.md](02_anh_xa_bai_bao.md) mục 5. Thêm: mới có 1 kịch bản nên thiết kế thực nghiệm buộc là between-subjects; C vs B không tách riêng truy vết; quét chỉ TCP top-1000.

## 5. Chi phí triển khai

| Hạng mục | Giá trị |
|---|---|
| Phần cứng | 1 laptop Windows 11 (Intel), VMware Workstation, SQL Server Express |
| Phần mềm | Miễn phí: Python 3.13, pandas, numpy, scipy, pyodbc, Streamlit, Nmap, SQL Server Express |
| Thời gian tính toán | < 0,25 s / lần dựng Decision Brief; < 0,3 MiB bộ nhớ Python; quét Nmap 177 s |
| Mã nguồn | ~3 600 dòng Python (gồm ~1 100 dòng test) |
| Chi phí mỗi buổi thực nghiệm | ~15–20 phút/người + người điều phối; không cần mạng ngoài |

## 6. Đóng góp riêng của DT149

1. Vận hành hóa khung Harel & Carmeli thành chuỗi dữ liệu kiểm chứng được từ bằng chứng lab thật đến phương án quyết định (bài báo không có metric hay dữ liệu kỹ thuật).
2. Evidence Traceability có xác minh toàn vẹn (SHA-256 tính lại, vị trí trong file gốc), đáp ứng khoảng trống L7.
3. Policy có phiên bản và phân tích độ nhạy công khai, kể cả thay đổi sau khi quét.
4. Ba mức trình bày so sánh được trên cùng dữ liệu, cùng công cụ thực nghiệm có đáp án khóa bằng hash, phân nhóm tái lập theo seed và tiêu chí thành công khóa trước.

DT149 **không** tuyên bố tái lập hay vượt kết quả của bài báo (bài báo không có kết quả số) và chưa có bằng chứng thực nghiệm về hiệu quả dashboard.

## 7. Minh chứng cho báo cáo

| Minh chứng | Đường dẫn |
|---|---|
| Bằng chứng gốc + checksum | `data/raw/nmap/` |
| Policy có lịch sử phiên bản | `config/policy.json` |
| Kết quả chạy tái lập | `experiments/pipeline_runs/20261214T155359Z/` |
| Trạng thái DB thật trước đồng bộ | `experiments/db_snapshots/DT149_pre_sync_policy1.0_20261214T154910Z.json` |
| Kiểm chứng init/ingest trên DB thử nghiệm | `experiments/db_sync_tests/20261214T155121Z/` |
| Protocol, câu hỏi, đáp án đã khóa | `experiments/protocol.json`, `experiments/tasks/S03.json`, `experiments/answer_keys/S03.json` |
| Ảnh màn hình (nguồn XML, trừ trang kiểm tra hệ thống đọc SQL Server thật) | `docs/final/screenshots/`: A dữ liệu kỹ thuật, B tổng quan, C tổng quan, C khuyến nghị, C truy vết, kiểm tra hệ thống, app thực nghiệm (điều phối, hướng dẫn, task C) |
| Manifest toàn bộ file | `MANIFEST.sha256` (`python -m src.manifest --check`) |
