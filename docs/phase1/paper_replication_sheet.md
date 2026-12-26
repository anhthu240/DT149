# DT149 – Paper Replication Sheet (Phase 1 – Step 1)

> **Nguồn duy nhất được dùng:** `docs/paper/Harel_Carmeli_2025_Cybersecurity_Oversight_Framework.pdf.pdf` (11 trang, SHA-256 `80cdab23085f7dd23cdd7d755c1ee8c3a4d90383bc7de2bf2b3a43dacabce547`) và `docs/rubric/DT149.xlsx` (SHA-256 `ecd414cb4ff818f5559ba3187cbb0ada30e53f9a7f8016736c3491ff290a4fe2`).
> Số trang ghi dạng **(p. X)** theo số trang in trên bài báo.
> Mục nào paper không nêu rõ được ghi đúng câu: **Paper does not explicitly specify this.**
> Nội dung do DT149 tự suy luận/đề xuất (không phải lời paper) được đánh dấu **[DT149]**.

**Giải thích nhanh trước khi đọc:** Bài báo này *không* phải một thí nghiệm có số liệu. Đây là một **khung lý thuyết (conceptual/normative framework)**: tác giả đề xuất cách hội đồng quản trị (board) nên "nhìn – hiểu – hành động" với rủi ro an ninh mạng, rồi dùng các vụ tấn công có thật (lấy từ tin tức, hồ sơ công khai) để minh họa. Vì vậy "tái lập" ở DT149 nghĩa là **tái lập cấu trúc khung** và **biến nó thành thứ đo được**, chứ không phải chạy lại một con số trong paper.

---

## 1. Bibliographic information

| Trường | Giá trị |
|---|---|
| Tiêu đề | A strategic cybersecurity oversight framework: a board's imperative |
| Tác giả | Yaniv Harel (ICRC, Tel Aviv University); Abraham Carmeli (Coller School of Management, Tel Aviv University) – tác giả liên hệ |
| Tạp chí | Journal of Cybersecurity, 2025, tyaf021 (Oxford University Press); trang tải ghi Volume 11, Issue 1 |
| DOI | 10.1093/cybsec/tyaf021 |
| Loại bài | Research paper (p. 1) |
| Lịch sử | Received 10 Mar 2025; revised 7 Jul 2025; accepted 31 Jul 2025 (p. 1) |
| Giấy phép | Open Access, Creative Commons Attribution (CC BY 4.0) (p. 1) |
| Keywords | cybersecurity threat; organizational sensemaking; crisis preparedness; resilience (p. 1) |
| Xếp hạng Q1 | Paper does not explicitly specify this. (Rubric DT149 gọi đây là "bài báo Q1".) |

## 2. Research problem

- Board chịu áp lực ngày càng lớn (từ cơ quan quản lý như DHS, SEC) phải giám sát chiến lược an ninh mạng, nhưng **giám sát chiến lược hiệu quả vẫn là thách thức lớn** (p. 1).
- Câu hỏi trung tâm: board có thể thực hiện "nghĩa vụ mới" này như thế nào, tức là giám sát chiến lược các nỗ lực an ninh mạng và cải thiện quản trị doanh nghiệp (p. 2).
- Các nguyên nhân tác giả liệt kê (p. 2):
  1. Thiếu chuyên môn an ninh mạng trong board.
  2. Phụ thuộc quá mức vào đội kỹ thuật, tách an ninh mạng khỏi chiến lược.
  3. Cấu trúc quản trị phân mảnh.
  4. Board nhận thấy rủi ro nhưng cảm thấy chưa sẵn sàng.
  5. Bất cân xứng thông tin: báo cáo cho board **nhấn mạnh technical metrics hơn business impact** (tác giả dẫn lại Milica & Pearlson rằng 73% cập nhật an ninh mạng cho board ưu tiên chi tiết kỹ thuật).
  6. Giám sát mang tính hình thức (symbolic) thay vì thực chất.
- Ví dụ tác giả nêu: 30 phút xem kết quả phishing exercise thú vị nhưng không phải vấn đề quan trọng nhất ở cấp board (p. 2).

> **[DT149] Liên hệ:** Vấn đề số 5 là gốc trực tiếp của RQ1 (board dashboard vs technical dashboard).

