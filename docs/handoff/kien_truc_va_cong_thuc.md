# DT149 – Kiến trúc và công thức (tóm tắt để viết báo cáo)

Nguồn gốc: `config/policy.json` (thư mục 04), `README.md`, `02_bai_bao_goc/02_anh_xa_bai_bao.md`.

## Kiến trúc

```
VMware LAB, mạng Host-only 192.168.182.0/24 (không ra Internet)
  Kali Linux ──Nmap -sV──► Metasploitable 2 ("meta2", 192.168.182.103, cố ý có lỗ hổng)
        │  file .xml / .nmap / .gnmap + SHA-256 (official_sha256.txt)
        ▼
  Parser Nmap XML ─► finding = mỗi port đang mở                       [Scanning]
        ▼
  Risk engine + policy đã khóa ─► KPI-1, KPI-2, R-S03 so với ngưỡng    [Interpretation]
        ▼
  Decision Brief ─► khuyến nghị O1/O2/O3 (chỉ khuyến nghị)            [Action]
        ▼
  Dashboard A / B / C (chỉ đọc) + truy vết tới dòng XML + SHA-256
  App thực nghiệm với người (đã sẵn sàng, chưa chạy)
  SQL Server: chỉ SELECT; DB thật vẫn lưu theo policy 1.0, chưa đồng bộ, nên demo dùng XML
```

Ba mức dashboard:
- A: chỉ dữ liệu kỹ thuật.
- B: thêm KPI, rủi ro và ngưỡng.
- C: thêm khuyến nghị, giải thích và truy vết.

## Công thức (policy 1.2, baseline báo cáo)

**KPI-1**
- Định nghĩa: số dịch vụ đang mở thuộc {telnet, ftp, rsh, rlogin, rexec}.
- Tên Nmap được chuẩn hóa: exec → rexec, login → rlogin, shell → rsh.
- Ngưỡng chấp nhận: **= 0**, khóa trước lần quét chính thức (20/10/2026).

**KPI-2**
- Định nghĩa: % dịch vụ đang mở nằm ngoài {ssh, http, https}. http qua ssl được tính là https.
- Ngưỡng: **chưa chốt**, chỉ để tham khảo.

**Trạng thái R-S03**
- VƯỢT khi KPI-1 > 0.
- TRONG NGƯỠNG khi KPI-1 = 0.

**Luật khuyến nghị**
- VƯỢT → khuyến nghị **O2** (khắc phục). O3 (cô lập) tạm chấp nhận được. Không khuyến nghị O1.
- TRONG NGƯỠNG → khuyến nghị **O1** (chấp nhận và theo dõi).

**Ba phiên bản policy** (cùng danh mục dịch vụ, cùng ngưỡng):

| Policy | Khác ở đâu | Vai trò | KPI-1 trên D1 |
|---|---|---|---|
| 1.0 | So khớp nguyên văn tên Nmap | Đối chứng | 3 |
| **1.2** | Chuẩn hóa tên exec/login/shell | **Baseline** | **6** |
| 1.3 | 1.2 + bindshell (port 1524) | Độ nhạy | 7 |

Khác biệt 3 → 6 → 7 là do định nghĩa. **Không được gọi đây là cải thiện độ chính xác.**

## Ánh xạ với bài gốc

DT149 vận hành hóa ô **Routine** của khung (Bảng 2, tr. 5). Hai vai trò HĐQT lấy từ Bảng 1 (tr. 3).

Bài gốc **không có** KPI, ngưỡng hay số liệu định lượng. Vì vậy DT149 không so số với bài gốc và không tuyên bố vượt bài gốc.
