# DT149 – Dashboard quản trị an ninh mạng cho HĐQT giả lập

Nguyên mẫu chuyển **bằng chứng kỹ thuật thật từ lab** (Nmap) thành **KPI, trạng thái mức chấp nhận rủi ro, kịch bản và khuyến nghị quyết định cho HĐQT**, có **truy vết tới dòng XML gốc kèm kiểm tra SHA-256**, và kèm **công cụ thực nghiệm** đo Decision Time, KPI Comprehension và Traceability trên ba mức trình bày A/B/C.

## Cơ sở lý thuyết và mô hình

Đề tài tái lập có chọn lọc khung giám sát chiến lược của Harel & Carmeli (2025), *A strategic cybersecurity oversight framework: a board's imperative*, Journal of Cybersecurity, DOI `10.1093/cybsec/tyaf021`.

- **Cấu trúc khung:** 3 bước **Scanning → Interpretation → Action** × 3 giai đoạn (**Routine**, **Under Attack**, **Recovery**) × 2 vai trò HĐQT (**Controlling & Monitoring**, **Advising & Guidance**).
- **Phạm vi DT149 vận hành hóa:** ô **Routine / Advising & Guidance** cho kịch bản **S03 – Phơi lộ dịch vụ mạng**, chuyển đầu ra quét Nmap thành chỉ số và khuyến nghị ở cấp HĐQT (bài báo gốc chỉ là khung quản trị, không cung cấp thuật toán, KPI hay ngưỡng số). Chi tiết ánh xạ xem tại [docs/final/02_anh_xa_bai_bao.md](docs/final/02_anh_xa_bai_bao.md).

## Trạng thái hiện tại (2026-12-18)

| Hạng mục | Trạng thái |
|---|---|
| S03 – Phơi lộ dịch vụ mạng (Nmap, Routine, Advising & Guidance) | **Hoàn thành**, dùng bằng chứng lab thật |
| Dashboard A / B / C dùng chung một `Decision Brief` | **Hoàn thành** |
| Công cụ thực nghiệm (phân nhóm theo seed, bấm giờ, chấm điểm, lưu JSONL, phân tích) | **Hoàn thành** |
| Chạy tái lập pipeline ≥ 3 lần | **Hoàn thành** (`experiments/pipeline_runs/`) |
| Đáp án thực nghiệm S03 | **Đã khóa** 2026-12-14 (`experiments/answer_keys/S03.json`) |
| Thực nghiệm với người tham gia | **Chưa thực hiện** – chưa có người tham gia, chưa đo số liệu người. Bộ tài liệu buổi thử: [06](docs/final/06_bo_tai_lieu_buoi_thu_nghiem.md) |
| Nguồn dữ liệu demo/thực nghiệm | **XML** (`DT149_DATA_SOURCE=xml`): KPI-1 = 6, policy `1.2-nmap-service-alias` |
| SQL Server thật | **Không đồng bộ** (quyết định 15/12/2026): vẫn lưu KPI-1 = 3 theo policy 1.0; chỉ đọc bằng `SELECT`. `init` + `ingest` chỉ kiểm chứng trên DB thử nghiệm riêng |
| S01, S02, S04 | **Chưa triển khai** – chưa có bằng chứng lab; đã có giao thức thu thập ([04](docs/final/04_mo_rong_kich_ban.md)) |
| Policy | **1.2 là baseline chính thức** (KPI-1 = 6). 1.0 giữ làm mốc lịch sử (KPI-1 = 3). 1.3 = 1.2 + `bindshell` chỉ dùng phân tích độ nhạy (KPI-1 = 7) |
| Quyết định còn mở | D2 (ngưỡng KPI-2) và D3 (tolerance thời gian gián đoạn): **chưa xác định** |
| Thực nghiệm kỹ thuật (máy) | v1 `experiments/tech_eval/`, v2 `experiments/tech_eval2/`, kiểm tra LAB trực tiếp không dùng Nmap `experiments/lab_verify/`, `lab_verify2/` (18/12/2026). Chi tiết: [07](docs/final/07_mo_ta_de_tai.md) |
| Trạng thái LAB "trong ngưỡng" | **Chưa tạo**: cần thao tác trực tiếp trên VM. Hướng dẫn: [11](docs/final/11_huong_dan_lab_trong_nguong.md) |

