# DT149 – Rà soát yếu tố quản trị của S03

> Ngày 18/12/2026. Chỉ đối chiếu những gì đã có trong `config/policy.json` và bài gốc. Không thêm tác động kinh doanh, không đổi ngưỡng.

## 1. Bảng rà soát

| Yếu tố (bài gốc tr. 4, Bảng 2 Routine) | DT149 đang có | Nguồn và thời điểm | Đánh giá |
|---|---|---|---|
| Bối cảnh tài sản: mức quan trọng | "Cao" | Giả định kịch bản, thêm ở policy 1.1 (10/11/2026), **sau** lần quét chính thức. Căn cứ là các dịch vụ CSDL và chia sẻ file có trong bằng chứng | Có, nhưng là giả định. Không ảnh hưởng quyết định vì luật khuyến nghị chỉ dùng KPI-1 |
| Mức nhạy cảm thông tin | "Chưa xác định từ evidence" | policy 1.1 | Thiếu thật. Nmap không cho biết dữ liệu bên trong; DT149 không kiểm tra CSDL |
| Quy trình kinh doanh phụ thuộc | "Không có quy trình thật (lab)" | policy 1.1 | Thiếu thật, đúng bản chất LAB |
| Tác động kinh doanh | Mô tả định tính: lộ thông tin đăng nhập, ảnh hưởng tính bí mật và toàn vẹn, có thể gián đoạn | `risk.business_impact`, policy 1.1 | Có, định tính, ghi rõ "không phải thiệt hại đã xảy ra, không có ước lượng tài chính" |
| Mức chấp nhận rủi ro (risk appetite) | KPI-1 = 0 | Khóa ở policy 1.0 **trước** lần quét chính thức (20/10/2026) | Đạt: chốt trước, không đổi |
| Ngưỡng KPI-2 | Chưa chốt (mục mở D2) | policy | Thiếu, có ghi rõ |
| Mức chịu đựng thời gian gián đoạn (4 giờ / 4 ngày, bài gốc tr. 4) | Chưa chốt (mục mở D3) | policy | Thiếu, có ghi rõ |
| Tài sản "có thể mất được" (Bảng 2, Interpretation) | Trong lab dựng lại được từ image; trong kịch bản chưa xác định | `asset_context.affordable_to_lose` | Một phần |
| Cơ sở chọn O1/O2/O3 | Luật cố định: VƯỢT → O2 (O3 tạm chấp nhận, O1 không khuyến nghị); TRONG NGƯỠNG → O1. Kèm tác động kỳ vọng và yêu cầu quét lại | `recommendation_rule`, policy 1.1 | Có, truy vết được. Chỉ là khuyến nghị, không tự thực thi |
| Cân bằng nguồn lực (Bảng 2, Action: nội bộ hay bảo hiểm, phát hiện hay chuẩn bị) | Không có chi phí hay nguồn lực cho từng phương án | — | Thiếu. Không tự đặt chi phí |

## 2. Nhận xét

1. Phần quyết định của S03 dựa hoàn toàn vào KPI-1 và ngưỡng đã khóa trước. Bối cảnh tài sản và tác động thêm sau lần quét, nhưng không thay đổi luật quyết định. Vì vậy chúng không làm lệch kết quả, nhưng cũng chưa được kiểm chứng.
2. Ba thông tin mà bài gốc coi là việc của HĐQT (mức nhạy cảm, mức chịu đựng, cân bằng nguồn lực) **chưa có**. Đây là phần HĐQT hoặc giảng viên đóng vai HĐQT cần chốt. DT149 không tự điền.
3. Bài học từ kiểm tra LAB ngày 18/12/2026 (`experiments/lab_verify/`): quét khi máy ảo vừa khởi động thấy 4 port mở và cho kết luận giả "TRONG NGƯỠNG → O1". Một kết luận O1 vì vậy cần thêm điều kiện quản trị: chỉ chấp nhận khi lần quét được xác nhận là hệ thống đã chạy ổn định (ví dụ, so với lần quét trước). Đây là đề xuất quy trình, chưa cài vào hệ thống.
