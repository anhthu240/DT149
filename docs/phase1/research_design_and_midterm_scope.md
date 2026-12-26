# DT149 – Research Design & Midterm MVP Scope (Phase 1 – Step 2)

> **Nền tảng:** `docs/phase1/paper_replication_sheet.md` (Step 1, đã chấp nhận). File này không viết lại Step 1, chỉ khóa thiết kế nghiên cứu và phạm vi prototype giữa kỳ.
> Nội dung do DT149 tự đề xuất (không phải lời paper) được đánh dấu **[DT149]**.
> **Chưa có dữ liệu LAB nào được thu thập.** Mọi chỗ cần dữ liệu thật được ghi **[CHỜ DATA]**. Không có kết quả, số liệu hay output Nmap nào trong file này là dữ liệu thật.

**Giải thích nhanh:** Step 1 trả lời "paper nói gì". Step 2 trả lời "DT149 sẽ đo cái gì, đo ai, đo thế nào" (research design) và "giữa kỳ cần chạy được đúng phần nào" (MVP). Mục tiêu là sau file này có thể bắt tay ngay vào thu thập Nmap evidence và code prototype mà không phải bàn lại thiết kế.

---

## 1. Final Research Questions

Sau khi kiểm tra, **giữ nguyên cả 3 RQ**, không sửa câu chữ. Không phát hiện lỗi phương pháp luận buộc phải sửa; chỉ bổ sung ghi chú phạm vi để tránh hiểu sai khi viết báo cáo.

| RQ | Nội dung (chốt) | So sánh chính | Metric chính |
|---|---|---|---|
| **RQ1** | Does a board-oriented cybersecurity dashboard improve cybersecurity risk comprehension compared with a technical security dashboard? | B vs A | KPI/Risk Comprehension |
| **RQ2** | Does presenting risk appetite, strategic scenarios and decision options reduce the time required to make cybersecurity governance decisions? | B vs A | Decision Time |
| **RQ3** | Does explicit linkage between technical evidence, metrics, risks, KPIs and decisions improve decision traceability? | **B vs C** (chính), B vs A (phụ) | Traceability |

**Ghi chú phương pháp luận [DT149]:**

- **RQ2 là "gói can thiệp" (compound treatment).** Condition B cùng lúc thêm risk appetite, scenario và decision options, nên so sánh B vs A chỉ cho biết *cả gói* có giảm thời gian hay không, không tách được đóng góp riêng của từng thành phần. Đây là giới hạn được chấp nhận, ghi rõ trong báo cáo; DT149 không tuyên bố thành phần nào gây ra hiệu ứng.
- **RQ2 cần chặn hiểu sai "nhanh hơn = tốt hơn".** Quyết định nhanh nhưng sai không phải là cải thiện. Vì vậy H2 kèm điều kiện không giảm chất lượng (xem mục 2, metric phụ ở mục 4).
- **RQ3 dùng C làm đối chứng chính** vì C giống hệt B, chỉ bỏ phần liên kết truy vết. Đây là cách duy nhất trong thiết kế tách được đóng góp riêng của Evidence Traceability.
- **Phạm vi tuyên bố:** cả 3 RQ chỉ được trả lời trong điều kiện thí nghiệm của DT149 (surrogate participants, lab evidence, mẫu nhỏ). Kết quả là **exploratory**, không phải kiểm định khung Harel & Carmeli (2025) cho board thật (nhất quán với Step 1, mục 23).

## 2. Hypotheses H1–H3

Mỗi giả thuyết có dạng: điều kiện so sánh → metric đo được → hướng kỳ vọng. Giả thuyết không (H0) là "không có khác biệt".

| H | Giả thuyết (đo được) | H0 |
|---|---|---|
| **H1** (RQ1) | Trên cùng scenario và cùng evidence, điểm **KPI/Risk Comprehension** (% câu trả lời đúng) của participant khi dùng **B – Board-oriented Dashboard** cao hơn khi dùng **A – Technical Dashboard**. | Không có khác biệt điểm comprehension giữa B và A. |
| **H2** (RQ2) | Trên cùng scenario, **Decision Time** (giây) với **B** thấp hơn với **A**, trong khi điểm comprehension và Decision Quality với B **không thấp hơn** A. | Không có khác biệt Decision Time giữa B và A. |
| **H3** (RQ3) | Điểm **Traceability** (% mắt xích truy đúng) với **B** cao hơn với **C – Proposed-NoTrace**; phụ: B cao hơn A. | Không có khác biệt điểm traceability giữa B và C. |

