"""Build DT149_HANDOFF/ (+ .zip): verified material for writing the Word report and slides elsewhere.

    python -m src.handoff        # writes DT149_HANDOFF/ and DT149_HANDOFF.zip at the project root

Copies only (never moves or edits sources). Every number in bang_so_lieu.csv is read from a saved
summary.json, with the file and field it came from. Refuses secret-like files (.env*, *.pem, *.key).
START_HERE.md is written by hand and kept in docs/handoff/START_HERE.md.
"""

from __future__ import annotations

import csv
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "DT149_HANDOFF"
ZIP = ROOT / "DT149_HANDOFF.zip"
TE1 = "experiments/tech_eval/runs/20261215T060131Z"
TE2 = "experiments/tech_eval2/runs/20261215T080024Z"
LV1 = "experiments/lab_verify/runs/20261218T092317Z"
LV2 = "experiments/lab_verify2/runs/20261218T100359Z"

COPY = {  # destination folder -> sources (files or folders, relative to ROOT)
    "": ["docs/handoff/START_HERE.md"],
    "01_yeu_cau_excel": ["docs/rubric/DT149.xlsx", "docs/handoff/yeu_cau_excel.md"],
    "02_bai_bao_goc": ["docs/paper/Harel_Carmeli_2025_Cybersecurity_Oversight_Framework.pdf.pdf",
                       "docs/phase1/paper_replication_sheet.md", "docs/final/02_anh_xa_bai_bao.md",
                       "presentation/final/assets/paper_table1.png", "presentation/final/assets/paper_table2_routine.png"],
    "03_doi_chieu_yeu_cau": ["docs/final/07_mo_ta_de_tai.md", "docs/final/10_ra_soat_quan_tri.md",
                             "docs/final/08_threat_model_va_du_lieu.md", "docs/final/11_huong_dan_lab_trong_nguong.md"],
    "04_kien_truc_cong_thuc": ["docs/handoff/kien_truc_va_cong_thuc.md", "README.md", "config/policy.json", "config/scenarios.json", "requirements.txt",
                               "docs/phase1/research_design_and_midterm_scope.md", "docs/final/03_giao_thuc_thuc_nghiem.md"],
    "05_du_lieu_goc_va_checksum": ["data/raw/nmap", "data/manifest/data_manifest.csv", "data/manifest/data_quality.json",
                                   "MANIFEST.sha256"],
    "06_ket_qua_thuc_nghiem/v1_tech_eval": ["experiments/tech_eval/protocol.json", "experiments/tech_eval/protocol.lock",
                                            f"{TE1}/summary.json", f"{TE1}/summary.md", f"{TE1}/run.log", f"{TE1}/policy.json"],
    "06_ket_qua_thuc_nghiem/v2_tech_eval2": ["experiments/tech_eval2/protocol.json", "experiments/tech_eval2/protocol.lock",
                                             f"{TE2}/summary.json", f"{TE2}/summary.md", f"{TE2}/run.log"],
    "06_ket_qua_thuc_nghiem/lab_dot1_khoa_truoc": ["experiments/lab_verify/protocol.json", "experiments/lab_verify/protocol.lock", LV1],
    "06_ket_qua_thuc_nghiem/lab_dot2_bo_sung": ["experiments/lab_verify2/protocol.json", "experiments/lab_verify2/protocol.lock", LV2],
    "06_ket_qua_thuc_nghiem/tai_lap_pipeline": ["experiments/pipeline_runs"],
    "06_ket_qua_thuc_nghiem/thuc_nghiem_nguoi_CHUA_CHAY": ["experiments/protocol.json", "docs/final/06_bo_tai_lieu_buoi_thu_nghiem.md"],
    "07_bieu_do": [f"{TE1}/charts", f"{TE2}/charts/scaling.png", "experiments/lab_verify2/so_sanh_hai_dot.png", "data/manifest/eda"],
    "08_anh_dashboard_lab": ["docs/final/screenshots", "presentation/final/demo_frames", "presentation/DT149_demo.gif"],
    "09_nguon_va_doi": ["docs/final/doi_kiem_tra.csv"],
    "10_tai_lieu_tham_khao_cho_viet": ["docs/final/09_noi_dung_bao_cao.md", "presentation/final/cau_hoi_bao_ve.md",
                                       "docs/final/05_tong_ket_cuoi_ky.md", "presentation/DT149_Final_Defense.pptx"],
}
SKIP_PARTS = {"__pycache__", ".pytest_cache", "node_modules", ".venv", "venv"}


def _secret_like(p: Path) -> bool:
    return p.name.startswith(".env") or p.suffix in {".pem", ".key", ".pfx"}


