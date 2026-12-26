# DT149 – Thao tác còn cần người dùng: tạo trạng thái LAB "trong ngưỡng"

> Ngày 18/12/2026. Claude đã chụp snapshot `DT149_truoc_kiem_tra_20261218` cho VM **meta2** và **Kali Linux**. Hai bước dưới đây cần đăng nhập vào máy ảo nên Claude không tự làm.

## Tiêu chí, ghi trước khi đổi trạng thái

| Trạng thái | Cách tạo | Kết quả mong đợi theo policy 1.2 (đã khóa) |
|---|---|---|
| VƯỢT (hiện tại) | Không đổi gì | KPI-1 > 0 → VƯỢT → O2 |
| TRONG NGƯỠNG | Tắt mọi dịch vụ ftp, telnet, exec/login/shell (21, 23, 512, 513, 514, 2121) trong meta2 | KPI-1 = 0 → TRONG NGƯỠNG → O1 |

Hệ thống đạt nếu cả hai điều kiện sau đúng:
- Pipeline chấm đúng trạng thái và khuyến nghị trên file Nmap mới.
- Kiểm tra độc lập `python -m src.lab_verify --study lab_verify2` không còn thấy 6 port trên ở trạng thái mở. Kiểm tra này bỏ qua tiêu chí LV2–LV4 vì chúng mô tả trạng thái VƯỢT.

Không đổi ngưỡng hay danh mục dịch vụ.

## Các bước

1. **Trong meta2** (đăng nhập ở cửa sổ VMware):
   - Chạy `sudo netstat -tlnp` để xem tiến trình nào giữ các port 21, 23, 512, 513, 514 và 2121.
   - Dừng các tiến trình đó. Trên Metasploitable 2, các port này thường do `inetd`/`xinetd` và `proftpd` giữ.
   - Chạy lại `sudo netstat -tlnp` để xác nhận không còn port nào trong số đó.
2. **Trong Kali**, quét qua mạng Host-only:

   ```
   nmap -sV -oA dt149_s03_within_<yyyymmdd> 192.168.182.103
   sha256sum dt149_s03_within_<yyyymmdd>.xml
   ```

3. Chép 3 file `.xml`, `.nmap`, `.gnmap` vào `data/raw/nmap/` (thêm file mới, không sửa file cũ), rồi báo lại cho Claude chấm và đối chiếu.
4. Sau khi xong, khôi phục snapshot cho cả hai VM:

   ```
   vmrun revertToSnapshot "<file .vmx>" DT149_truoc_kiem_tra_20261218
   ```

Không đổi card mạng: meta2 chỉ dùng Host-only.
