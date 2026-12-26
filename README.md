# DT149 – Dashboard quản trị an ninh mạng cho HĐQT giả lập

DT149 là nguyên mẫu chuyển **bằng chứng kỹ thuật thật từ môi trường lab** (Nmap XML) thành **KPI, đánh giá mức chấp nhận rủi ro, kịch bản và phương án quyết định cho Hội đồng quản trị (HĐQT)**, kèm **truy vết tới dòng XML gốc (xác minh SHA-256)** và **công cụ thực nghiệm** trên ba mức trình bày A / B / C.

Cơ sở lý thuyết: khung giám sát chiến lược của Harel & Carmeli (2025), *A strategic cybersecurity oversight framework: a board's imperative* (*Journal of Cybersecurity*, DOI `10.1093/cybsec/tyaf021`). DT149 vận hành hóa ô **Routine / Advising & Guidance** (`Scanning → Interpretation → Action`) cho kịch bản **S03 – Phơi lộ dịch vụ mạng** ([docs/final/02_anh_xa_bai_bao.md](docs/final/02_anh_xa_bai_bao.md)).

## Chức năng chính

- **Phân tích bằng chứng & kiểm tra toàn vẹn (`src/parsers/nmap_parser.py`, `src/evidence.py`):** đọc Nmap XML chính thức, tính lại SHA-256 đối chiếu manifest và `official_sha256.txt`, định vị chính xác dòng `<port>` trong file XML.
- **Đánh giá rủi ro & Decision Brief (`src/risk_engine.py`, `src/decision.py`):** tính `KPI-1`, `KPI-2` theo policy có phiên bản (`config/policy.json`), gắn cờ finding độ tin cậy thấp (`method="table"`), sinh chuỗi diễn giải `S → I → A` và khuyến nghị `O1`/`O2`/`O3` (chỉ khuyến nghị, không tự động thực thi).
- **Dashboard 3 mức trình bày (`src/app.py`, `src/views.py`):**
  - **Mức A:** dữ liệu kỹ thuật (file quét, danh sách dịch vụ mở, độ tin cậy nhận diện).
  - **Mức B:** bổ sung KPI, ngưỡng chấp nhận rủi ro, trạng thái `R-S03` và bối cảnh tài sản.
  - **Mức C:** bổ sung khuyến nghị, chuỗi diễn giải, biên bản `.md` và truy vết 4 cấp (`Phương án → Rủi ro → KPI → Finding → Dòng XML + SHA-256`).
- **Kiểm tra hệ thống & độ nhạy:** đối chiếu tính nhất quán giữa dữ liệu SQL Server (chỉ `SELECT` qua `db.assert_read_only`) với policy hiện hành, và phân tích độ nhạy giữa policy `1.0`, `1.2` và `1.3`.
- **Công cụ thực nghiệm (`src/experiment_app.py`, `src/experiment/`):** phân nhóm theo seed cố định, khóa đáp án bằng SHA-256 (`experiments/answer_keys/S03.json`), đo thời gian bằng `time.monotonic()`, ghi JSONL và phân tích thống kê phi tham số.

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

## Công nghệ sử dụng

- **Ngôn ngữ & giao diện:** Python 3.13, Streamlit (`1.66.0`).
- **Xử lý dữ liệu & thống kê:** `pandas`, `numpy`, `scipy`.
- **Dữ liệu & CSDL:** Nmap XML (`xml.etree.ElementTree`), SQL Server / T-SQL qua `pyodbc` (ODBC Driver 17/18).
- **Kiểm thử & biểu đồ:** `pytest`, `matplotlib`.

## Kết quả đã thực hiện

- **Kịch bản S03 (bằng chứng lab chính thức `dt149_s03_official_20261020.xml`, 24 port mở):**
  - Theo baseline `1.2-nmap-service-alias`: **KPI-1 = 6** (ftp 21, telnet 23, exec 512, login 513, shell 514, ftp 2121; vượt ngưỡng `= 0`), **KPI-2 = 91,67%** (`22/24` dịch vụ ngoài danh mục `{ssh, http, https}`), rủi ro `R-S03` ở trạng thái **VƯỢT**, khuyến nghị **O2** (khắc phục).
  - Độ nhạy policy: `1.0` (KPI-1 = 3), `1.2` (KPI-1 = 6) và `1.3` (KPI-1 = 7) đều cho cùng khuyến nghị `O2`.