## 3. Research objectives

- Thiết kế và đề xuất một khung mở rộng cách tiếp cận **strategic sensemaking** để board áp dụng nhằm cải thiện giám sát các mối đe dọa an ninh mạng (Abstract, p. 1).
- Giải thích quá trình scanning – interpretation – action diễn ra qua ba giai đoạn routine, under attack, recovery (p. 1).
- Dùng case study thực để minh họa và làm sâu sắc hiểu biết về quy trình board nên dùng (p. 1).
- Chuyển sự chú ý của board **từ "how" sang "what"** của quản trị rủi ro an ninh mạng (p. 2).

## 4. Assumptions

Paper does not explicitly specify this.

Paper không có mục "Assumptions". Các **tiền đề được nêu trong bài** (gần nhất với giả định) là:
- Board giữ *decision control* chiến lược, còn *decision management* vận hành giao cho ban điều hành (dựa trên Fama & Jensen) (p. 2).
- Trách nhiệm giám sát chiến lược phần lớn vẫn là của con người, vượt ra ngoài phạm vi riêng của CISO (p. 2).
- Board không trực tiếp thực thi hành động; board tạo nền tảng để chuyển chỉ đạo chiến lược thành phản ứng vận hành (p. 8).
- Trong lúc bị tấn công, board không cần ra quyết định liên tục mà nhận cập nhật định kỳ (p. 8).
- Khung cần điều chỉnh theo bối cảnh thể chế/văn hóa khi áp dụng xuyên quốc gia (p. 3).

## 5. Theoretical foundation

| Lý thuyết / nguồn được paper dùng | Vai trò trong paper | Trang |
|---|---|---|
| Strategic sensemaking (Weick; Gioia & Chittipeddi; Thomas, Clark & Gioia 1993) | Nền chính: scanning → interpretation → action | p. 2, 9 |
| Dynamic capability (Teece) | Định nghĩa "strategic cybersecurity oversight" là năng lực động của board: sensing, seizing, transforming | p. 1 |
| Decision control framework (Fama & Jensen) | Phân biệt board kiểm soát quyết định vs ban điều hành quản lý quyết định | p. 2 |
| Resource dependence theory (Pfeffer & Salancik) | Giải thích việc board khó tiếp cận thông tin chiến lược | p. 2 |
| Institutional isomorphism (DiMaggio & Powell) | Giải thích giám sát hình thức | p. 2 |
| Agency theory / economists | Vai trò monitor của board | p. 2 |
| Behavioral corporate governance (Westphal & Zajac) | Vai trò advise/support của board | p. 3 |
| Institutional pillars (Scott); Hofstede | Điều chỉnh xuyên văn hóa | p. 3 |
| Crisis preparedness (Carmeli & Schaubroeck) | Khuyến nghị ưu tiên chuẩn bị khủng hoảng | p. 9 |
| Board effectiveness (Forbes & Milliken) | Cơ sở cho khuyến nghị triển khai | p. 10 |
| Định nghĩa cyber risk (Strupczewski, trích qua [1], p. 6) | "operational vulnerabilities with potential to damage an organization's tangible and intangible assets" | p. 1 |

## 6. Strategic sensemaking

- **Giải thích đơn giản:** "sensemaking" là cách một tổ chức *tìm thông tin → hiểu ý nghĩa của nó → hành động*, và hành động đó làm thay đổi hành vi (p. 2).
- Paper nói rằng quá trình này **vượt ra ngoài các cybersecurity framework**, vốn thường tập trung vào vận hành và khía cạnh kỹ thuật của tấn công (p. 2).
- Ba quá trình con: scanning, interpretation, action, áp dụng qua routine, under attack, recovery (p. 2). Kết quả là ma trận 3 × 3 ở Table 2 (p. 5–7).
- Ví dụ trong phần giới thiệu khung (p. 2): scanning = thu thập dữ liệu về mối đe dọa tác động cao (Kenvue đánh giá nhà cung cấp bên thứ ba năm 2022); interpretation = ưu tiên rủi ro theo mục tiêu tổ chức, quyết định tài sản nào là mission-critical; action = phân bổ nguồn lực và truyền thông với stakeholder (Bank of America đầu tư 1 tỷ USD).