**Những gì H1–H3 KHÔNG nói [DT149]:**

- Không nói DT149 kiểm định toàn bộ framework của paper (scanning–interpretation–action qua 3 phase, vai trò board, văn hóa tổ chức...). DT149 chỉ kiểm tra một phần nhỏ được vận hành hóa: cách *trình bày* thông tin rủi ro cho người ra quyết định.
- Không nói kết quả áp dụng cho board thật. "Hỗ trợ H1" chỉ có nghĩa là "trong thí nghiệm này, với những participant này, B cho điểm cao hơn A".
- Phương pháp kiểm định thống kê cụ thể sẽ chốt ở phase thiết kế thí nghiệm. Hướng dự kiến: thống kê mô tả (median, IQR) + kiểm định phi tham số cho mẫu nhỏ, có ghi effect size. **Không làm ở giữa kỳ.**

## 3. Participants / evaluation object

**Chưa tuyển participant, chưa chạy experiment.** Mục này chỉ định nghĩa.

| Khái niệm | Định nghĩa chốt [DT149] |
|---|---|
| **Participants cuối kỳ** | Người tham gia tình nguyện đóng vai người ra quyết định cấp board: ưu tiên sinh viên năm cuối/học viên ngành CNTT, ATTT, quản trị kinh doanh, hoặc người đi làm có vai trò quản lý. Có tiêu chí loại trừ: người đã tham gia xây dựng DT149 hoặc đã xem trước đáp án. Số lượng cụ thể chốt ở phase thí nghiệm (nên là bội số của 3 để cân bằng thứ tự condition). |
| **Vì sao gọi là surrogate / simulated board decision makers** | Họ **không phải** thành viên hội đồng quản trị thật. Họ *thay thế* (surrogate) board trong một bài tập *mô phỏng* (simulated), giống tabletop exercise mà paper khuyến nghị (p. 9–10). Gọi đúng tên như vậy để người đọc không hiểu nhầm rằng DT149 đã thử nghiệm với board thật. Đây là giới hạn chính về external validity. |
| **Unit of analysis** | **Một decision task** = một participant xử lý một scenario dưới một dashboard condition. Mỗi task sinh ra một bộ đo: Decision Time, Comprehension score, Traceability score (+ metric phụ). |
| **Experiment run** | **Một run** = một buổi hoàn chỉnh của một participant: hướng dẫn chung → các decision task theo thứ tự đã gán → kết thúc. Thứ tự condition và cặp scenario–condition được sinh từ một **random seed ghi lại trong log**, để run có thể tái lập. |

**Thiết kế mặc định [DT149]: within-subjects có cân bằng (counterbalanced).** Mỗi participant dùng cả 3 condition A, B, C, mỗi condition trên một scenario khác nhau (không gặp lại cùng scenario, tránh "nhớ đáp án"). Thứ tự condition xoay vòng theo Latin square để mỗi condition xuất hiện ở mỗi vị trí như nhau. Lý do chọn: mẫu nhỏ, within-subjects cần ít người hơn between-subjects. Rủi ro còn lại (learning effect, scenario khó dễ khác nhau) được ghi là giới hạn và sẽ chốt chi tiết ở phase thí nghiệm.

## 4. Independent / Dependent Variables

### Independent variable (biến độc lập)

**Dashboard condition**, 3 mức: **A** (Technical – Baseline), **B** (Board-oriented – Proposed), **C** (Proposed-NoTrace – Ablation). Chi tiết ở mục 5.

### Dependent variables chính (biến phụ thuộc)

| Metric | Trả lời RQ | Kiểu dữ liệu |
|---|---|---|
| **Decision Time** | RQ2 / H2 | Liên tục, giây |
| **KPI/Risk Comprehension** | RQ1 / H1 | Tỷ lệ % (0–100) |
| **Traceability** | RQ3 / H3 | Tỷ lệ % (0–100) |

### Secondary metrics (metric phụ, không dùng để kết luận RQ)

