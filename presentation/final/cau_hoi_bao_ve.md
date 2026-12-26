# DT149 – 12 câu hỏi bảo vệ và gợi ý trả lời

> Số liệu lấy từ `experiments/tech_eval/runs/20261215T060131Z/summary.json`, `experiments/tech_eval2/runs/20261215T080024Z/summary.json` và `data/manifest/data_quality.json`. Slide: `presentation/DT149_Final_Defense.pptx`.

**1. Đề tài có tái hiện được kết quả của bài báo không?**
Bài báo là khung lý thuyết, không có kết quả định lượng để tái hiện (replication sheet mục 16–17). DT149 tái hiện cấu trúc khung (S→I→A, 3 giai đoạn, 2 vai trò) và vận hành hóa 2/6 ô ở giai đoạn Routine. Em không tuyên bố vượt bài báo.

**2. Vì sao KPI-1 là 6 chứ không phải 3 như trong database?**
Policy 1.0 so khớp nguyên văn tên Nmap, nên exec/login/shell (512, 513, 514) không khớp rexec/rlogin/rsh trong danh mục. Policy 1.2 chuẩn hóa tên dịch vụ, ra 6. Danh mục và ngưỡng không đổi. DB thật vẫn lưu kết quả policy 1.0 (KPI-1 = 3) vì không được phép chạy `init`/`ingest`; demo dùng file XML.

**3. 1.2 có phải là cải tiến so với 1.0 không?**
Không thể nói vậy. 3 → 6 → 7 là do định nghĩa. Cả 3 policy cho cùng R-S03 = VƯỢT và cùng khuyến nghị O2. Đếm độc lập cũng dựa trên văn bản policy, nên nó chỉ kiểm tra code làm đúng policy, không kiểm tra policy đúng với thực tế.

**4. Vì sao không đưa bindshell 1524 vào nhóm rủi ro cao?**
Danh mục đã khóa trước khi quét; thêm sau khi thấy kết quả là thay đổi hậu nghiệm. Một bind shell đang mở là dấu hiệu bị cài backdoor, thuộc Under Attack hơn là Routine. Em giữ nó ở biến thể 1.3 để phân tích độ nhạy (KPI-1 = 7, khuyến nghị vẫn O2).

**5. Có rò rỉ dữ liệu (leakage) không, khi không có train/test?**
Không huấn luyện mô hình nên không có train/test. Rò rỉ có thể xảy ra giữa điều kiện dashboard: TH3c kiểm 7 điều kiện (A không hiện KPI/trạng thái/khuyến nghị, B không hiện khuyến nghị, số hiển thị bằng pipeline), đạt 5/5 run. Lần quét thử 23 port bị loại để không dùng nó đặt ngưỡng. Đáp án thực nghiệm khóa bằng hash.

**6. Thời gian 34 ms có phải là Decision Time không?**
Không. Đó là thời gian máy dựng Decision Brief (median 34,0 ms, min–max 28,8–74,3 ms, policy 1.2). Decision Time, KPI Comprehension, Traceability của người **chưa đo** vì chưa có người tham gia.

**7. 5 run cho kết quả giống hệt nhau thì có ý nghĩa gì? CI 95% nói lên điều gì?**
Pipeline tất định, nên 5 run giống nhau (1 digest mỗi policy) chứng minh không có trạng thái ẩn, cache hay phụ thuộc thứ tự giữa các tiến trình. Với n = 5, CI bootstrap gần bằng min–max nên ít thông tin; em báo cả hai. Thời gian của policy 1.0 có thể bị cache nguội làm chậm vì nó luôn chạy đầu.

**8. Làm sao biết con số trên dashboard tin được?**
Mỗi finding của KPI-1 được truy về đúng dòng `<port>` trong XML và SHA-256 của file được tính lại: 30/30 lượt khớp. Dashboard C hiện đủ 4/4 mắt xích (phương án → rủi ro → KPI → finding → file). 8 lỗi tiêm F1–F8 (sửa 1 byte, mất file, XML hỏng, policy sai, DB lệch policy, finding trùng, sửa cấu hình sau khi khóa, lệnh ghi) đều bị phát hiện. Vòng 2 sửa ngẫu nhiên 600 byte và cắt cụt file 300 lần: tất cả bị SHA-256 phát hiện. Có 8 lần file vẫn đọc được nhưng KPI đã đổi; nếu không kiểm tra SHA thì sẽ không ai biết.

**9. Dữ liệu chỉ có 1 máy, 24 port. Như vậy có đủ không?**
Không đủ để khái quát. Rubric ghi "No mandatory dataset" nên nhóm tự tạo dữ liệu trong LAB được phép. Đây là hạn chế lớn: 1 kịch bản, 1 máy, 2 lần quét cùng ngày. Để bớt phụ thuộc vào một file, vòng 2 kiểm tra thêm lần quét thử D2 (23 port, chưa dùng để đặt ngưỡng) và 300 scan tổng hợp mỗi run có đáp án viết tay. Kết quả khớp 2.700/2.700, kể cả trường hợp không có dịch vụ rủi ro (→ O1) mà LAB chưa có. Dữ liệu tổng hợp chỉ kiểm tra code đúng policy, không thay được dữ liệu thật. Bước tiếp là thu bằng chứng cho S01, S02, S04.

**10. DOI các tài liệu đã kiểm tra như thế nào?**
Mỗi DOI được tra trên Crossref API và kiểm tra `https://doi.org/<DOI>` chuyển hướng về trang nhà xuất bản (OUP, Elsevier, Academy of Management, NIST). Kết quả có ngày giờ trong `docs/final/doi_kiem_tra.csv`. Lưu ý: bài báo gốc ghi Thomas et al. (1993) là `10.5465/256522`; doi.org chuyển nó sang `10.2307/256522`, đó là DOI Crossref đang lưu, cả hai đều mở trang AOM. Không dùng preprint arXiv.

**11. Có finding nào thầy cô nên nghi ngờ không?**
Có. Port 513 "login" chỉ được Nmap đoán theo số port (method=table, độ tin cậy 3/10; file .gnmap ghi `login?`). Nếu bỏ finding này thì KPI-1 = 5, vẫn vượt ngưỡng 0 và khuyến nghị vẫn là O2. Dashboard đánh dấu finding có độ tin cậy thấp.

**12. Hệ thống có chạy được với mạng lớn không?**
Đo trên dữ liệu tổng hợp: 1.000 port mất 294–425 ms, 5.000 port mất 3,3–3,6 s. Thời gian tăng nhanh hơn tuyến tính, nên với mạng lớn cần tối ưu lại. Đây là thời gian máy, không phải thời gian ra quyết định của HĐQT.