## 7. Scanning

- **Định nghĩa (p. 2):** quá trình board thu thập thông tin về các vấn đề an ninh mạng có thể ảnh hưởng đến hoạt động và sự tồn tại của tổ chức.
- Paper nhấn mạnh thông tin cần cho phân tích chiến lược an ninh mạng thường **không có sẵn** trong các báo cáo kinh doanh, nên tổ chức có thể không biết mình bị xâm nhập trong thời gian dài (p. 4).
- Nội dung theo từng phase xem mục 10–12.

## 8. Interpretation

- **Định nghĩa (p. 2):** quá trình board tạo ý nghĩa từ thông tin, hiểu toàn diện hàm ý chiến lược của vấn đề an ninh mạng và đưa ra quyết định phù hợp.
- Ở recovery, paper mô tả interpretation là biến dữ liệu thô thành insight có thể hành động, cần tập trung và ưu tiên thay vì danh sách việc dài (p. 8–9).

## 9. Action

- **Định nghĩa (p. 2):** quá trình board triển khai các quyết định, thường kéo theo thay đổi hành vi hoặc thực hành tổ chức.
- Board không trực tiếp thực hiện hành động; board định hướng/phê duyệt (p. 8).

## 10. Routine (Pre-incident)

Kiểu engagement: **Proactive Governance** (preparedness, foresight) (p. 3).

| | Scanning | Interpretation | Action |
|---|---|---|---|
| Key practice (Table 2, p. 5) | Xác định tài sản và quy trình kinh doanh quan trọng cùng các mối đe dọa và kịch bản tấn công tương ứng | Xác định cách tiếp cận chiến lược với mối đe dọa và tác động lên mục tiêu, tài sản chủ chốt | Đưa ra chỉ đạo chiến lược và ưu tiên cho cách tiếp cận phòng thủ |
| Key inquiry (p. 5) | Tài sản/quy trình nào quan trọng nhất (vd. dữ liệu khách hàng, IP)? | Yếu tố nào làm suy giảm tài sản then chốt? Tài sản nào có thể chấp nhận mất, tài sản nào không thể thay thế? | Cân bằng giữa nỗ lực phát hiện và chuẩn bị kế hoạch hành động? Dựa vào nội lực (phòng ngừa), nguồn ngoài (bảo hiểm) hay cả hai? |
| Ví dụ (p. 5) | Kenvue 2022; SingHealth 2018 | Synnovis 2024; NTT 2020 | Bank of America 2021 |

Chi tiết trong văn bản (p. 4):
- Tổ chức nên xác định mức quan trọng của tài sản, mức nhạy cảm thông tin, quy trình và **mức chịu đựng (tolerance)** khi một chức năng bị gián đoạn. Ví dụ: một công ty năng lượng đặt tolerance **4 giờ**, một công ty holding cùng khu vực đặt **4 ngày**.
- Một công ty có thể ở trạng thái Routine 5 năm trước khi bị tấn công; interpretation phải được duy trì liên tục.
- Action: board ưu tiên phân bổ nguồn lực cho mối đe dọa tác động cao, định hướng tolerance với các kịch bản như suy giảm chức năng và rò rỉ thông tin, ưu tiên đầu tư, cân nhắc bảo hiểm, cân bằng nguồn lực phòng ngừa với xác suất xảy ra.

## 11. Under Attack (During incident)

Kiểu engagement: **Crisis Leadership** (can thiệp quyết đoán, truyền thông chiến lược) (p. 3).

| | Scanning | Interpretation | Action |
|---|---|---|---|
| Key practice (p. 5) | Lấy thông tin quan trọng cập nhật nhất; kiểm soát thiệt hại ban đầu | Hiểu hàm ý chiến lược của cuộc tấn công; phân tích tác động của các quyết định | Thực thi kế hoạch hành động để ngăn chặn tấn công, hiểu động cơ kẻ tấn công, giảm thiệt hại và khôi phục dịch vụ |
| Key inquiry (p. 6) | Có real-time visibility vào mạng và hạ tầng không? Kẻ tấn công là ai, động cơ, yêu cầu, mức độ lộ lọt, thiệt hại tức thời? Phản ứng của stakeholder? | Tấn công ảnh hưởng uy tín thế nào? Có nên chủ động công bố và với tốc độ nào? Quy trình sống còn bị ảnh hưởng ra sao? Ảnh hưởng tới M&A, ra mắt sản phẩm? | Chia sẻ thông tin gì với khách hàng, nhà đầu tư, cơ quan quản lý? Có chấp nhận yêu cầu (vd. ransom)? Có tắt một số dịch vụ không? |
| Ví dụ (p. 6) | Dyn 2016 | SolarWinds 2020; Bangladesh Bank 2016 | Marriott 2018 |