- **Thực nghiệm kỹ thuật tự động (`experiments/tech_eval/`, `experiments/tech_eval2/`):**
  - Tái lập ổn định (`experiments/pipeline_runs/`), 100% khớp đếm độc lập trên `dt149_s03_official_20261020.xml` (24 port) và `dt149_nmap_initial.xml` (23 port) khi đối chiếu `.gnmap`.
  - Khớp `2.700/2.700` trường hợp tổng hợp (gồm nhánh `WITHIN → O1`), phát hiện `8/8` lỗi tiêm F1–F8 và `900/900` lần làm sai lệch file bằng SHA-256.
  - Truy vết `30/30` lượt finding KPI-1 về đúng dòng XML + SHA-256; kiểm chứng rò rỉ giữa mức A/B/C (`A` 0/4, `B` 1/4, `C` 4/4 mắt xích).
- **Kiểm tra trực tiếp VM LAB (`experiments/lab_verify/`, `experiments/lab_verify2/`):** ghi nhận đầy đủ cả đợt 1 (`1/4` tiêu chí do quét khi VM đang khởi động) và đợt 2 (`3/4` tiêu chí; `6/6` port KPI-1 vẫn mở và khuyến nghị `O2` lặp lại). Chi tiết giới hạn và sai sót xem tại [docs/final/05_tong_ket_cuoi_ky.md](docs/final/05_tong_ket_cuoi_ky.md) và [docs/final/07_mo_ta_de_tai.md](docs/final/07_mo_ta_de_tai.md).
- **Kiểm thử & đồng bộ DB:** `python -m pytest -q` đạt `137 passed, 1 skipped` (test DB thật chỉ chạy khi đặt biến `DT149_SQL_*`); kiểm chứng `init`/`ingest` trên LocalDB thử nghiệm (`experiments/db_sync_tests/`) đạt `9/9`.

## Hướng dẫn chạy từ đầu

### 1. Cài đặt môi trường

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

### 2. Chạy Dashboard và App thực nghiệm bằng nguồn XML (không cần SQL Server)

```powershell
$env:DT149_DATA_SOURCE = "xml"
streamlit run src/app.py
```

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

### 4. Cấu hình SQL Server (tùy chọn)

Xem mẫu biến môi trường trong [.env.example](.env.example) (không đưa `.env` thật hay mật khẩu vào repository). Khi chạy trên DB thử nghiệm riêng (LocalDB, tên bắt buộc bắt đầu bằng `DT149_TEST`):

```powershell
sqllocaldb create DT149Test; sqllocaldb start DT149Test
python -m src.sync_check --server "(localdb)\DT149Test" --database DT149_TEST_SYNC --create --drop
```

Nạp dữ liệu vào DB riêng: `python -m src.db init` và `python -m src.db ingest`.

### 5. Chạy các script thực nghiệm kỹ thuật & EDA

```powershell
python -m src.data_manifest
python -m src.tech_eval
python -m src.tech_eval2
python -m src.lab_verify --study lab_verify2   # cần VM meta2 trên mạng Host-only
```

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
|---|---|
| `src/` | Mã nguồn chính: parser, risk engine, decision brief, evidence trace, dashboard A/B/C, app thực nghiệm, CLI |
| `config/` | `policy.json` (1.0 → 1.2 baseline, biến thể 1.3), `scenarios.json` (S01–S04) |
| `sql/` | `schema.sql` (schema SQL Server idempotent) |
| `data/raw/nmap/` | Bằng chứng Nmap gốc và checksum (`official_sha256.txt`) |
| `data/manifest/` | Manifest dữ liệu, thống kê chất lượng và biểu đồ EDA |
| `tests/` | Unit, integration và negative tests (`pytest`) |
| `experiments/` | Giao thức khóa trước, đáp án khóa, log, biểu đồ và kết quả thực nghiệm |
| `docs/` | Tài liệu nghiên cứu, ánh xạ bài báo, threat model, rà soát quản trị và ảnh chụp minh chứng |
| `MANIFEST.sha256` | Checksum SHA-256 kiểm tra toàn vẹn các file chính của dự án |