| Metric phụ | Vì sao cần | Cách đo sơ bộ |
|---|---|---|
| **Decision Quality** | Chặn hiểu sai ở RQ2: nếu B nhanh hơn nhưng chọn phương án tệ hơn thì không phải cải thiện (speed–accuracy trade-off). | So option participant chọn với **reference option** do nhóm xác định trước từ dữ liệu và risk appetite: 2 = trùng reference, 1 = chấp nhận được (có lập luận hợp lý), 0 = trái risk appetite. Reference và rubric chấm khóa trước khi chạy thí nghiệm. |
| **Confidence** | Giúp diễn giải: participant có *cảm thấy* hiểu không, có tự tin quá mức với C hay A không. | Likert 1–5 sau mỗi task. Chỉ báo cáo mô tả. |

### Biến kiểm soát (giữ cố định giữa các condition)

Cùng technical evidence, cùng scenario text, cùng câu hỏi và đáp án, cùng thiết bị/trình duyệt, cùng hướng dẫn, cùng giới hạn thời gian.

## 5. Baseline / Proposed / Variant

| Condition | Vai trò | Hiển thị gì | Không hiển thị gì |
|---|---|---|---|
| **A – Technical Dashboard** | Baseline | Bảng/biểu đồ kỹ thuật: host, port, service, version, số finding, mức độ nghiêm trọng kỹ thuật. Mô phỏng đúng vấn đề paper nêu: báo cáo nặng technical metrics (p. 2). | Risk, KPI theo ngôn ngữ kinh doanh, risk appetite, scenario, decision options, liên kết truy vết. |
| **B – Board-oriented Dashboard** | Proposed | Board KPI có ngưỡng, risk + business impact, trạng thái so với risk appetite (trong/vượt), board scenario gắn phase và role, 2–3 decision options kèm hệ quả dự kiến, **Evidence Traceability** (bấm từ decision → risk → KPI → finding → raw evidence). | Không thiếu thành phần nào. |
| **C – Proposed-NoTrace** | Ablation / Variant | Giống B hoàn toàn. | **Bỏ liên kết truy vết**: không có đường bấm từ decision xuống evidence. Dữ liệu kỹ thuật vẫn có ở một tab riêng nhưng không được nối với risk/KPI/decision. |

**Nguyên tắc công bằng [DT149]:** cả 3 condition dùng **cùng một bộ dữ liệu** trong SQL Server; chỉ khác cách trình bày. Nhờ vậy khác biệt kết quả (nếu có) đến từ cách trình bày, không từ dữ liệu.

## 6. Operational definition của 3 metric

> **Phân biệt với paper:** Harel & Carmeli (2025) **không đo** ba metric này (Step 1, mục 16). Paper chỉ *đề xuất* cho tương lai "response time metrics during simulated breaches" ở cấp **tổ chức/board** (p. 10). Decision Time của DT149 là thời gian của **một cá nhân** ra quyết định trên **một dashboard** trong bài tập mô phỏng, hẹp hơn nhiều. KPI/Risk Comprehension và Traceability là metric **do DT149 tự định nghĩa**; Traceability xuất phát từ khoảng trống L7, không có trong paper.

### 6.1 Decision Time

| Thành phần | Định nghĩa |
|---|---|
| **Bắt đầu** | Thời điểm màn hình scenario + dashboard được hiển thị, ngay sau khi participant bấm "Bắt đầu task" (sau khi đã đọc hướng dẫn chung). |
| **Kết thúc** | Thời điểm participant bấm "Gửi quyết định" sau khi chọn một decision option. |
| **Không tính** | Thời gian đọc hướng dẫn chung, thời gian trả lời câu hỏi comprehension và traceability (các câu này làm sau khi đã gửi quyết định). |
| **Đơn vị** | Giây (s), ghi bằng timestamp do ứng dụng tự lưu, không bấm giờ tay. |
| **Giới hạn** | Mặc định đề xuất 10 phút/task; quá giờ ghi là timeout và báo cáo riêng. Chốt lại ở phase thí nghiệm. |
| **Tổng hợp** | Median và IQR theo condition (thời gian thường lệch phải nên ưu tiên median). |

### 6.2 KPI/Risk Comprehension

**Đo khả năng hiểu cái gì:** participant có hiểu đúng *tình trạng rủi ro* mà dashboard thể hiện hay không, gồm 5 khía cạnh:

1. Rủi ro chính trong scenario là gì.
2. Rủi ro đó đang **trong hay vượt** risk appetite.
3. Giá trị KPI hiện tại so với ngưỡng có ý nghĩa gì (tốt/xấu, cần hành động không).
4. Tài sản/hoạt động kinh doanh nào bị ảnh hưởng (business impact).
5. Scenario đang ở phase nào (Routine / Under Attack / Recovery).

**Cách chấm sơ bộ:** mỗi scenario có khoảng 5 câu hỏi đóng (trắc nghiệm hoặc đúng/sai) ứng với 5 khía cạnh trên. Đúng = 1, sai = 0. **Score = số câu đúng / tổng số câu × 100%.** Đáp án được suy ra từ dữ liệu trong SQL Server và **khóa trước** khi chạy thí nghiệm. Câu hỏi giống nhau cho cả A, B, C (ở A, participant phải tự suy ra câu trả lời từ dữ liệu kỹ thuật; đó chính là điều RQ1 muốn kiểm tra).

### 6.3 Traceability

**Participant phải truy được chuỗi nào:**

```
Decision Option → Risk → KPI → Technical Finding → Raw Evidence
```

Tức là 4 mắt xích (link):

| Link | Participant phải chỉ ra |
|---|---|
| L1: Decision → Risk | Option đã chọn xử lý rủi ro nào. |
| L2: Risk → KPI | KPI nào đo rủi ro đó. |
| L3: KPI → Finding | Finding kỹ thuật cụ thể nào làm KPI có giá trị hiện tại. |
| L4: Finding → Raw Evidence | File evidence gốc nào chứa finding đó (ví dụ: tên file Nmap XML và host/port tương ứng). |

**Cách chấm sơ bộ:** mỗi link đúng = 1 điểm. **Score = số link đúng / 4 × 100%.** Đáp án lấy từ bảng liên kết trong SQL Server, khóa trước thí nghiệm. Ở A và C, participant vẫn có thể tự tìm trong dữ liệu kỹ thuật, chỉ là không có đường liên kết sẵn; nên metric đo được *mức độ dễ truy vết*, không phải "có hay không có dữ liệu".

## 7. Scenario mapping

Giữ đúng 4 scenario, **không thêm scenario mới**. Phase và board role nhất quán với Step 1 (mục 22). Cột "Evidence status" cho biết hiện tại **chưa có** evidence thật nào.

| Scenario | Technical evidence | Phase | Board role dự kiến | Quy tắc gán phase [DT149] | Evidence status |
|---|---|---|---|---|---|
| **S01 – Credential Exposure** | Telnet + Wireshark (bắt gói tin thấy thông tin đăng nhập truyền dạng rõ) | Routine | Controlling & Monitoring | Phát hiện điểm yếu trước sự cố, chưa có bằng chứng bị khai thác. | [CHỜ DATA] |
| **S02 – Authentication Risk** | Windows Security Event Logs (4624, 4625, 4648) | Routine; **Under Attack chỉ khi có điều kiện** | Controlling & Monitoring | Mặc định **Routine**. Chỉ xếp **Under Attack** nếu evidence cho thấy **chuỗi** xác thực bất thường, ví dụ nhiều 4625 (đăng nhập thất bại) lặp lại trong thời gian ngắn từ cùng nguồn/vào cùng tài khoản. Một event 4624/4625/4648 riêng lẻ **không** tự động chứng minh có tấn công (4624 là đăng nhập thành công bình thường, 4625 có thể chỉ là gõ sai mật khẩu, 4648 có thể là thao tác quản trị hợp lệ). Ngưỡng "lặp lại" cụ thể chốt khi có dữ liệu. | [CHỜ DATA] |
| **S03 – Network Exposure** | Nmap (XML/TXT) | Routine | Advising & Guidance (ưu tiên đầu tư hardening) | Quét chủ động để biết bề mặt tấn công, chưa có sự cố. | [CHỜ DATA] – **slice giữa kỳ** |
| **S04 – Malware Detection & Response** | Microsoft Defender + **EICAR** | Under Attack → Recovery | Cả hai | Under Attack = lúc Defender phát hiện; Recovery = sau quarantine và review. | [CHỜ DATA] |