Chi tiết trong văn bản (p. 4, 8): thông tin thay đổi theo giờ; board nhận cập nhật định kỳ; thứ tự hành động rất quan trọng; phải ưu tiên khôi phục quy trình nào trước; ví dụ Colonial Pipeline 2021 (VPN password không có MFA, công ty chủ động dừng toàn bộ đường ống).

## 12. Recovery (Post-incident)

Kiểu engagement: **Resilience and Adaptation** (học sau sự cố, củng cố dài hạn, vận động chính sách) (p. 3).

| | Scanning | Interpretation | Action |
|---|---|---|---|
| Key practice (p. 6) | Rà soát tài sản (hạ tầng, sự gắn kết nhân viên, uy tín) và quy trình; bài học từ điều tra | Đánh giá hệ quả chiến lược dài hạn; phân tích roadmap kết hợp phục hồi với thích nghi và tăng trưởng | Xác định thay đổi chiến lược để tăng crisis preparedness; phục hồi toàn diện; xây roadmap thích nghi và tăng trưởng |
| Key inquiry (p. 7) | Sự cố ảnh hưởng tài sản, quy trình thế nào? Tổn thất ngắn hạn? Bài học từ điều tra? Cần làm khác điều gì? | Hệ quả tài chính, pháp lý trung và dài hạn? Có cần thay đổi cách tiếp cận với các sự cố tương tự? | Thay đổi chiến lược nào (vd. sửa ưu tiên)? Khôi phục niềm tin stakeholder thế nào? Đưa kế hoạch ứng phó vào kế hoạch năm? Chỉ đạo gì cho nhu cầu nguồn lực mới? |
| Ví dụ (p. 7) | Log4j 2021 | Anthem 2015 | JPMorgan Chase 2014; Hoya & Olympus 2021–2023 |

Chi tiết trong văn bản (p. 8–9): đánh giá workaround tạm thời, backlog dự án công nghệ, uy tín; bài học ở ba mặt công nghệ, tổ chức, vận hành; ví dụ RSA 2011 và một công ty bảo hiểm cân nhắc bán mình cho đơn vị lớn hơn.

## 13. Board roles

Table 1 (p. 3) là ma trận **2 vai trò × 3 phase**:

| Vai trò | Routine | Under Attack | Recovery |
|---|---|---|---|
| **Controlling & Monitoring** (review hiệu quả, tuân thủ, kiểm soát) | Rà soát security posture, compliance, controls; đánh giá phân bổ nguồn lực | Giám sát phản ứng khủng hoảng; đánh giá rủi ro pháp lý, uy tín; đảm bảo tuân thủ quy trình, quy định | Đánh giá post-incident review; giám sát việc thực hiện bài học; đảm bảo trách nhiệm giải trình dài hạn |
| **Advising & Guidance** (tư vấn chiến lược, hỗ trợ ban điều hành) | Định hướng chiến lược an ninh mạng và **risk appetite**; hỗ trợ governance frameworks | Tư vấn quyết định quan trọng (tắt hệ thống, ransom); định hướng truyền thông stakeholder | Định hình chiến lược resilience và đầu tư; hỗ trợ ảnh hưởng chính sách, hợp tác ngành |

> Đây là chỗ duy nhất paper dùng đúng cụm "risk appetite" (Table 1, p. 3). Khái niệm gần đó là "tolerance levels" (p. 4, 9).

## 14. Methodology