## Kiến trúc hệ thống

```text
VMware LAB (Kali → Metasploitable 2, mạng Host-only)
  → Nmap XML + .nmap + SHA-256            data/raw/nmap/
  → Parser Nmap XML                       src/parsers/nmap_parser.py
  → SQL Server (tùy chọn, CLI ingest)     src/db.py, sql/schema.sql
  → Risk/KPI theo policy có phiên bản     src/risk_engine.py, config/policy.json
  → Decision Brief S→I→A + giải thích     src/decision.py
    + truy vết (SHA-256, dòng XML)        src/evidence.py
  → Dashboard A/B/C (chỉ đọc)             src/app.py, src/views.py
  → Ứng dụng thực nghiệm                  src/experiment_app.py, src/experiment/
```

Dashboard và ứng dụng thực nghiệm hoạt động **chỉ đọc**: mọi truy vấn SQL đi qua `db.assert_read_only` (chỉ cho phép một câu `SELECT`). Hệ thống **chỉ đưa khuyến nghị**, không tự động thực thi thay đổi kỹ thuật nào.

## Chức năng chính

- **Dashboard HĐQT 3 mức trình bày (`src/app.py`, `src/views.py`):**
  - **Mức A:** chỉ dữ liệu kỹ thuật (file quét, danh sách dịch vụ mở, độ tin cậy nhận diện).
  - **Mức B:** bổ sung KPI, ngưỡng chấp nhận rủi ro, trạng thái rủi ro `R-S03` và bối cảnh tài sản.
  - **Mức C:** bổ sung khuyến nghị `O1/O2/O3`, chuỗi diễn giải, biên bản `.md` và truy vết 4 mắt xích (`Phương án → Rủi ro → KPI → Finding → Dòng XML + SHA-256`).
- **Kiểm tra hệ thống & độ nhạy policy:** xác minh toàn vẹn SHA-256, đối chiếu SQL Server với policy hiện hành và so sánh kết quả giữa policy 1.0, 1.2, 1.3.
- **Công cụ thực nghiệm (`src/experiment_app.py`):** phân nhóm theo seed cố định, đo thời gian bằng `time.monotonic()`, khóa đáp án bằng SHA-256 (`src/experiment/lock.py`), ghi nhận JSONL và thống kê phi tham số (`src/experiment/analyze.py`).

## Công nghệ sử dụng

- **Ngôn ngữ & giao diện:** Python 3.13, Streamlit (`1.66.0`).
- **Xử lý dữ liệu & thống kê:** `pandas`, `numpy`, `scipy`.
- **Dữ liệu & CSDL:** Nmap XML (`xml.etree.ElementTree`), SQL Server / T-SQL qua `pyodbc` (ODBC Driver 17/18).
- **Kiểm thử & trực quan hóa:** `pytest`, `matplotlib`.

## Hướng dẫn chạy từ đầu

### 1. Cài đặt môi trường

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

### 2. Chạy nhanh bằng nguồn XML (không cần SQL Server)

**Quyết định 15/12/2026:** nguồn dữ liệu chính cho demo và thực nghiệm cuối kỳ là **file XML** (`DT149_DATA_SOURCE=xml`, cho kết quả KPI-1 = 6 theo policy 1.2). Luôn đặt biến môi trường trước khi chạy (mặc định của mã là `sqlserver`):

```powershell
$env:DT149_DATA_SOURCE = "xml"
streamlit run src/app.py
```

Chạy ứng dụng thực nghiệm:

```powershell
$env:DT149_DATA_SOURCE = "xml"
streamlit run src/experiment_app.py
```

### 3. Kiểm thử, tái lập và kiểm tra manifest

```powershell
$env:DT149_DATA_SOURCE = "xml"
python -m pytest -q
python -m src.repro --runs 3 --source xml
python -m src.manifest --check
```

### 4. Cấu hình và kiểm chứng SQL Server (tùy chọn)

Xem mẫu biến môi trường trong [.env.example](.env.example) (không đưa file `.env` thật hay mật khẩu vào repository). Khuyến nghị dashboard dùng login chỉ có quyền `db_datareader`, tách khỏi login dùng cho `init`/`ingest`.