**Lưu ý bắt buộc về EICAR:** EICAR là một **file kiểm thử antivirus vô hại (benign test file)** do tổ chức EICAR công bố, chỉ là một chuỗi ký tự mà mọi phần mềm antivirus được thống nhất nhận diện như "virus" để kiểm tra phần mềm có hoạt động không. **EICAR không phải malware thật**, không lây lan, không phá hoại. S04 vì vậy mô phỏng quy trình phát hiện–phản ứng, không chứng minh khả năng chống malware thật.

**Hạn chế đã biết (từ Step 1):** phase Recovery được lab evidence hỗ trợ yếu nhất (chỉ S04).

## 8. Midterm MVP scope

**Ý tưởng "vertical slice":** thay vì làm mỏng tất cả 4 scenario, giữa kỳ làm **trọn vẹn một lát cắt dọc**, từ dữ liệu thật trong LAB đến màn hình quyết định, để chứng minh toàn bộ chuỗi chạy được. Các scenario khác sau này chỉ cần "lặp lại" chuỗi này với nguồn dữ liệu khác.

```
Authorized VMware LAB
→ Nmap evidence thật (XML + TXT)
→ Preprocessing (Python/Pandas)
→ SQL Server
→ Technical Finding
→ Risk
→ KPI
→ 1 Board Scenario (S03)
→ Decision Options
→ Evidence Traceability
→ Streamlit Dashboard
```

**Slice được chọn: S03 – Network Exposure (Nmap)**, vì Nmap XML dễ tạo, dễ lưu, có cấu trúc rõ ràng để parse, và không cần cấu hình phức tạp như Windows logging hay Wireshark.

| Thành phần MVP | Phạm vi chốt [DT149] | Ghi chú |
|---|---|---|
| Real LAB data source | **1**: Nmap từ Kali quét Metasploitable 2 | Mục 10 |
| Assets | **1–2**: Metasploitable 2 bắt buộc; asset thứ 2 (nếu có) phải là VM trong cùng lab Host-only | Không quét máy ngoài lab |
| Technical Findings | Mỗi port/service mở mà Nmap thực sự ghi nhận = 1 finding | **[CHỜ DATA]**: danh sách finding chỉ có sau khi quét. Không liệt kê trước. |
| Risk chính | **R-S03: Network exposure** – tài sản để lộ dịch vụ mạng không cần thiết hoặc không an toàn, làm tăng bề mặt tấn công | 1 risk |
| KPI (1–2) | **KPI-1:** số dịch vụ rủi ro cao đang mở trên asset (dựa trên danh sách "high-risk services" do nhóm định nghĩa trước khi quét, ví dụ dịch vụ truyền dữ liệu không mã hóa hoặc dịch vụ quản trị từ xa). **KPI-2:** tỷ lệ % dịch vụ đang mở nằm ngoài danh sách dịch vụ được phép (approved service baseline). | Công thức, đơn vị, ngưỡng ghi vào KPI Dictionary khi implement. Giá trị KPI = **[CHỜ DATA]**. |
| Risk appetite | Ngưỡng đề xuất mặc định: KPI-1 = 0 là trong appetite; > 0 là vượt appetite. | Đây là **lựa chọn thiết kế**, không phải kết quả. Có thể điều chỉnh, nhưng phải chốt **trước** khi nhìn dữ liệu quét. |
| Scenario | **1**: S03 – Network Exposure, phase Routine, role Advising & Guidance. Câu hỏi cho board: "Có cần ưu tiên nguồn lực để giảm bề mặt tấn công của hệ thống này không?" | |
| Decision options (2–3) | **O1 – Accept & Monitor:** chấp nhận hiện trạng, quét lại định kỳ. **O2 – Remediate:** tắt/gỡ dịch vụ không cần thiết, hardening ngay. **O3 – Contain:** giữ dịch vụ nhưng giới hạn truy cập (firewall/segmentation) và theo dõi. | Option được *khuyến nghị* phụ thuộc vào giá trị KPI so với appetite, **không chọn trước**. |
| Evidence traceability | **1 chuỗi đầy đủ**: Decision Option → R-S03 → KPI → Finding (host:port/service) → Raw Evidence (tên file Nmap XML + SHA-256 + vị trí host/port trong file) | |
| Storage | SQL Server | |
| UI | Streamlit chạy được, hiển thị **view B** (board-oriented, có trace) | View A/C chưa bắt buộc |

**Không làm ở giữa kỳ:** đủ 4 scenario; experiment với participants; statistical analysis; ablation experiment; full baseline comparison (A vs B vs C hoàn chỉnh); ML; train/test.