- **Loại nghiên cứu:** xây dựng lý thuyết / mô hình chuẩn tắc (normative model) từ tích hợp lý thuyết và case study (p. 9).
- **Thiết kế:** multiple case study theo Eisenhardt (1989) và Eisenhardt & Graebner (2007) (p. 3). (Bản in ghi nhầm "case study mythology" ở p. 3.)
- **Chọn case:** theoretical sampling theo 3 tiêu chí (p. 3): (1) strategic materiality, tức sự cố cần board can thiệp theo yêu cầu công bố an ninh mạng của SEC; (2) đa dạng ngành (hạ tầng trọng yếu, công nghệ, khách sạn, y tế); (3) khả năng tiếp cận dữ liệu đa nguồn.
- **Phân tích:** qualitative narrative analysis trên dữ liệu công khai, suy diễn quy nạp các pattern, chiến lược và cơ chế giám sát (p. 3).
- **Độ tin cậy:** triangulation nguồn sơ cấp và thứ cấp để tăng construct validity (p. 3).
- Số lượng case chính thức, giai đoạn thu thập, quy trình mã hóa (coding) và kiểm tra liên người mã hóa: Paper does not explicitly specify this.

## 15. Data sources

- Nguồn sơ cấp: SEC 8-K filings, annual reports (p. 3).
- Nguồn thứ cấp: tin tức đã kiểm chứng từ các ấn phẩm uy tín (p. 3).
- Trong tiêu chí chọn case, paper còn nhắc congressional testimony và verified incident reports như ví dụ về tài liệu đa nguồn (p. 3).
- Các case được nhắc tên trong bài: MGM Resorts, Synnovis, Kenvue, Bank of America, SingHealth, NTT Communications, Dyn, SolarWinds, Bangladesh Bank, Marriott, Colonial Pipeline, Log4j, Anthem, JPMorgan Chase, Hoya, Olympus, RSA; cùng một số tổ chức ẩn danh (công ty bảo hiểm, năng lượng, holding, bán lẻ, logistics) (p. 1–9).
- Danh sách dataset chính thức, số bản ghi, ngày truy cập: Paper does not explicitly specify this.
- Paper **không dùng** dữ liệu kỹ thuật (log, network traffic, scan).

## 16. Metrics / evaluation used by paper

Paper does not explicitly specify this.

Paper không đo và không đánh giá khung bằng metric nào. Paper chỉ **đề xuất cho tương lai**:
- Kiểm định thực nghiệm bằng nghiên cứu dọc (longitudinal), quan sát, khảo sát có độ trễ thời gian, và **mô phỏng kịch bản xâm nhập (simulations of breach scenarios)** để đánh giá hiệu quả khung (p. 9).
- Trong phần triển khai: CISO báo cáo hàng quý với **standardized metrics across three phases**, và các **board cybersecurity oversight effectiveness measures**, gồm **response time metrics during simulated breaches** và tài liệu học hỏi sau sự cố (p. 10).
- Các con số 67%, 19%, 65%/600, 73% trong bài là số liệu **trích dẫn từ nguồn khác** (Deloitte, NACD, Milica & Pearlson), không phải kết quả của paper (p. 2).

## 17. Main findings / results

Paper không có kết quả định lượng. Đầu ra chính là:
1. **Table 1:** ma trận 2 × 3 vai trò board qua vòng đời mối đe dọa (p. 3).
2. **Table 2:** khung 3 × 3 (phase × scanning/interpretation/action), mỗi ô có key practice, key inquiry, ví dụ case (p. 5–7).
3. **Lập luận:** thành công hay thất bại trong giám sát của board phụ thuộc vào việc thực hiện đủ ba bước sensemaking trước, trong và sau sự cố (p. 3).
4. **Năm takeaway cho board** (p. 9): (a) chuyển từ "how" sang "what"; (b) áp dụng cách tiếp cận theo vòng đời; (c) ưu tiên crisis preparedness, xác định tài sản trọng yếu, **thiết lập tolerance levels** và phân bổ nguồn lực ở routine; (d) phát triển năng lực ra quyết định nhanh khi bị tấn công; (e) học hỏi và linh hoạt sau sự cố.
5. **Điều chỉnh xuyên văn hóa** (regulative, normative, cultural-cognitive), đặc biệt cho bối cảnh châu Á (p. 3).
6. **Khuyến nghị triển khai** (p. 10): ủy ban hoặc agenda an ninh mạng thường trực; ít nhất một thành viên có chuyên môn; báo cáo quý chuẩn hóa; onboarding trong 90 ngày; tabletop exercise hàng năm; metric hiệu quả giám sát.

