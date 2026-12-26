# DT149 – Bộ tài liệu tổ chức buổi thử nghiệm

> Dùng cho người điều phối. Cấu hình thực nghiệm **đã khóa** ngày 14/12/2026 (`experiments/answer_keys/S03.json`, digest đáp án bắt đầu `7a1b94d8`). Chưa có người tham gia, chưa có kết quả. Giao thức đầy đủ: [03_giao_thuc_thuc_nghiem.md](03_giao_thuc_thuc_nghiem.md).

## 1. Việc còn lại của bạn

1. Mời người tham gia (mẫu thư ở mục 3). Tối thiểu 3 người, khuyến nghị 9 (3 người cho mỗi mức A/B/C).
2. Chọn nguồn dữ liệu cho buổi thử (mục 2, bước 2).
3. Chạy buổi theo kịch bản ở mục 5, rồi chạy phân tích (mục 7).

## 2. Chuẩn bị máy (mỗi ngày thử nghiệm)

1. Mở PowerShell tại `D:\Projects\DT149`. Kiểm tra mã và cấu hình không đổi kể từ lúc khóa:
   ```powershell
   python -m pytest -q
   python -m src.manifest --check
   ```
2. Chạy app với **nguồn XML** (nguồn chính cho thực nghiệm cuối kỳ; DB thật không đồng bộ theo quyết định 15/12/2026 và vẫn lưu KPI-1 = 3 theo policy 1.0, nên app sẽ từ chối buổi chính thức nếu đọc SQL Server):
   ```powershell
   $env:DT149_DATA_SOURCE = "xml"; streamlit run src/experiment_app.py
   ```
3. Mở trình duyệt ở chế độ toàn màn hình, tắt thông báo, dùng cùng một máy cho mọi người tham gia.
4. Làm 1 buổi **pilot** (tick ô "Buổi thử") với chính bạn để kiểm tra; bản ghi pilot bị loại khỏi phân tích.

App tự kiểm tra trước mỗi buổi chính thức: đáp án đã khóa, dữ liệu, policy, file bằng chứng, `policy.json`, `protocol.json`, `scenarios.json` và `tasks/S03.json` phải giống lúc khóa. Nếu có thông báo đỏ, **không chạy buổi**; xem mục 8.

## 3. Thư mời (mẫu)

> Chào bạn,
>
> Mình đang thực hiện đồ án DT149 về cách trình bày thông tin an ninh mạng cho Hội đồng quản trị. Mình muốn mời bạn tham gia một bài tập khoảng 15 phút: bạn đóng vai thành viên HĐQT, xem một màn hình báo cáo và chọn một trong ba phương án, sau đó trả lời vài câu hỏi ngắn.
>
> Không cần kiến thức chuyên môn về an ninh mạng. Bài tập đánh giá màn hình báo cáo, không đánh giá bạn. Chỉ một mã ẩn danh (ví dụ P04) được lưu; không lưu họ tên hay email. Bạn có thể dừng bất cứ lúc nào.
>
> Thời gian: [ngày, giờ] · Địa điểm: [phòng / trực tiếp trên máy của mình]
>
> Cảm ơn bạn!

## 4. Phiếu thông tin và đồng ý (đọc hoặc đưa người tham gia đọc trước khi bắt đầu)

- **Mục đích:** so sánh ba cách trình bày báo cáo an ninh cho HĐQT.
- **Bạn sẽ làm:** đọc hướng dẫn, xem dashboard, chọn một phương án (tối đa 10 phút), trả lời 9 câu hỏi ngắn và chọn mức tự tin.
- **Dữ liệu được lưu:** mã người tham gia, phương án đã chọn, câu trả lời, thời gian, các trang đã xem. Không lưu họ tên, email, ảnh hay ghi âm.
- **Tình huống:** dựa trên môi trường lab (máy ảo Metasploitable 2), không phải hệ thống thật của tổ chức nào.
- **Tự nguyện:** bạn có thể dừng bất cứ lúc nào; bản ghi dang dở không được lưu. Nếu muốn rút dữ liệu sau buổi, báo mã của bạn để xóa.
- Người điều phối tick ô xác nhận đồng ý trong app **chỉ sau khi** người tham gia đồng ý bằng lời.