## 9. Full-project scope vs Midterm scope

| Hạng mục | Midterm (MVP) | Cuối kỳ (full project) |
|---|---|---|
| Scenario | 1 (S03) | 4 (S01–S04) |
| Nguồn evidence thật | 1 (Nmap) | 4 (Nmap, Telnet/Wireshark, Windows Event Logs, Defender/EICAR) |
| Assets | 1–2 | Tất cả asset trong lab cần cho 4 scenario |
| Risk | 1 | Mỗi scenario ≥ 1 risk, có business impact, control, residual risk |
| KPI | 1–2 | KPI Dictionary đầy đủ, có ngưỡng appetite |
| Decision options | 2–3 cho 1 scenario | 2–3 cho mỗi scenario, có reference option để chấm Decision Quality |
| Traceability | 1 chuỗi | Mọi decision option đều truy được đến raw evidence |
| Dashboard | View B | A, B, C đầy đủ, dùng chung dữ liệu |
| Experiment | Không | Decision exercise với surrogate participants, có seed, có log |
| Phân tích | Không | Thống kê mô tả + kiểm định H1–H3 |
| Phase coverage | Routine | Routine, Under Attack, Recovery |

## 10. Data source đầu tiên

**Nguồn:** **Kali Linux → Nmap → Metasploitable 2**, qua mạng VMware **Host-only** (mạng riêng chỉ có các VM và máy host, không ra Internet).

**Cấu hình network chốt [DT149]:**

| VM | Card mạng | Ghi chú |
|---|---|---|
| **Kali Linux** | **Host-only** (bắt buộc) + **NAT** (được phép giữ) | Host-only là interface bắt buộc dùng cho LAB scanning. NAT chỉ để update/cài package, **không** dùng để quét. |
| **Metasploitable 2** | **CHỈ Host-only** | Không NAT. Không Bridged. |

**Mọi Nmap scan của DT149 chỉ được thực hiện từ Kali, qua interface/network Host-only, tới Metasploitable 2.**

| Mục | Chốt [DT149] |
|---|---|
| Ủy quyền (authorization) | Chỉ quét VM do nhóm tự dựng, tự sở hữu trong lab. Không quét bất kỳ IP nào ngoài dải Host-only. |
| Cách ly | Metasploitable 2 là máy **cố ý chứa lỗ hổng**; chỉ gắn Host-only, **không bao giờ** gắn card mạng NAT/Bridged cho nó. Kali được giữ NAT để update, nhưng lệnh quét phải đi qua interface Host-only. Kiểm tra cấu hình mạng VM trước khi quét. |
| Output | **Nmap XML** (để máy đọc/parse) và **Nmap TXT** (normal output, để người đọc và đính kèm báo cáo), từ **cùng một lần quét**. |
| Profile quét dự kiến | Quét TCP các port phổ biến + nhận diện dịch vụ/phiên bản (service/version detection), xuất đồng thời XML và TXT. Lệnh cụ thể và các tham số được ghi lại nguyên văn khi chạy thật ở bước thu thập. |
| Lưu trữ | File gốc lưu nguyên vẹn trong `data/raw/` (không sửa tay). Ghi vào `data/manifest/`: tên file, thời điểm quét, IP nguồn/đích, phiên bản Nmap, lệnh đã chạy, **SHA-256** của từng file. File đã xử lý đặt ở `data/processed/`. |
| Chính sách dữ liệu | **Chỉ dùng evidence thật.** Không tự tạo, không chỉnh sửa, không "điền cho đủ" kết quả Nmap. Nếu chưa có evidence, chỉ thiết kế schema/pipeline và đánh dấu **[CHỜ DATA]**. |

**Vì sao chọn nguồn này:** Nmap là công cụ chuẩn, output XML có cấu trúc cố định nên dễ parse; Metasploitable 2 là máy mục tiêu được thiết kế cho mục đích học tập, phổ biến trong môn học ATTT, nên kết quả quét có thể tái lập.

## 11. Midterm end-to-end pipeline

```
VMware LAB
→ Nmap XML/TXT
→ Python/Pandas
→ SQL Server
→ Risk/KPI mapping
→ Streamlit
→ Scenario
→ Decision Options
→ Evidence Traceability
```