## 18. Limitations (ít nhất 5)

**Do chính paper nêu (p. 9):**
1. **L1 – Không có kiểm định thực nghiệm:** khung là mô hình chuẩn tắc, chưa được validate.
2. **L2 – Dữ liệu thứ cấp:** case lấy từ nguồn công khai thứ cấp nên hạn chế kiểm định.
3. **L3 – Board deliberation bảo mật:** rất khó quan sát quyết định thực của board để kiểm chứng.

**[DT149] Nhận diện thêm khi đọc paper (không phải lời tác giả):**
4. **L4 – Không có metric vận hành hóa:** không có KPI, công thức, ngưỡng hay thang đo cho scanning, interpretation, action hoặc risk appetite (xem mục 16).
5. **L5 – Thủ tục phân tích không đủ để tái lập:** không nêu số case chính thức, giai đoạn, quy trình coding, độ tin cậy giữa người mã hóa (xem mục 14).
6. **L6 – Thiên lệch chọn mẫu:** tiêu chí "strategic materiality" và "data accessibility" dẫn tới case lớn, nổi tiếng, được báo chí đưa tin; tổ chức nhỏ hoặc sự cố không công bố ít được đại diện.
7. **L7 – Khoảng trống giữa technical evidence và board:** paper nói báo cáo hay nặng technical metrics (p. 2) nhưng không chỉ ra cách chuyển technical evidence thành thông tin cấp board.
8. **L8 – Điều chỉnh xuyên văn hóa chỉ ở mức đề xuất**, chưa được kiểm chứng (p. 3).

## 19. Pipeline / framework

```
                 ┌──────────────── Strategic Sensemaking ────────────────┐
                 │   SCANNING  ───────►  INTERPRETATION  ───────►  ACTION  │
                 └────────────────────────────────────────────────────────┘
 áp dụng cho từng phase:
   Routine (Pre-incident)      → Proactive Governance
   Under Attack (During)       → Crisis Leadership
   Recovery (Post-incident)    → Resilience & Adaptation
 xếp chồng với 2 vai trò board (Table 1):
   Controlling & Monitoring  |  Advising & Guidance
 mỗi ô (phase × bước) gồm: Key practice → Key inquiry → Example (Table 2)
```

Paper không mô tả vòng phản hồi (feedback loop) dạng sơ đồ; chỉ nói recovery dẫn tới thay đổi chiến lược và đưa kế hoạch vào kế hoạch năm (p. 7, 9).

## 20. What DT149 replicates

DT149 thực hiện **selective, conceptual replication**, tức tái lập cấu trúc khung, không tái lập case study:
- **R1** – Giữ nguyên chuỗi Scanning → Interpretation → Action làm khung tổ chức thông tin của toàn dashboard.
- **R2** – Giữ nguyên 3 phase Routine / Under Attack / Recovery; mỗi board scenario phải được gán phase.
- **R3** – Giữ nguyên 2 board roles (Controlling & Monitoring, Advising & Guidance) theo Table 1; mỗi scenario và decision option được gán vai trò.
- **R4** – Dùng các **key inquiry** của Table 2 làm câu hỏi định hướng cho board scenario.
- **R5** – Giữ nguyên nguyên tắc "what, not how": board view trình bày tác động kinh doanh, risk appetite và lựa chọn quyết định, không trình bày chi tiết kỹ thuật làm trọng tâm (p. 2, 9).

## 21. What DT149 does not replicate

- **N1** – Multiple case study, theoretical sampling và narrative analysis trên SEC filings/tin tức.
- **N2** – Các case thật (SolarWinds, Colonial Pipeline, …); DT149 không tái dựng hay mô phỏng các sự cố này.
- **N3** – Điều chỉnh xuyên văn hóa (regulative/normative/cultural-cognitive).
- **N4** – Khuyến nghị cơ cấu quản trị (ủy ban, tuyển thành viên có chuyên môn, onboarding 90 ngày).
- **N5** – Nghiên cứu dọc, khảo sát hoặc quan sát board thật.
- **N6** – Các con số trích dẫn (67%, 19%, 73%, …); DT149 không kiểm chứng lại.
- **N7** – Quyết định thật như trả ransom, công bố với SEC; chỉ xuất hiện dưới dạng decision option giả lập nếu phù hợp.

