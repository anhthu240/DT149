# DT149 – Đánh giá mở rộng kịch bản S01, S02, S04

> Kết luận: **chưa triển khai ingest cho S01/S02/S04** vì chưa có bằng chứng lab thật. Không tạo dữ liệu giả.
> Đã làm: danh mục kịch bản có ánh xạ phase/vai trò (`config/scenarios.json`, hiện ở trang "Danh mục kịch bản & bài báo"), và giao thức thu bằng chứng dưới đây.

## 1. Môi trường hiện có (kiểm tra 2026-12-14, chỉ liệt kê, không khởi động VM)

VMware Workstation có các VM: Kali Linux, Metasploitable 2 (2 bản), Windows 11 x64, Windows 11-Attacker, Windows Server 2022, Debian 12, Ubuntu, FreeBSD. Lúc kiểm tra không VM nào đang chạy. Như vậy môi trường **đủ** cho cả 3 kịch bản; thứ còn thiếu là bằng chứng.

## 2. Đánh giá từng kịch bản

| | S01 Telnet/Wireshark | S02 Windows Authentication | S04 Defender/EICAR |
|---|---|---|---|
| Phase | Routine | Routine; Under Attack chỉ khi có chuỗi 4625 | Under Attack → Recovery |
| Vai trò HĐQT | Controlling & Monitoring | Controlling & Monitoring | Advising (Under Attack) + Controlling (Recovery) |
| Căn cứ gán | Table 1: rà soát posture/controls trước sự cố | Table 1: Routine rà soát controls; Under Attack giám sát phản ứng | Table 1: Under Attack tư vấn cô lập/truyền thông; Recovery post-incident review |
| Bằng chứng cần | .pcap phiên Telnet giữa 2 VM | .evtx Security log (4624/4625/4648) | Defender Operational log (1116/1117) + lịch sử quarantine |
| Rủi ro dữ liệu cá nhân | Thấp nếu dùng tài khoản thử | Log chứa tên máy/tài khoản lab | Thấp |
| Độ khó | Thấp | Trung bình (phải chốt ngưỡng "lặp lại" trước) | Trung bình |
| Ưu tiên | **1** | 2 | 3 |

Lưu ý: S01 và S03 dùng cùng tài sản Metasploitable 2. Telnet 23 đã là finding của S03 (KPI-1). S01 bổ sung bằng chứng *thông tin đăng nhập thực sự đi dạng rõ*, nên phải trình bày là bằng chứng độc lập cho một rủi ro khác (R-S01), không đếm lại vào KPI của S03.

## 3. Giao thức thu bằng chứng (để người làm đề tài thực hiện)

Quy tắc chung: chỉ trong mạng Host-only; tài khoản thử nghiệm của lab; lưu file gốc vào `data/raw/<nguồn>/` với tiền tố `dt149_sXX_official_`, kèm `official_sha256.txt`, ghi lại lệnh và thời điểm; **chốt KPI, ngưỡng và quy tắc khuyến nghị trong policy trước khi thu.**

**S01:** (1) Trên Kali: `tcpdump -i <iface host-only> -w dt149_s01_official_<ngày>.pcap host <IP meta2> and port 23`. (2) Từ Kali `telnet <IP meta2>`, đăng nhập bằng tài khoản mặc định của lab. (3) Dừng capture, tính SHA-256. KPI đề xuất (chốt trước): số phiên Telnet có thông tin đăng nhập ở dạng rõ, ngưỡng = 0.

**S02:** (1) Chốt trước ngưỡng "lặp lại", ví dụ ≥ N lần 4625 trong T phút cùng tài khoản. (2) Trên VM Windows Server 2022: bật audit logon, thực hiện đăng nhập sai/đúng theo kịch bản. (3) `wevtutil epl Security dt149_s02_official_<ngày>.evtx`. (4) Tính SHA-256.

**S04:** (1) Trên VM Windows 11 x64 (không phải máy thật), Defender bật. (2) Tạo file kiểm thử EICAR (chuỗi chuẩn, vô hại) để Defender phát hiện. (3) `wevtutil epl "Microsoft-Windows-Windows Defender/Operational" dt149_s04_official_<ngày>.evtx`. (4) Ghi thời điểm phát hiện, quarantine, review. EICAR không phải malware thật; S04 chỉ mô phỏng quy trình.

## 4. Việc lập trình khi đã có bằng chứng

1. Parser mới trong `src/parsers/` (pcap: dùng tshark/pyshark; evtx: python-evtx), trả về finding có `evidence_id`.
2. Policy theo kịch bản (tách `policy.json` thành nhiều kịch bản, hoặc thêm `policy_sXX.json`) với KPI, ngưỡng, quy tắc khuyến nghị đã chốt trước.
3. Đổi `evidence_status` của kịch bản thành `READY`, thêm `experiments/tasks/SXX.json`.
4. Khi có ≥ 3 kịch bản READY: `experiments/protocol.json → design = within_latin`, `scenarios = [...]`.

Kiến trúc hiện tại (Decision Brief, views A/B/C, truy vết, thực nghiệm) dùng lại được; schema SQL hiện là riêng cho Nmap (bảng `technical_findings` có port/protocol), nên S02/S04 cần bảng finding tổng quát hơn, tức là một thay đổi schema mà người vận hành phải duyệt.