## 5. Kịch bản một buổi (người điều phối)

| Bước | Người điều phối | Ghi chú |
|---|---|---|
| 1 | Nhập mã theo thứ tự đến: P01, P02, … (không bỏ số, không dùng lại mã) | App gán mức A/B/C tự động theo seed 149 |
| 2 | Đọc lời giới thiệu ở mục 8 của giao thức, hỏi đồng ý, tick xác nhận | Pilot: tick ô "Buổi thử" |
| 3 | Bấm **Bắt đầu buổi**, quay màn hình về phía người tham gia | Không nói tên mức A/B/C |
| 4 | Người tham gia đọc hướng dẫn và tự bấm **Bắt đầu task** | Đồng hồ bắt đầu từ đây |
| 5 | Không gợi ý. Mọi câu hỏi về nội dung: "Bạn hãy dùng thông tin trên màn hình." | Câu hỏi về thao tác (cuộn, bấm) được trả lời |
| 6 | Người tham gia gửi quyết định, làm Phần 1 và Phần 2 | App lưu bản ghi khi xong |
| 7 | Ghi 1 dòng vào `experiments/forms/so_nguoi_dieu_phoi.csv` | Sự cố kỹ thuật ghi rõ; task gián đoạn được loại |

Phân nhóm tham khảo (do app tính, chỉ người điều phối xem; tái lập bằng lệnh ở mục 3 của giao thức):

| Mã | P01 | P02 | P03 | P04 | P05 | P06 | P07 | P08 | P09 | P10 | P11 | P12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Mức | B | A | C | A | B | C | A | C | B | C | A | B |

Sau mỗi 3 mã liên tiếp (P01–P03, P04–P06, …), mỗi mức có đúng 1 người. Vì vậy nên dừng ở bội số của 3.

## 6. Những điều không được làm

- Không sửa `config/`, `experiments/protocol.json`, `experiments/tasks/` hay mã nguồn giữa các buổi (app sẽ chặn buổi chính thức).
- Không xóa hoặc sửa tay `experiments/results/raw_results.jsonl`.
- Không nhập lại kết quả của người khác; không chạy lại task cho cùng mã (app chặn trùng).
- Không ghi họ tên vào repo; nếu cần bảng mã–người, giữ ngoài thư mục dự án.

## 7. Sau khi đủ người tham gia

```powershell
python -m src.experiment.analyze
```

Báo cáo được ghi vào `experiments/results/analysis/`. Đưa bảng mô tả và kết luận "được hỗ trợ (thăm dò)" / "không được hỗ trợ" vào mục 6 của [05_tong_ket_cuoi_ky.md](05_tong_ket_cuoi_ky.md), kèm số người mỗi mức và số bản ghi bị loại. Sau đó chạy `python -m src.manifest` để cập nhật manifest.

## 8. Khi app báo lỗi

| Thông báo | Nguyên nhân | Cách xử lý |
|---|---|---|
| SQL Server lệch với policy hiện hành | Quên đặt nguồn XML, app đang đọc DB thật (policy 1.0) | Tắt app, đặt `$env:DT149_DATA_SOURCE = "xml"`, chạy lại |
| … đã thay đổi sau khi khóa | Một file cấu hình bị sửa | Khôi phục file, hoặc khóa lại bằng `python -m src.experiment.lock --force` **trước** người tham gia đầu tiên và ghi lý do trong báo cáo |
| Chưa khóa đáp án | Thiếu `experiments/answer_keys/S03.json` | `$env:DT149_DATA_SOURCE="xml"; python -m src.experiment.lock` |
| Mã không hợp lệ / đã có bản ghi | Sai định dạng hoặc trùng | Dùng mã tiếp theo |