> **[DT149] Lưu ý trung thực:** vì paper không có kết quả số, DT149 **không thể** tuyên bố "tái lập được kết quả của paper". Kết quả của DT149 chỉ có thể nói là *phù hợp hoặc không phù hợp* với lập luận của paper trong điều kiện lab.

## 22. How DT149 operationalizes the framework

**Giải thích đơn giản:** "operationalize" nghĩa là biến một ý tưởng trừu tượng thành thứ cụ thể có thể lưu, tính và đo. Bảng dưới cho thấy mỗi bước của paper được biến thành phần nào trong chuỗi dữ liệu của DT149.

| Khái niệm paper | Vận hành hóa trong DT149 [DT149] | Căn cứ paper |
|---|---|---|
| Scanning | Technical Evidence → Technical Finding → Asset / Threat / Vulnerability | Xác định tài sản, mối đe dọa, kịch bản (p. 5) |
| Interpretation | Risk → Business Impact → Security Control → Residual Risk → so với Risk Appetite → Board KPI | Ưu tiên rủi ro theo mục tiêu tổ chức; tác động lên tài sản (p. 2, 5) |
| Action | Board Scenario → Decision Options → Recommended Option → Expected KPI/Risk Change | Phân bổ nguồn lực, ưu tiên đầu tư, chỉ đạo (p. 4, 5) |
| Tolerance / risk appetite | Ngưỡng appetite cho từng risk/KPI (trong / vượt appetite) | Table 1 (p. 3); tolerance 4 giờ / 4 ngày (p. 4); takeaway (c) (p. 9) |
| Standardized metrics across phases | KPI Dictionary có công thức, đơn vị, ngưỡng, liên kết risk | p. 10 |
| Response time in simulated breaches | Metric **Decision Time** trong decision exercise | p. 10 |
| Simulations of breach scenarios | 4 board scenario giả lập dựa trên lab evidence | p. 9 |
| Board roles | Mỗi scenario/decision option gắn Controlling & Monitoring hoặc Advising & Guidance | Table 1 (p. 3) |
| (Không có trong paper) | **Evidence Traceability**: Decision → Risk → KPI → Finding → Raw Evidence | Đóng góp riêng của DT149, xuất phát từ L7 |

Gán phase **tạm thời** cho 4 scenario đã chốt (sẽ xác nhận ở Phase 5/7):

| Scenario | Phase dự kiến | Vai trò board dự kiến |
|---|---|---|
| S01 Credential Exposure (Telnet + Wireshark) | Routine | Controlling & Monitoring |
| S02 Authentication Risk (Event 4624/4625/4648) | Routine → Under Attack (nếu có chuỗi đăng nhập thất bại) | Controlling & Monitoring |
| S03 Network Exposure (Nmap) | Routine | Advising & Guidance (ưu tiên đầu tư) |
| S04 Malware Detection & Response (Defender + EICAR) | Under Attack → Recovery | Cả hai |

> **[DT149] Hạn chế cần ghi sớm:** phase **Recovery** được lab evidence hỗ trợ yếu nhất (chỉ có quarantine/post-detection review ở S04). Cần nêu rõ điều này, không phóng đại độ bao phủ.

## 23. Proposed empirical extension

- **Paper thiếu gì:** không có kiểm định thực nghiệm (L1) và không có metric (L4). Chính paper đề xuất mô phỏng kịch bản và đo response time (p. 9–10).
- **DT149 bổ sung [DT149]:**
  1. **Controlled decision exercise** với người tham gia đóng vai *surrogate board decision maker*.
  2. So sánh **Condition A – Technical Dashboard (Baseline)** với **Condition B – Board-oriented Risk & Decision Dashboard (Proposed)**, cùng evidence và cùng scenario.
  3. **Ablation C – Proposed-NoTrace** để đo đóng góp riêng của Evidence Traceability.
  4. Ba metric chính: **Decision Time**, **KPI/Risk Comprehension**, **Traceability** (đúng ba metric rubric yêu cầu).