| Bước | Làm gì (dễ hiểu) |
|---|---|
| 1. VMware LAB | Dựng "phòng thí nghiệm ảo" gồm Kali (Host-only + NAT để update) và Metasploitable 2 (chỉ Host-only); quét qua mạng Host-only. |
| 2. Nmap XML/TXT | Từ Kali, quét Metasploitable 2, lưu file kết quả gốc + ghi manifest/SHA-256. |
| 3. Python/Pandas | Đọc file XML, tách thành bảng gọn: host, port, protocol, state, service, version. Mỗi dòng "open" = 1 finding. |
| 4. SQL Server | Lưu evidence, finding, asset, risk, KPI, scenario, option và **bảng liên kết** giữa chúng. |
| 5. Risk/KPI mapping | Áp quy tắc đã định nghĩa trước: finding nào thuộc "high-risk service", tính KPI-1/KPI-2, so với appetite. |
| 6–9. Streamlit | Hiển thị KPI, trạng thái appetite, scenario S03, 2–3 decision options, và cho phép bấm truy vết từ option xuống raw evidence. |

**Vai trò từng công cụ (giải thích đơn giản):**

| Công cụ | Ví von | Vai trò trong DT149 |
|---|---|---|
| **VMware** | "Phòng thí nghiệm ảo" | Chạy nhiều máy ảo (Kali, Metasploitable 2) trên một máy thật, cách ly với mạng ngoài, để thực hành quét an toàn và hợp pháp. |
| **VS Code** | "Bàn làm việc" | Trình soạn thảo để viết code Python, truy vấn SQL, tài liệu Markdown; quản lý toàn bộ thư mục dự án. Không tự xử lý dữ liệu. |
| **Python/Pandas** | "Người phiên dịch / dọn dữ liệu" | Python đọc file Nmap; Pandas biến dữ liệu thành bảng giống Excel để lọc, làm sạch, chuẩn hóa trước khi đưa vào database. |
| **SQL Server** | "Kho lưu trữ có sổ sách" | Lưu dữ liệu thành các bảng có quan hệ với nhau. Chính các quan hệ (khóa liên kết) này tạo ra chuỗi Evidence Traceability. |
| **Streamlit** | "Màn hình trình chiếu cho board" | Thư viện Python để làm web dashboard nhanh: đọc dữ liệu từ SQL Server và hiển thị KPI, scenario, option, trace cho người ra quyết định. |

## 12. Điều kiện để bắt đầu implementation

**Được bắt đầu thu thập Nmap evidence khi:**

1. Lab VMware có Kali và Metasploitable 2 chạy được, đã kiểm tra cấu hình card mạng: **Kali có Host-only** (NAT được phép giữ để update), **Metasploitable 2 chỉ có Host-only** (không NAT, không Bridged).
2. Xác định được IP của Metasploitable 2 trong dải Host-only, và xác nhận đây là máy duy nhất (hoặc 1 trong 2 máy) được phép quét.
3. Đã chốt danh sách "high-risk services", approved service baseline và ngưỡng appetite (mục 8) **trước khi** quét, để không bị dữ liệu dẫn dắt.
4. Đã có quy ước lưu file trong `data/raw/` và mẫu ghi manifest + SHA-256.

**Được bắt đầu implement MVP (code) khi:**

1. Mục 1–11 của file này đã được chấp nhận (RQ, H, scope, data source không còn tranh luận).
2. Có ít nhất **một bộ Nmap XML + TXT thật** đã lưu và có manifest. Nếu chưa có, chỉ được làm phần schema/pipeline không phụ thuộc dữ liệu và đánh dấu **[CHỜ DATA]**; không dùng dữ liệu giả để trình bày như kết quả LAB.
3. Môi trường đã sẵn sàng: Python + Pandas, SQL Server truy cập được từ máy dev, Streamlit cài được (theo `requirements.txt` khi implement).
4. Định nghĩa đầy đủ của KPI-1, KPI-2 (công thức, đơn vị, ngưỡng) đã ghi vào KPI Dictionary ở bước implement đầu tiên.

---

## Checklist

- [x] RQ/Hypotheses locked
- [x] MVP scope locked
- [x] First data source locked
- [ ] Ready to collect Nmap evidence (chờ xác nhận lab Host-only và các điều kiện ở mục 12)
- [ ] Ready to implement MVP (chờ có Nmap evidence thật)