def _copy(src: Path, dst_dir: Path) -> None:
    if src.is_dir():
        for f in sorted(src.rglob("*")):
            if f.is_file() and not SKIP_PARTS & set(f.parts) and f.suffix != ".pyc":
                _copy(f, dst_dir / src.name / f.relative_to(src).parent)
        return
    if _secret_like(src):
        raise SystemExit(f"[DT149] Từ chối: {src} giống file secret.")
    dst_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst_dir / src.name)


def _j(rel: str) -> dict:
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def metrics_table() -> list[dict]:
    rows = []

    def add(group, metric, value, source, field, kind, note=""):
        rows.append({"nhom": group, "chi_so": metric, "gia_tri": value, "loai_du_lieu": kind,
                     "file_nguon": source, "truong": field, "ghi_chu": note})

    s1 = _j(f"{TE1}/summary.json")
    for pol, v in s1["per_policy"].items():
        src = f"{TE1}/summary.json"
        add("v1", f"KPI-1 policy {pol}", v["kpi1"][0], src, f"per_policy.{pol}.kpi1", "LAB thật (D1)",
            "baseline báo cáo" if pol.startswith("1.2") else ("đối chứng" if pol == "1.0" else "độ nhạy"))
        add("v1", f"KPI-2 (%) policy {pol}", v["kpi2"][0], src, f"per_policy.{pol}.kpi2", "LAB thật (D1)")
        add("v1", f"Khuyến nghị policy {pol}", v["recommended"][0], src, f"per_policy.{pol}.recommended", "LAB thật (D1)")
        add("v1", f"KPI khớp đếm độc lập, policy {pol}", f"{v['kpi_match_runs']}/{s1['n_runs']}", src, f"per_policy.{pol}.kpi_match_runs", "LAB thật (D1)")
        add("v1", f"Truy vết finding KPI-1, policy {pol}", f"{v['trace_ok']}/{v['trace_total']}", src, f"per_policy.{pol}.trace_ok", "LAB thật (D1)")
        add("v1", f"Thời gian dựng brief median (ms), policy {pol}", round(v["build_s_median"] * 1000, 1), src,
            f"per_policy.{pol}.build_s_median", "thời gian máy", "không phải Decision Time của người")
    for k, v in s1["dashboards"].items():
        add("v1", f"Mắt xích truy vết dashboard {k}", f"{v['n_links'][0]}/4", f"{TE1}/summary.json", f"dashboards.{k}.n_links", "LAB thật (D1)")
    add("v1", "Lỗi tiêm phát hiện F1–F8", f"{sum(1 for x in s1['faults'].values() if x == s1['n_runs'])}/{len(s1['faults'])} (mỗi lỗi {s1['n_runs']}/{s1['n_runs']} run)",
        f"{TE1}/summary.json", "faults", "lỗi tiêm có kiểm soát")
    add("v1", "Giả thuyết đạt", f"{sum(s1['verdicts'].values())}/{len(s1['verdicts'])}", f"{TE1}/summary.json", "verdicts", "—")

    s2 = _j(f"{TE2}/summary.json")
    src = f"{TE2}/summary.json"
    for ds, d in s2["E1"].items():
        kind = "LAB thật, quét chính thức" if ds == "D1" else "LAB thật, quét thử"
        add("v2", f"{ds}: số port mở XML / .gnmap", f"{d['n_open_xml']}/{d['n_open_gnmap']}", src, f"E1.{ds}.n_open_xml", kind)
        for pol, v in d["policies"].items():
            add("v2", f"{ds}: KPI-1 policy {pol} (pipeline = .gnmap?)", f"{v['pipeline']['KPI-1']:g} ({'khớp' if v['match'] else 'KHÔNG khớp'})",
                src, f"E1.{ds}.policies.{pol}", kind)
        add("v2", f"{ds}: KPI-2 (%) policy 1.2", d["policies"]["1.2-nmap-service-alias"]["pipeline"]["KPI-2"], src, f"E1.{ds}.policies", kind)
    add("v2", "D1: KPI-1 nếu bỏ finding độ tin cậy thấp (513)", s2["E1"]["D1"]["kpi1_without_low_confidence"], src,
        "E1.D1.kpi1_without_low_confidence", "LAB thật (D1)", "khuyến nghị vẫn O2")
    agree = sum(sum(e["agree"].values()) for e in s2["E2"])
    total = sum(e["n"] * len(e["agree"]) for e in s2["E2"])
    add("v2", "Dữ liệu tổng hợp: kết quả khớp đáp án", f"{agree}/{total}", src, "E2[].agree", "TỔNG HỢP (không phải LAB)")
    add("v2", "Tổng hợp: scan TRONG NGƯỠNG theo 1.2 (3 seed)", ", ".join(str(e["status_counts"]["1.2-nmap-service-alias"]["WITHIN"]) for e in s2["E2"]),
        src, "E2[].status_counts", "TỔNG HỢP (không phải LAB)")
    add("v2", "Tổng hợp: quyết định 1.0 khác 1.2 (trên 300 scan, 3 seed)", ", ".join(str(e["decision_differs_1.0_vs_1.2"]) for e in s2["E2"]),
        src, "E2[].decision_differs_1.0_vs_1.2", "TỔNG HỢP (không phải LAB)", "mô tả, không phải độ chính xác")
    flip = sum(min(e["flip"]["detected_stored_sha"], e["flip"]["detected_reference"]) for e in s2["E3"])
    add("v2", "Sửa 1 byte ngẫu nhiên bị phát hiện", f"{flip}/{sum(e['flip']['n'] for e in s2['E3'])}", src, "E3[].flip", "lỗi tiêm ngẫu nhiên trên bản sao D1")
    add("v2", "Cắt cụt file bị phát hiện", f"{sum(min(e['truncate']['detected_stored_sha'], e['truncate']['detected_reference']) for e in s2['E3'])}/{sum(e['truncate']['n'] for e in s2['E3'])}",
        src, "E3[].truncate", "lỗi tiêm ngẫu nhiên trên bản sao D1")
    add("v2", "Sửa byte làm đổi KPI mà file vẫn đọc được", sum(e["flip"]["would_change_kpi_if_unchecked"] for e in s2["E3"]), src,
        "E3[].flip.would_change_kpi_if_unchecked", "lỗi tiêm ngẫu nhiên", "chỉ SHA-256 bắt được")
    for r in s2["E4"]:
        add("v2", f"Thời gian dựng brief, {r['open_ports']} port (ms, median của lượt 1 / 2 / 3)", " / ".join(f"{x * 1000:.1f}" for x in r["median_s_by_run"]),
            src, "E4[].median_s_by_run", "TỔNG HỢP, thời gian máy")
    add("v2", "Giả thuyết đạt", f"{sum(s2['verdicts'].values())}/{len(s2['verdicts'])}", src, "verdicts", "—")

    for name, rel, kind in (("LAB đợt 1 (khóa trước)", LV1, "LAB thật, 18/12/2026"), ("LAB đợt 2 (bổ sung sau)", LV2, "LAB thật, 18/12/2026")):
        s = _j(f"{rel}/summary.json")
        src = f"{rel}/summary.json"
        add(name, "Tiêu chí đạt", f"{sum(s['verdicts'].values())}/{len(s['verdicts'])} ({', '.join(k + ('✓' if v else '✗') for k, v in s['verdicts'].items())})",
            src, "verdicts", kind)
        for r in s["per_run"]:
            add(name, f"Lượt {r['run']}: port mở / KPI-1 cận dưới–cận trên / khuyến nghị",
                f"{r['n_open']} / {r['kpi1_lower']}–{r['kpi1_upper']} / {r['recommended']}", src, f"per_run[{r['run'] - 1}]", kind,
                "cận dưới = dịch vụ rủi ro cao nhận ra bằng banner; cận trên = cộng thêm port chỉ nhận theo số port")
            still = [p for p in (21, 23, 512, 513, 514, 2121) if p not in r["d1_missing_now"]]
            add(name, f"Lượt {r['run']}: port KPI-1 (policy 1.2) vẫn mở", f"{len(still)}/6", src, f"per_run[{r['run'] - 1}].d1_missing_now", kind,
                "512, 514 trả lời kiểu báo lỗi rexec/rsh, luật khóa trước không tính" if name.startswith("LAB đợt 2") else "")
    add("người", "Decision Time, KPI Comprehension, Traceability của người", "CHƯA ĐO", "experiments/protocol.json", "—",
        "không có người tham gia", "không được đưa số nào vào báo cáo")
    return rows


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if OUT.exists():
        shutil.rmtree(OUT)
    for dst, sources in COPY.items():
        for s in sources:
            _copy(ROOT / s, OUT / dst)
    rows = metrics_table()
    with (OUT / "06_ket_qua_thuc_nghiem" / "bang_so_lieu.csv").open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    files = sorted(p for p in OUT.rglob("*") if p.is_file())
    bad = [p for p in files if _secret_like(p) or SKIP_PARTS & set(p.parts)]
    if bad:
        raise SystemExit(f"[DT149] Từ chối: {bad}")
    (OUT / "CHECKSUMS.sha256").write_text(
        "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(OUT).as_posix()}\n" for p in files), encoding="utf-8")
    if ZIP.exists():
        ZIP.unlink()
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob("*")):
            if p.is_file():
                z.write(p, "DT149_HANDOFF/" + p.relative_to(OUT).as_posix())
    print(f"[DT149] {len(files) + 1} file → {OUT.name}/ và {ZIP.name} ({ZIP.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