- **Giới hạn tuyên bố:** người tham gia không phải board thật, mẫu nhỏ, evidence từ lab. Kết quả là **exploratory**, chỉ hỗ trợ hoặc không hỗ trợ RQ1–RQ3 trong điều kiện này; **không** được coi là kiểm định khung của paper cho board thực tế.

## 24. Paper ↔ DT149 requirements mapping

| Requirement DT149 (rubric) | Căn cứ trong paper | DT149 xử lý | Ghi chú |
|---|---|---|---|
| Phiếu tái lập: bài toán, giả định, pipeline, dữ liệu, metric, kết quả mục tiêu | Toàn bài | File này (mục 1–19) | Giả định và metric: paper không nêu rõ |
| Trích phương pháp, dữ liệu, metric, ≥ 5 hạn chế | p. 3, 9 | Mục 14, 15, 16, 18 | 3 hạn chế từ paper + 5 do DT149 nhận diện |
| Chuyển technical risks thành KPI, scenarios, decision options | Gián tiếp: "what not how" (p. 2), standardized metrics (p. 10) | Chuỗi Evidence → … → Decision Options (mục 22) | Paper không chỉ cách chuyển đổi; đây là phần operationalize |
| Define risk appetite | Table 1 (p. 3); tolerance (p. 4, 9) | Ngưỡng appetite trong risk model (Phase 5) | Paper không cho thang đo |
| Board scenarios | Table 2 key inquiries; simulations (p. 9) | S01–S04 gắn phase và role | |
| Dashboard | Paper does not explicitly specify this. | Condition A/B/C | Dashboard là đóng góp của DT149 |
| Decision exercise | Tabletop exercise, simulation (p. 9, 10) | Decision exercise (Phase 7) | |
| Baseline + ít nhất một biến thể | Báo cáo nặng technical metrics (p. 2) | A = Technical (baseline), C = NoTrace | Baseline phản ánh đúng vấn đề paper nêu |
| Decision time | Response time metrics (p. 10) | Metric chính, RQ2/H2 | |
| KPI comprehension | Vấn đề bất cân xứng thông tin (p. 2) | Metric chính, RQ1/H1 | Paper không đo |
| Traceability | Paper does not explicitly specify this. | Metric chính, RQ3/H3 | Đóng góp riêng |
| ≥ 3 runs, seed | Paper does not explicitly specify this. | Định nghĩa run ở Phase 2 | Không có ML |
| Bảng ánh xạ kết quả với paper | p. 3, 5–7, 9 | Bảng cuối (Chapter 6), xây từ mục 20–23 | |
| Không tuyên bố vượt paper | L1–L3 (p. 9) | Mục 21–23 ghi rõ giới hạn | |
| Ràng buộc an toàn/đạo đức | Paper does not explicitly specify this. | Chỉ lab VMware được phép | Paper không có dữ liệu kỹ thuật |

---

## Đưa vào Chapter 2 – Background & Related Work

| Section Chapter 2 (đề xuất) | Lấy từ mục |
|---|---|
| 2.1 Cybersecurity risk | Mục 5 (định nghĩa cyber risk theo Strupczewski, trích qua paper) |
| 2.2 Board oversight of cybersecurity | Mục 2, 13 (Table 1, hai vai trò), một phần mục 4 (decision control vs decision management) |
| 2.3 Strategic sensemaking | Mục 5, 6, 7, 8, 9, 19 |
| 2.4 Sensemaking qua vòng đời sự cố | Mục 10, 11, 12 (tóm tắt Table 2) |
| 2.5 Paper Replication Sheet | Mục 1, 3, 14, 15, 16, 17, 18 (dạng bảng rút gọn) |
| 2.6 Research gap | Mục 18 (L1, L4, L7) + mục 23 → dẫn sang RQ ở Chapter 1 |
| 2.7 Related guidance (NIST CSF 2.0, NIST IR 8286) | Không lấy từ paper; bổ sung ở Phase 5 |

Các mục **không** đưa vào Chapter 2: mục 20–22 đưa vào **Chapter 3** (system design / operationalization); mục 23 đưa vào **Chapter 1** (contribution) và **Chapter 5**; mục 24 là bản nháp của bảng Paper ↔ Project ở **Chapter 6**.
