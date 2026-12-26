"""Analyse real task records (experiments/results/raw_results.jsonl).

    python -m src.experiment.analyze [--results PATH] [--out DIR]

Pilot records and invalid records are excluded and counted. Comparisons and the
success rule come from experiments/protocol.json (fixed before data collection).
With no valid records the script says so and writes nothing.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from src.experiment import protocol as P
from src.experiment import storage

METRICS = ("decision_time_s", "comprehension_pct", "traceability_pct", "decision_quality", "confidence", "trace_time_s")


def _value(rec: dict, metric: str):
    if metric in ("comprehension_pct", "traceability_pct", "decision_quality"):
        return rec["scores"].get(metric)
    return rec.get(metric)


def describe(values: list[float]) -> dict:
    if not values:
        return {"n": 0}
    a = np.asarray(values, dtype=float)
    q1, med, q3 = np.percentile(a, [25, 50, 75])
    return {"n": int(a.size), "median": float(med), "q1": float(q1), "q3": float(q3), "iqr": float(q3 - q1),
            "mean": float(a.mean()), "min": float(a.min()), "max": float(a.max())}


def cliffs_delta(x: list[float], y: list[float]) -> float | None:
    if not x or not y:
        return None
    gt = sum(1 for a in x for b in y if a > b)
    lt = sum(1 for a in x for b in y if a < b)
    return (gt - lt) / (len(x) * len(y))


def bootstrap_median_diff(x, y, n_resamples: int, level: float, seed: int, paired: bool = False) -> tuple[float, float] | None:
    if len(x) < 2 or len(y) < 2:
        return None
    rng = np.random.default_rng(seed)
    x, y = np.asarray(x, float), np.asarray(y, float)
    if paired:
        d = x - y
        boots = np.median(d[rng.integers(0, d.size, (n_resamples, d.size))], axis=1)
    else:
        boots = (np.median(x[rng.integers(0, x.size, (n_resamples, x.size))], axis=1)
                 - np.median(y[rng.integers(0, y.size, (n_resamples, y.size))], axis=1))
    lo, hi = np.percentile(boots, [(1 - level) / 2 * 100, (1 + level) / 2 * 100])
    return float(lo), float(hi)


def test_p(x, y, direction: str, paired: bool) -> float | None:
    from scipy import stats
    alt = "greater" if direction == "greater" else "less"
    try:
        if paired:
            if len(x) < 2 or np.allclose(np.asarray(x) - np.asarray(y), 0):
                return None
            return float(stats.wilcoxon(x, y, alternative=alt).pvalue)
        if len(x) < 1 or len(y) < 1:
            return None
        return float(stats.mannwhitneyu(x, y, alternative=alt, method="auto").pvalue)
    except ValueError:
        return None


def split(records: list[dict]) -> tuple[list[dict], dict]:
    excluded = {"pilot": 0, "invalid": 0, "timeout": 0}
    valid = []
    for r in records:
        if r.get("is_pilot"):
            excluded["pilot"] += 1
        elif storage.validate(r):
            excluded["invalid"] += 1
        else:
            if r.get("timeout"):
                excluded["timeout"] += 1      # kept, but reported (decision time capped by protocol)
            valid.append(r)
    return valid, excluded


def compare(valid: list[dict], metric: str, pair: list[str], direction: str, proto: dict, paired: bool) -> dict:
    x_cond, y_cond = pair
    if paired:
        by_p: dict[str, dict] = {}
        for r in valid:
            by_p.setdefault(r["participant"], {})[r["condition"]] = _value(r, metric)
        rows = [(v[x_cond], v[y_cond]) for v in by_p.values() if x_cond in v and y_cond in v
                and v[x_cond] is not None and v[y_cond] is not None]
        x, y = [a for a, _ in rows], [b for _, b in rows]
    else:
        x = [_value(r, metric) for r in valid if r["condition"] == x_cond and _value(r, metric) is not None]
        y = [_value(r, metric) for r in valid if r["condition"] == y_cond and _value(r, metric) is not None]
    sc = proto["success_criteria"]
    delta = cliffs_delta(x, y)
    ci = bootstrap_median_diff(x, y, sc["bootstrap_resamples"], sc["ci_level"], proto["seed"], paired)
    med_diff = float(np.median(x) - np.median(y)) if x and y else None
    sign = 1 if direction == "greater" else -1
    supported = None
    if med_diff is not None and delta is not None and ci is not None:
        supported = bool(sign * med_diff > 0 and sign * delta >= sc["cliffs_delta_min"]
                         and (ci[0] > 0 if sign > 0 else ci[1] < 0))
    return {"metric": metric, "x": x_cond, "y": y_cond, "direction": direction, "n_x": len(x), "n_y": len(y),
            "median_diff": med_diff, "cliffs_delta": delta, "bootstrap_ci": ci,
            "p_value": test_p(x, y, direction, paired), "supported_exploratory": supported}


def analyse(records: list[dict], proto: dict) -> dict:
    valid, excluded = split(records)
    paired = proto["design"] == "within_latin"
    by_cond = {c: {m: describe([_value(r, m) for r in valid if r["condition"] == c and _value(r, m) is not None])
                   for m in METRICS} for c in P.CONDITIONS}
    hyps = []
    for h in proto["hypotheses"]:
        rq = next(q for q in proto["research_questions"] if q["id"] == h["rq"])
        res = compare(valid, rq["metric"], rq["primary"], h["direction"], proto, paired)
        res["secondary"] = [compare(valid, rq["metric"], pair, h["direction"], proto, paired) for pair in rq.get("secondary", [])]
        if rq.get("guard_metric"):
            gx = by_cond[rq["primary"][0]][rq["guard_metric"]].get("median")
            gy = by_cond[rq["primary"][1]][rq["guard_metric"]].get("median")
            res["guard"] = {"metric": rq["guard_metric"], "x_median": gx, "y_median": gy,
                            "ok": (gx is not None and gy is not None and gx >= gy)}
            if res["supported_exploratory"] is not None:
                res["supported_exploratory"] = res["supported_exploratory"] and res["guard"]["ok"]
        hyps.append({"id": h["id"], "text": h["text"], **res})
    item_acc = {}
    for r in valid:
        for q, ok in r["scores"].get("items", {}).items():
            item_acc.setdefault(r["condition"], {}).setdefault(q, []).append(bool(ok))
    errors = {c: {q: round(100 * (1 - sum(v) / len(v)), 1) for q, v in qs.items()} for c, qs in item_acc.items()}
    runs = sorted({r["participant"] for r in valid})
    return {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "protocol_version": proto["protocol_version"], "design": proto["design"],
            "n_records": len(records), "n_valid": len(valid), "excluded": excluded,
            "n_runs": len(runs), "meets_min_runs": len(runs) >= proto["planned_participants"]["minimum_runs"],
            "by_condition": by_cond, "hypotheses": hyps, "item_error_rate_pct": errors,
            "policy_versions": sorted({r["policy_version"] for r in valid}),
            "answer_key_digests": sorted({r["answer_key_digest"] for r in valid})}


def to_markdown(res: dict) -> str:
    def f(v, d=2):
        return "—" if v is None else (f"{v:.{d}f}" if isinstance(v, float) else str(v))
    L = [f"# Kết quả thực nghiệm DT149 ({res['generated_at']})", "",
         f"- Bản ghi: {res['n_records']} · hợp lệ: {res['n_valid']} · loại: {res['excluded']}",
         f"- Số run (người tham gia): {res['n_runs']} · đạt tối thiểu: {'có' if res['meets_min_runs'] else 'CHƯA'}",
         f"- Thiết kế: {res['design']} · policy: {', '.join(res['policy_versions'])}", "",
         "## Mô tả theo mức trình bày", "", "| Mức | Chỉ số | n | Median | IQR | Mean |", "|---|---|---|---|---|---|"]
    for c, ms in res["by_condition"].items():
        for m, d in ms.items():
            L.append(f"| {c} | {m} | {d['n']} | {f(d.get('median'))} | {f(d.get('iqr'))} | {f(d.get('mean'))} |")
    L += ["", "## Giả thuyết (tiêu chí đã khóa trong protocol.json)", "",
          "| H | So sánh | n | Δ median | Cliff's δ | CI 95% | p | Hỗ trợ (thăm dò) |", "|---|---|---|---|---|---|---|---|"]
    for h in res["hypotheses"]:
        for row, tag in [(h, "chính")] + [(s, "phụ") for s in h["secondary"]]:
            ci = row["bootstrap_ci"]
            L.append(f"| {h['id']} ({tag}) | {row['metric']}: {row['x']} vs {row['y']} | {row['n_x']}/{row['n_y']} | "
                     f"{f(row['median_diff'])} | {f(row['cliffs_delta'])} | {'—' if ci is None else f'[{ci[0]:.2f}, {ci[1]:.2f}]'} | "
                     f"{f(row['p_value'], 3)} | {'—' if row['supported_exploratory'] is None else ('có' if row['supported_exploratory'] else 'không')} |")
    L += ["", "## Tỷ lệ sai theo câu hỏi (phân tích lỗi)", ""]
    for c, qs in res["item_error_rate_pct"].items():
        L.append(f"- {c}: " + ", ".join(f"{q} {v}%" for q, v in sorted(qs.items())))
    L += ["", "Kết quả là thăm dò (mẫu nhỏ, người tham gia đóng vai HĐQT), không kiểm định khung của bài báo cho HĐQT thật."]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    proto = P.load_protocol()
    path = args.results or storage.results_file()
    records = storage.load(path)
    valid, excluded = split(records)
    if not valid:
        print(f"[DT149] Chưa có bản ghi thực nghiệm hợp lệ trong {path} (loại: {excluded}). Không tạo báo cáo.")
        return 0
    res = analyse(records, proto)
    out = args.out or path.parent / "analysis"
    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    (out / f"analysis_{stamp}.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / f"analysis_{stamp}.md").write_text(to_markdown(res), encoding="utf-8")
    print(to_markdown(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