| Biến | Ý nghĩa |
|---|---|
| `DT149_DATA_SOURCE` | `sqlserver` (mặc định) hoặc `xml` |
| `DT149_SQL_SERVER` | ví dụ `localhost\SQLEXPRESS` |
| `DT149_SQL_DATABASE` | ví dụ `DT149` |
| `DT149_SQL_AUTH` | `windows` hoặc `sql` |
| `DT149_SQL_USER`, `DT149_SQL_PASSWORD` | chỉ dùng khi `DT149_SQL_AUTH=sql` |
| `DT149_SQL_DRIVER`, `DT149_SQL_TRUST_SERVER_CERTIFICATE` | tùy chọn |

Nạp dữ liệu (chỉ người vận hành chạy trên DB riêng; **không chạy lên DB thật đang giữ mốc lịch sử policy 1.0**):

```powershell
python -m src.db init
python -m src.db ingest
```

Kiểm chứng `init`/`ingest` trên DB thử nghiệm tách biệt (LocalDB, tên bắt buộc bắt đầu bằng `DT149_TEST`):

```powershell
sqllocaldb create DT149Test; sqllocaldb start DT149Test
python -m src.sync_check --server "(localdb)\DT149Test" --database DT149_TEST_SYNC --create --drop
```

Test tích hợp SQL Server thật chỉ chạy khi đã đặt đủ biến `DT149_SQL_*` và chỉ thực thi câu lệnh `SELECT`.

### 5. Thực nghiệm kỹ thuật, kiểm tra LAB và đóng gói

```powershell
python -m src.tech_eval
python -m src.tech_eval2
python -m src.lab_verify --study lab_verify2   # cần bật VM meta2 trên Host-only
python -m src.data_manifest
python -m src.package
```

`src.package` đóng gói các file trong `MANIFEST.sha256` cùng `presentation/` vào `dist/` và từ chối nếu manifest lệch hoặc phát hiện file giống secret. Chi tiết demo GIF/MP4 xem trong `presentation/final/`.

## Quy trình thực nghiệm với người tham gia (tóm tắt)

1. Đáp án S03 đã khóa từ nguồn XML (`experiments/answer_keys/S03.json`), kiểm tra hash của `policy.json`, `scenarios.json`, `protocol.json` và `tasks/S03.json`.
2. Đặt `$env:DT149_DATA_SOURCE = "xml"` và khởi chạy `streamlit run src/experiment_app.py`.
3. Người điều phối nhập mã `P01…`, xác nhận đồng ý; ứng dụng tự phân nhóm A/B/C theo seed và ghi kết quả ra `experiments/results/raw_results.jsonl`.
4. Sau ≥ 3 run hợp lệ, chạy `python -m src.experiment.analyze`.

Chi tiết xem tại [03_giao_thuc_thuc_nghiem.md](docs/final/03_giao_thuc_thuc_nghiem.md) và [06_bo_tai_lieu_buoi_thu_nghiem.md](docs/final/06_bo_tai_lieu_buoi_thu_nghiem.md).

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
|---|---|
| `src/` | Mã nguồn chính: parser, risk engine, decision brief, evidence trace, dashboard A/B/C, app thực nghiệm, CLI |
| `config/` | `policy.json` (1.0 → 1.2 baseline, biến thể 1.3), `scenarios.json` (S01–S04) |
| `sql/` | `schema.sql` (CSDL SQL Server idempotent) |
| `data/raw/nmap/` | Bằng chứng Nmap gốc + `official_sha256.txt` (không chỉnh sửa tay) |
| `data/manifest/` | Manifest dữ liệu, thống kê chất lượng và biểu đồ EDA |
| `tests/` | Unit, integration và negative tests (`pytest`) |
| `experiments/` | Giao thức khóa trước, đáp án khóa, log và kết quả thực nghiệm kỹ thuật / LAB / DB sync |
| `docs/` | Tài liệu giữa kỳ (`phase1/`), cuối kỳ (`final/`), bàn giao (`handoff/`), bài báo gốc (`paper/`), rubric (`rubric/`) |
| `presentation/` | Slide bảo vệ, ảnh/video demo và script dựng slide |
| `MANIFEST.sha256` | Bảng checksum SHA-256 kiểm tra toàn vẹn các file chính của dự án |
