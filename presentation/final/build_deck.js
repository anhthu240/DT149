// DT149 – slide bảo vệ cuối kỳ (10 slide, sườn: bài toán → nghiên cứu trước → bài gốc → khoảng trống → mô hình → KPI → thiết kế → kết quả → kết luận → tài liệu). Chạy từ thư mục gốc dự án:
//   node presentation/final/build_deck.js
// Cần pptxgenjs 3.12 (công cụ dựng slide, không phải phụ thuộc của DT149): npm install pptxgenjs@3.12.0, rồi đặt NODE_PATH
// tới thư mục node_modules đó. Tùy chọn PPTX_SKILL=<thư mục có scripts/apply_theme.js> để ghi màu theme vào file.
// Số liệu đọc trực tiếp từ kết quả đã lưu, không gõ tay:
//   experiments/tech_eval/runs/<RUN>/summary.json, experiments/tech_eval2/runs/<RUN2>/summary.json, data/manifest/data_quality.json, docs/final/doi_kiem_tra.csv
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const ROOT = path.resolve(__dirname, "..", "..");
const RUN = process.env.DT149_TECH_RUN || "20261215T060131Z";
const RUN_DIR = path.join(ROOT, "experiments", "tech_eval", "runs", RUN);
const S = JSON.parse(fs.readFileSync(path.join(RUN_DIR, "summary.json"), "utf8"));
const Q = JSON.parse(fs.readFileSync(path.join(ROOT, "data", "manifest", "data_quality.json"), "utf8"));
const LOCK = JSON.parse(fs.readFileSync(path.join(ROOT, "experiments", "tech_eval", "protocol.lock"), "utf8"));
const PROTO = JSON.parse(fs.readFileSync(path.join(ROOT, "experiments", "tech_eval", "protocol.json"), "utf8"));
const DOI = fs.readFileSync(path.join(ROOT, "docs", "final", "doi_kiem_tra.csv"), "utf8").replace(/^﻿/, "")
  .trim().split(/\r?\n/).slice(1).map(parseCsvLine);
const OUT = path.join(ROOT, "presentation", "DT149_Final_Defense.pptx");

function parseCsvLine(line) {
  const out = []; let cur = "", q = false;
  for (let i = 0; i < line.length; i++) {
    const c = line[i];
    if (q) { if (c === '"' && line[i + 1] === '"') { cur += '"'; i++; } else if (c === '"') q = false; else cur += c; }
    else if (c === '"') q = true; else if (c === ",") { out.push(cur); cur = ""; } else cur += c;
  }
  out.push(cur);
  return out;
}

// ---------- numbers from saved results ----------
const P = S.per_policy;
const keys = Object.keys(P);                       // 1.0, 1.2-…, 1.3-…
const base = keys.find(k => k.startsWith("1.2"));
const v10 = keys.find(k => k.startsWith("1.0"));
const v13 = keys.find(k => k.startsWith("1.3"));
const short = k => k.split("-")[0];
const off = Object.keys(Q).find(k => k.startsWith("dt149_s03_official_"));
const QO = Q[off];
const groups = Q.policy_groups_official;
const nFaults = Object.keys(S.faults).length;
const faultsAll = Object.values(S.faults).every(f => f === S.n_runs);
if (!faultsAll) throw new Error("not every fault detected in every run: update the slide text");
const seed = (PROTO.runs.seed.match(/Seed (\d+)/) || [])[1];
if (!seed) throw new Error("bootstrap seed not found in protocol");
const verdictsPass = Object.values(S.verdicts).filter(Boolean).length;
const nVerdicts = Object.keys(S.verdicts).length;
const ms = x => (x * 1000).toFixed(1).replace(".", ",");
const links = v => S.dashboards[v].n_links[0];
const fmtPct = x => x.toFixed(2).replace(".", ",");

// ---------- theme ----------
const THEME = {
  name: "DT149 student", headFontFace: "Calibri", bodyFontFace: "Calibri",
  colors: { dk1: "111827", lt1: "FFFFFF", dk2: "374151", lt2: "F3F4F6", accent1: "2563EB", accent2: "DBEAFE",
    accent3: "6B7280", accent4: "93C5FD", accent5: "1E3A8A", accent6: "D1D5DB", hlink: "2563EB", folHlink: "1E3A8A" },
};
const INK = "111827", BLUE = "2563EB", LBLUE = "DBEAFE", GREY = "6B7280", LGREY = "E5E7EB", MID = "93C5FD";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "DT149 – Bảo vệ cuối kỳ";
pres.author = "Nhóm DT149";
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: "FFFFFF" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.85, fontSize: 30, bold: true,
      color: INK, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: "DT149 · Giám sát an ninh mạng cho HĐQT", options: { x: 0.6, y: 7.05, w: 6, h: 0.3, fontSize: 10, color: GREY, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.05, w: 0.5, h: 0.3, fontSize: 10, color: GREY, align: "right" },
});

let n = 0;
function newSlide(title, section) {
  if (section) pres.addSection({ title: section });
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: currentSection });
  s.addText(title, { placeholder: "title" });
  n++;
  return s;
}
let currentSection = "";
function section(t) { currentSection = t; pres.addSection({ title: t }); }

const txt = (s, text, o) => s.addText(text, { isTextBox: true, margin: 0, color: INK, fontSize: 14, valign: "top", ...o });
const box = (s, x, y, w, h, o = {}) => s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: o.fill || "FFFFFF" },
  line: { color: o.line || INK, width: o.lw || 1.25, dashType: o.dash || "solid" }, objectName: o.name });
const arrow = (s, x1, y1, x2, y2, color = INK) => s.addShape(pres.shapes.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2),
  w: Math.abs(x2 - x1) || 0.001, h: Math.abs(y2 - y1) || 0.001, flipH: x2 < x1, flipV: y2 < y1,
  line: { color, width: 1.5, endArrowType: "triangle" } });
function boxText(s, x, y, w, h, text, o = {}) {
  box(s, x, y, w, h, o);
  txt(s, text, { x: x + 0.1, y: y + 0.05, w: w - 0.2, h: h - 0.1, align: o.align || "center", valign: "middle",
    fontSize: o.fontSize || 14, bold: o.bold, color: o.color || INK });
}
const bullets = items => items.map((t, i) => {
  const run = typeof t === "string" ? { text: t } : t;
  return { text: run.text, options: { bullet: true, breakLine: i < items.length - 1, paraSpaceAfter: 6, ...(run.options || {}) } };
});
const chartFont = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt",
  titleFontFace: "+mn-lt", legendFontFace: "+mn-lt" };
const chartStyle = () => ({ ...chartFont, catAxisLabelColor: "374151", valAxisLabelColor: "374151", catAxisLabelFontSize: 12,
  valAxisLabelFontSize: 11, dataLabelFontSize: 12, dataLabelColor: INK, showValue: true, valGridLine: { color: "E5E7EB", size: 0.5 },
  catGridLine: { style: "none" }, titleFontSize: 13, titleColor: INK, showTitle: true });

// ---------- v2 results (other data, independent references) ----------
const RUN2 = process.env.DT149_TECH_RUN2 || "20261215T080024Z";
const S2 = JSON.parse(fs.readFileSync(path.join(ROOT, "experiments", "tech_eval2", "runs", RUN2, "summary.json"), "utf8"));
// LAB check without Nmap, 18/12/2026: study 1 (locked first) and study 2 (post-hoc follow-up, locked separately)
const LVDIR = d => { const r = path.join(ROOT, "experiments", d, "runs"); return path.join(r, fs.readdirSync(r).sort().pop(), "summary.json"); };
const LV1 = JSON.parse(fs.readFileSync(LVDIR("lab_verify"), "utf8"));
const LV2 = JSON.parse(fs.readFileSync(LVDIR("lab_verify2"), "utf8"));
const KPI1_PORTS = [21, 23, 512, 513, 514, 2121];
const lvOpen = LV2.per_run.map(r => KPI1_PORTS.filter(p => !r.d1_missing_now.includes(p)).length);
const lvVerified = LV2.per_run.map(r => r.kpi1_verified_ports.length);
const lvRec = [...new Set(LV2.per_run.map(r => r.recommended))].join("/");
const lvPass = v => Object.values(v.verdicts).filter(Boolean).length + "/" + Object.keys(v.verdicts).length;
const LOCK2 = JSON.parse(fs.readFileSync(path.join(ROOT, "experiments", "tech_eval2", "protocol.lock"), "utf8"));
const PROTO2 = JSON.parse(fs.readFileSync(path.join(ROOT, "experiments", "tech_eval2", "protocol.json"), "utf8"));
const POL3 = ["1.0", "1.2-nmap-service-alias", "1.3-bindshell-variant"];
const E1 = S2.E1;
const e1Match = Object.values(E1).every(d => d.port_service_match && Object.values(d.policies).every(v => v.match));
const nE1 = Object.values(E1).reduce((a, d) => a + Object.values(d.policies).filter(v => v.match).length, 0);
const sum = a => a.reduce((x, y) => x + y, 0);
const synAgree = sum(S2.E2.map(e => sum(POL3.map(l => e.agree[l]))));
const synTotal = sum(S2.E2.map(e => e.n * POL3.length));
const within12 = S2.E2.map(e => e.status_counts["1.2-nmap-service-alias"].WITHIN);
const diff10 = S2.E2.map(e => e["decision_differs_1.0_vs_1.2"]);
const diff13 = S2.E2.map(e => e["decision_differs_1.2_vs_1.3"]);
const flipN = sum(S2.E3.map(e => e.flip.n)), flipDet = sum(S2.E3.map(e => Math.min(e.flip.detected_stored_sha, e.flip.detected_reference)));
const truncN = sum(S2.E3.map(e => e.truncate.n)), truncDet = sum(S2.E3.map(e => Math.min(e.truncate.detected_stored_sha, e.truncate.detected_reference)));
const flipParse = sum(S2.E3.map(e => e.flip.parse_error)), flipSilent = sum(S2.E3.map(e => e.flip.would_change_kpi_if_unchecked));
const med = a => { const b = [...a].sort((x, y) => x - y); return b.length % 2 ? b[(b.length - 1) / 2] : (b[b.length / 2 - 1] + b[b.length / 2]) / 2; };
const scale = S2.E4.map(r => ({ n: r.open_ports, ms: med(r.median_s_by_run) * 1000, mib: r.peak_mib_max }));
const sc = n => scale.find(r => r.n === n);
const lowConf = E1.D1.kpi1_low_confidence;
const kpi1NoLow = E1.D1.kpi1_without_low_confidence;
const v2Pass = Object.values(S2.verdicts).filter(Boolean).length, v2N = Object.keys(S2.verdicts).length;
const num = (x, d = 0) => x.toFixed(d).replace(".", ",");
const thousands = x => String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ".");

// =====================================================================================
// 1. Bài toán và mục tiêu
section("Mở đầu");
{
  const s = newSlide("Bài toán: từ file quét kỹ thuật đến quyết định của HĐQT");
  txt(s, "DT149 – Giám sát an ninh mạng chiến lược cho Hội đồng quản trị (HĐQT), tái lập có chọn lọc Harel & Carmeli (2025)",
    { x: 0.6, y: 1.3, w: 12.1, h: 0.4, fontSize: 15, color: "374151" });
  txt(s, "HĐQT đang nhận", { x: 0.6, y: 1.95, w: 5.4, h: 0.4, fontSize: 17, bold: true });
  box(s, 0.6, 2.4, 5.4, 2.0, { fill: "F9FAFB", line: GREY });
  txt(s, "PORT     STATE SERVICE\n21/tcp   open  ftp\n23/tcp   open  telnet\n512/tcp  open  exec\n513/tcp  open  login\n…  (" + QO.open + " port đang mở)",
    { x: 0.8, y: 2.55, w: 5.0, h: 1.8, fontSize: 13, fontFace: "Courier New" });
  arrow(s, 6.25, 3.4, 7.05, 3.4, BLUE);
  txt(s, "HĐQT cần biết", { x: 7.3, y: 1.95, w: 5.4, h: 0.4, fontSize: 17, bold: true });
  box(s, 7.3, 2.4, 5.4, 2.0, { fill: LBLUE, line: BLUE });
  txt(s, bullets(["Rủi ro có vượt mức chấp nhận không?", "Nên chọn phương án nào?", "Con số lấy từ đâu, có tin được không?"]),
    { x: 7.5, y: 2.6, w: 5.0, h: 1.7, fontSize: 16 });
  txt(s, "Mục tiêu đề tài", { x: 0.6, y: 4.75, w: 5, h: 0.4, fontSize: 17, bold: true });
  txt(s, [
    { text: "MT1. ", options: { bold: true } }, { text: "Vận hành hóa ô Routine của khung: từ bằng chứng quét LAB ra KPI, mức chấp nhận rủi ro và khuyến nghị, tái lập được.", options: { breakLine: true } },
    { text: "MT2. ", options: { bold: true } }, { text: "Kiểm chứng bằng thực nghiệm máy rằng con số đúng, ổn định, truy ngược được về file gốc và phát hiện được dữ liệu sai." },
  ], { x: 0.6, y: 5.2, w: 12.1, h: 1.0, fontSize: 15, paraSpaceAfter: 6 });
  txt(s, "Thực nghiệm với người (thời gian quyết định, mức hiểu KPI) đã thiết kế nhưng chưa chạy.", { x: 0.6, y: 6.4, w: 12.1, h: 0.35, fontSize: 12, color: GREY });
  s.addNotes(`Em xin trình bày đề tài DT149: giám sát an ninh mạng chiến lược cho Hội đồng quản trị.
Bài toán là: HĐQT thường nhận một danh sách kỹ thuật như bên trái, ở đây là ${QO.open} port đang mở, trong khi họ cần trả lời ba câu bên phải: rủi ro có vượt mức chấp nhận không, chọn phương án nào, và con số có tin được không.
Đề tài có hai mục tiêu. Mục tiêu 1 là biến ô Routine của khung trong bài gốc thành một quy trình chạy được trên dữ liệu LAB. Mục tiêu 2 là kiểm chứng bằng thực nghiệm máy rằng con số đúng, ổn định, truy ngược được và hệ thống bắt được dữ liệu sai.
Phần thực nghiệm với người em đã thiết kế nhưng chưa chạy, nên em không báo cáo số liệu nào về người. (khoảng 40 giây)`);
}

// =====================================================================================
// 2. Khảo sát nghiên cứu trước
section("Nền tảng");
{
  const s = newSlide("Nghiên cứu trước: có khung, chưa có phép đo cho HĐQT");
  const items = [
    ["10.2307/256522", "Thomas, Clark, Gioia", "Lãnh đạo tổ chức", "Mô hình Scanning→Interpretation→Action"],
    ["10.2307/259138", "Forbes, Milliken", "HĐQT", "HĐQT là nhóm ra quyết định chiến lược"],
    ["10.1016/j.cose.2009.04.006", "Kraemer, Carayon, Clem", "Đội an ninh", "Yếu tố con người, tổ chức gây lỗ hổng"],
    ["10.6028/NIST.IR.8286", "NIST IR 8286", "Lãnh đạo, quản trị rủi ro", "Gắn rủi ro an ninh vào ERM"],
    ["10.1016/j.ssci.2020.105143", "Strupczewski", "Nhà nghiên cứu, bảo hiểm", "Định nghĩa rủi ro mạng"],
    ["10.1093/cybsec/tyad015", "Goh et al.", "Nhà phân tích", "LASSO dự đoán loại hậu quả vi phạm"],
    ["10.1093/cybsec/tyae013", "Mott et al.", "Tổ chức bị tấn công", "Tác hại của ransomware"],
    ["10.6028/NIST.CSWP.29", "NIST CSF 2.0", "Mọi tổ chức", "Thêm chức năng GOVERN"],
    ["10.1093/cybsec/tyaf021", "Harel & Carmeli", "HĐQT", "Khung giám sát 3×3 (bài gốc)"],
  ];
  const year = d => DOI.find(r => r[0] === d)[1];
  const x0 = 1.9, x1 = 11.45, yAxis = 3.05, step = (x1 - x0) / (items.length - 1);
  s.addShape(pres.shapes.LINE, { x: 0.7, y: yAxis, w: 11.9, h: 0, line: { color: INK, width: 1.25 } });
  items.forEach((it, i) => {
    const x = x0 + i * step, up = i % 2 === 0, last = i === items.length - 1;
    s.addShape(pres.shapes.OVAL, { x: x - 0.09, y: yAxis - 0.09, w: 0.18, h: 0.18, fill: { color: last ? BLUE : "FFFFFF" }, line: { color: last ? BLUE : INK, width: 1.25 } });
    s.addShape(pres.shapes.LINE, { x, y: up ? yAxis - 0.35 : yAxis + 0.1, w: 0, h: 0.25, line: { color: GREY, width: 0.75 } });
    const ly = up ? 1.4 : 3.5;
    txt(s, [
      { text: year(it[0]) + " · " + it[1], options: { bold: true, breakLine: true, color: last ? BLUE : INK } },
      { text: it[3], options: { breakLine: true } },
      { text: "Phục vụ: " + it[2], options: { color: GREY } },
    ], { x: x - 1.25, y: ly, w: 2.5, h: 1.25, fontSize: 11, align: "center", valign: up ? "bottom" : "top" });
  });
  // related data table
  txt(s, "Dữ liệu liên quan", { x: 0.6, y: 4.85, w: 5, h: 0.35, fontSize: 16, bold: true });
  const hdr = ["Dữ liệu", "Nguồn", "Dùng để"].map(t => ({ text: t, options: { bold: true, fill: { color: LBLUE } } }));
  s.addTable([hdr,
    ["Case công khai (SEC 8-K, báo cáo năm, tin tức)", "Bài gốc Harel & Carmeli (2025)", "Minh họa khung; không có tập dữ liệu mở, không có số đo"],
    ["Nmap XML kịch bản S03 (" + QO.open + " port mở)", "Tự tạo trong LAB, " + Q[off].scan_started_at.slice(0, 10) + ", có SHA-256", "Đầu vào KPI, khuyến nghị, truy vết"],
    ["Metasploitable 2 (máy ảo cố ý có lỗ hổng)", "Rapid7, chạy Host-only trên VMware", "Mục tiêu quét được phép, không quét máy thật"],
  ], { x: 0.6, y: 5.25, w: 12.1, colW: [4.3, 3.6, 4.2], fontSize: 12, color: INK, border: { type: "solid", color: "9CA3AF", pt: 0.75 }, margin: 0.05 });
  s.addNotes(`Phần khảo sát, em chọn 9 nguồn đã xuất bản chính thức, tất cả có DOI và em đã kiểm tra trên Crossref và doi.org, không dùng arXiv.
Đi theo thời gian: năm 1993 Thomas, Clark và Gioia đưa ra mô hình Scanning, Interpretation, Action. Năm 1999 Forbes và Milliken coi HĐQT là một nhóm ra quyết định. Sau đó là các nghiên cứu về yếu tố con người, định nghĩa rủi ro mạng, dự đoán hậu quả vi phạm, tác hại ransomware, và hai hướng dẫn của NIST, trong đó CSF 2.0 thêm chức năng GOVERN.
Năm 2025 bài gốc ghép các ý này thành khung cho HĐQT. Điểm chung: các công trình này là khung, định nghĩa hoặc hướng dẫn, không công bố một chỉ số đo được cho HĐQT để em so sánh trực tiếp.
Bảng dưới là dữ liệu: bài gốc dùng case công khai, không có tập dữ liệu mở. Đề tài không có dataset bắt buộc nên em tự tạo dữ liệu quét trong LAB. (khoảng 50 giây)`);
}

// =====================================================================================
// 3. Bài báo gốc, mô hình và hạn chế
{
  const s = newSlide("Bài báo gốc: mô hình Strategic Sensemaking và hạn chế tác giả nêu");
  const A = path.join(ROOT, "presentation", "final", "assets");
  s.addImage({ path: path.join(A, "paper_table1.png"), x: 0.6, y: 1.3, w: 6.3, h: 6.3 * 514 / 1556, altText: "Table 1 của bài gốc" });
  txt(s, "Bảng 1 (tr. 3): 2 vai trò HĐQT × 3 giai đoạn", { x: 0.6, y: 3.42, w: 6.3, h: 0.3, fontSize: 11, color: GREY });
  txt(s, "Hạn chế tác giả tự nêu (tr. 9)", { x: 7.4, y: 1.3, w: 5.3, h: 0.4, fontSize: 17, bold: true });
  txt(s, bullets(["L1. Chưa kiểm định thực nghiệm", "L2. Chỉ dùng dữ liệu thứ cấp (case công khai)", "L3. Khó quan sát thảo luận thật của HĐQT"]),
    { x: 7.4, y: 1.75, w: 5.3, h: 1.2, fontSize: 14 });
  txt(s, "Bài báo không có số liệu định lượng; DT149 tái lập cấu trúc khung, không tái lập kết quả.", { x: 7.4, y: 3.0, w: 5.3, h: 0.6, fontSize: 13, color: "374151" });
  s.addImage({ path: path.join(A, "paper_table2_routine.png"), x: 0.6, y: 3.85, w: 10.6, h: 10.6 * 517 / 2110, altText: "Table 2 của bài gốc, hàng Routine" });
  txt(s, "Bảng 2 (tr. 5), hàng Routine: mỗi bước Scanning → Interpretation → Action có một việc chính (key practice) và câu hỏi chính (key inquiry). Khung lặp lại ở Under Attack và Recovery.",
    { x: 0.6, y: 6.5, w: 12.1, h: 0.45, fontSize: 11, color: GREY });
  s.addNotes(`Đây là bài gốc của Harel và Carmeli năm 2025. Bảng 1 ở trên cắt nguyên từ PDF: HĐQT có 2 vai trò là kiểm soát giám sát và tư vấn định hướng, qua 3 giai đoạn bình thường, đang bị tấn công và phục hồi.
Bảng 2 ở dưới là hàng Routine: mỗi bước Scanning, Interpretation, Action có một việc chính và câu hỏi chính. Ví dụ Scanning là tìm tài sản và quy trình quan trọng cùng mối đe dọa tương ứng; Action là đưa ra định hướng và thứ tự ưu tiên.
Tác giả tự thừa nhận 3 hạn chế: chưa kiểm định thực nghiệm, chỉ dùng dữ liệu thứ cấp, và khó quan sát thảo luận thật của HĐQT.
Vì bài báo không có kết quả định lượng, em tái lập cấu trúc của khung chứ không tái lập con số nào. (khoảng 45 giây)`);
}

// =====================================================================================
// 4. Khoảng trống và đóng góp
{
  const s = newSlide("Khoảng trống DT149 tự xác định và phần DT149 bổ sung");
  const cols = [["Khoảng trống (DT149 nhận diện)", 0.6], ["DT149 bổ sung", 4.75], ["Bằng chứng thực nghiệm", 8.9]];
  cols.forEach(([t, x]) => txt(s, t, { x, y: 1.35, w: 3.8, h: 0.4, fontSize: 16, bold: true }));
  const rows = [
    ["L4. Không có KPI, công thức, ngưỡng", "KPI-1, KPI-2; ngưỡng KPI-1 = 0 khóa trước khi quét", "TH1, TH6, TH7: KPI khớp đối chứng trên 2 file LAB và " + thousands(synTotal) + " kết quả tổng hợp"],
    ["L7. Không nói cách đưa bằng chứng kỹ thuật lên HĐQT", "Decision Brief S→I→A, dashboard A/B/C, truy vết tới dòng XML + SHA-256", "TH3: truy vết " + P[base].trace_ok + "/" + P[base].trace_total + "; C có " + links("C") + "/4 mắt xích"],
    ["L1 (một phần). Chưa kiểm định", "Giao thức khóa trước, lỗi tiêm, sửa file ngẫu nhiên", "TH4, TH8: " + nFaults + "/" + nFaults + " lỗi tiêm; " + flipDet + "/" + flipN + " lần sửa byte bị phát hiện"],
  ];
  rows.forEach((r, i) => {
    const y = 1.85 + i * 1.2;
    boxText(s, 0.6, y, 3.8, 0.95, r[0], { fontSize: 14, align: "left" });
    boxText(s, 4.75, y, 3.8, 0.95, r[1], { fill: LBLUE, line: BLUE, fontSize: 14, align: "left" });
    boxText(s, 8.9, y, 3.8, 0.95, r[2], { fontSize: 13, align: "left" });
    arrow(s, 4.4, y + 0.475, 4.75, y + 0.475, BLUE);
    arrow(s, 8.55, y + 0.475, 8.9, y + 0.475, BLUE);
  });
  txt(s, [
    { text: "Ngoài phạm vi: ", options: { bold: true } },
    { text: "L5 thủ tục phân tích khó tái lập, L6 thiên lệch chọn case lớn, L8 điều chỉnh xuyên văn hóa; L2, L3 cần dữ liệu HĐQT thật.", options: { breakLine: true } },
    { text: "Chưa làm: ", options: { bold: true } },
    { text: "kiểm định với người (Decision Time, KPI Comprehension). Không tuyên bố vượt bài gốc." },
  ], { x: 0.6, y: 5.6, w: 12.1, h: 1.0, fontSize: 14, paraSpaceAfter: 6 });
  s.addNotes(`Ngoài 3 hạn chế tác giả nêu, khi đọc bài em tự xác định thêm 5 khoảng trống, đánh số L4 đến L8. Slide này nối ba thứ: bài báo thiếu gì, DT149 bổ sung gì, và thực nghiệm nào chứng minh.
L4: bài báo không có KPI hay ngưỡng. Em định nghĩa KPI-1, KPI-2 và khóa ngưỡng trước khi quét; giả thuyết TH1, TH6, TH7 kiểm tra KPI đúng trên 2 file LAB và ${thousands(synTotal)} kết quả tổng hợp.
L7: bài báo không nói cách đưa bằng chứng kỹ thuật lên HĐQT. Em làm Decision Brief và truy vết tới từng dòng XML.
L1: chưa kiểm định. Em mới kiểm định được phần máy; phần người chưa làm.
Các khoảng trống còn lại nằm ngoài phạm vi môn học. (khoảng 45 giây)`);
}

// =====================================================================================
// 5. Mô hình tái hiện, dữ liệu, cách thực hiện
section("Hệ thống");
{
  const s = newSlide("Mô hình tái hiện, dữ liệu và cách thực hiện");
  const top = [["VMware LAB\nKali → Metasploitable 2", "FFFFFF", INK], ["Nmap -sV\nXML + SHA-256", "FFFFFF", INK], ["Parser\nfinding = port mở", "FFFFFF", INK],
    ["Policy đã khóa\nKPI, ngưỡng", LBLUE, BLUE], ["Decision Brief\nrủi ro → O1/O2/O3", LBLUE, BLUE]];
  const w = 2.15, gap = 0.34, y = 1.85, h = 1.0;
  top.forEach(([t, f, l], i) => {
    const x = 0.6 + i * (w + gap);
    boxText(s, x, y, w, h, t, { fill: f, line: l, fontSize: 13 });
    if (i < top.length - 1) arrow(s, x + w, y + h / 2, x + w + gap, y + h / 2);
  });
  [["Scanning", 0.6, 3 * (w + gap) - gap], ["Interpretation", 0.6 + 3 * (w + gap), w], ["Action (chỉ khuyến nghị)", 0.6 + 4 * (w + gap), w]].forEach(([t, x, ww]) =>
    txt(s, t, { x, y: 1.4, w: ww, h: 0.35, fontSize: 14, bold: true, color: BLUE, align: "center" }));
  txt(s, "Đầu ra: dashboard A (kỹ thuật) / B (+ KPI, rủi ro) / C (+ khuyến nghị, truy vết). SQL Server thật chỉ đọc, vẫn lưu policy 1.0 (KPI-1 = 3), chưa đồng bộ, nên dùng nguồn XML.",
    { x: 0.6, y: 3.0, w: 12.1, h: 0.6, fontSize: 13, color: "374151" });
  const hdr = ["Dữ liệu", "Loại", "Kích thước", "Dùng để"].map(t => ({ text: t, options: { bold: true, fill: { color: LBLUE } } }));
  const d2 = Q["dt149_nmap_initial.xml"];
  s.addTable([hdr,
    ["D1 – quét chính thức S03", "LAB thật, " + QO.scan_started_at.slice(0, 10), QO.open + " port mở, 1 máy, 0 trùng", "Kết quả báo cáo, truy vết"],
    ["D2 – quét thử", "LAB thật, cùng ngày, trước khi khóa policy", d2.open + " port mở, 1 máy, 0 trùng", "Kiểm tra trên file khác (không dùng đặt ngưỡng)"],
    ["D3 – tổng hợp", "Sinh bằng seed " + S2.seeds.join("/") + ", có đáp án", S2.E2[0].n + " scan × " + S2.n_runs + " run", "Thử nhánh WITHIN, port closed, trùng, http+ssl"],
    ["D4 – tổng hợp", "Sinh theo kích thước", scale.map(r => r.n).join(" / ") + " port", "Đo chi phí"],
  ], { x: 0.6, y: 3.8, w: 12.1, colW: [2.7, 3.4, 2.8, 3.2], fontSize: 12, color: INK, border: { type: "solid", color: "9CA3AF", pt: 0.75 }, margin: 0.05 });
  txt(s, "Máy ảo LAB không bật ngày 15/12/2026 nên chưa quét thêm được; D3, D4 là dữ liệu tổng hợp, không phải dữ liệu LAB. Không chia train/test vì không huấn luyện mô hình.",
    { x: 0.6, y: 6.2, w: 12.1, h: 0.6, fontSize: 12, color: GREY });
  s.addNotes(`Đây là cách DT149 tái hiện mô hình. Hàng trên: máy Kali trong LAB quét máy Metasploitable 2 bằng Nmap; parser đọc file XML, mỗi port mở là một finding; đó là bước Scanning. Policy đã khóa tính KPI và so ngưỡng, đó là Interpretation. Decision Brief đưa khuyến nghị, đó là Action, nhưng chỉ khuyến nghị.
Về dữ liệu, em có 2 file LAB thật: D1 là lần quét chính thức với ${QO.open} port, D2 là lần quét thử ${d2.open} port, chưa từng dùng để đặt ngưỡng nên dùng được làm dữ liệu kiểm tra. D3 và D4 là dữ liệu tổng hợp có đáp án dựng sẵn, để thử những trường hợp LAB không có, ví dụ không có dịch vụ rủi ro nào.
Máy ảo hôm nay không bật nên em chưa quét thêm được. Database thật em chỉ đọc, nó vẫn ở policy cũ nên demo dùng file XML. (khoảng 50 giây)`);
}

// =====================================================================================
// 6. Công thức KPI, baseline và biến thể
{
  const s = newSlide("Công thức KPI, baseline và biến thể");
  boxText(s, 0.6, 1.4, 6.0, 1.0, "KPI-1 = số dịch vụ mở thuộc {telnet, ftp, rsh, rlogin, rexec}\nNgưỡng: = 0 (khóa trước khi quét)", { fontSize: 14, align: "left" });
  boxText(s, 0.6, 2.6, 6.0, 1.0, "KPI-2 = % dịch vụ mở ngoài {ssh, http, https}\nNgưỡng: HĐQT chưa chốt, chỉ tham khảo", { fontSize: 14, align: "left" });
  boxText(s, 0.6, 3.8, 6.0, 1.0, "R-S03 VƯỢT nếu KPI-1 > 0 → khuyến nghị O2 (khắc phục), O3 tạm chấp nhận\nKPI-1 = 0 → O1 (giữ nguyên)", { fill: LBLUE, line: BLUE, fontSize: 14, align: "left" });
  const hdr = ["Policy", "Khác nhau ở đâu", "Vai trò", "KPI-1 D1", "KPI-1 D2"].map(t => ({ text: t, options: { bold: true, fill: { color: LBLUE } } }));
  const k1 = (ds, l) => E1[ds].policies[l].pipeline["KPI-1"];
  s.addTable([hdr,
    ["1.0", "So khớp nguyên văn tên Nmap", "Đối chứng", String(k1("D1", "1.0")), String(k1("D2", "1.0"))],
    [{ text: "1.2", options: { bold: true } }, "Chuẩn hóa exec/login/shell → rexec/rlogin/rsh; http+ssl → https", { text: "Báo cáo", options: { bold: true } }, String(k1("D1", POL3[1])), String(k1("D2", POL3[1]))],
    ["1.3", "1.2 + bindshell (1524)", "Độ nhạy", String(k1("D1", POL3[2])), String(k1("D2", POL3[2]))],
  ], { x: 6.9, y: 1.4, w: 5.8, colW: [0.8, 2.6, 1.0, 0.7, 0.7], fontSize: 12, color: INK, border: { type: "solid", color: "9CA3AF", pt: 0.75 }, margin: 0.05 });
  txt(s, "Danh mục dịch vụ và ngưỡng giữ nguyên giữa các policy. Khác biệt 3 → 6 → 7 do cách đọc tên dịch vụ, không phải \"độ chính xác cao hơn\".",
    { x: 6.9, y: 3.85, w: 5.8, h: 0.9, fontSize: 13 });
  txt(s, "Độ tin cậy dữ liệu", { x: 0.6, y: 5.05, w: 6, h: 0.4, fontSize: 16, bold: true });
  txt(s, "Port " + lowConf.map(x => x.port + " (" + x.service + ")").join(", ") + " chỉ được Nmap đoán theo số port (method=" + lowConf[0].method + ", conf " + lowConf[0].conf +
    "). Nếu bỏ nó, KPI-1 = " + kpi1NoLow + ", khuyến nghị vẫn O2. Dashboard đánh dấu finding độ tin cậy thấp.", { x: 0.6, y: 5.5, w: 12.1, h: 0.9, fontSize: 14 });
  s.addNotes(`Đây là công thức. KPI-1 đếm số dịch vụ mở thuộc nhóm rủi ro cao, ngưỡng bằng 0, khóa trước khi quét. KPI-2 là phần trăm dịch vụ ngoài danh mục cho phép, chưa có ngưỡng. Nếu KPI-1 lớn hơn 0 thì rủi ro vượt mức và hệ thống khuyến nghị O2; nếu bằng 0 thì O1.
Baseline báo cáo là policy 1.2. Policy 1.0 là đối chứng: cùng danh mục nhưng so tên nguyên văn, nên không nhận ra exec, login, shell. Policy 1.3 thêm bindshell để xem độ nhạy. Trên D1 và D2, KPI-1 lần lượt là ${k1("D1", "1.0")}, ${k1("D1", POL3[1])} và ${k1("D1", POL3[2])}.
Em nhấn mạnh: khác biệt này là do định nghĩa, em không gọi 1.2 là chính xác hơn.
Một điểm em tự phát hiện: port 513 chỉ được Nmap đoán theo số port, độ tin cậy 3 trên 10. Nếu bỏ nó, KPI-1 bằng ${kpi1NoLow}, khuyến nghị không đổi. (khoảng 50 giây)`);
}

// =====================================================================================
// 7. Thiết kế thực nghiệm
section("Thực nghiệm");
{
  const s = newSlide("Thiết kế thực nghiệm: tiêu chí khóa trước, hai vòng, có đối chứng");
  const hdr = ["", "Câu hỏi", "Dữ liệu", "Đối chứng", "Tiêu chí đạt"].map(t => ({ text: t, options: { bold: true, fill: { color: LBLUE } } }));
  s.addTable([hdr,
    ["TH1–2", "KPI đúng, kết quả ổn định", "D1 × 5 run", "Đếm lại bằng ElementTree", "100% khớp, 1 digest/policy"],
    ["TH3", "Truy vết, rò rỉ giữa A/B/C", "D1", "Dòng XML + SHA; nội dung render", "100%; A < B < C, C = 4/4"],
    ["TH4", "Phát hiện lỗi tiêm", "D1", "8 loại lỗi F1–F8", "8/8 mỗi run"],
    ["TH5", "Chi phí", "D1", "—", "< 1 s, < 50 MiB"],
    ["TH6", "Đúng trên file LAB khác", "D1, D2", "File .gnmap do Nmap ghi riêng", "100% khớp"],
    ["TH7", "Đúng trên dữ liệu khác S03", "D3 × 3 seed", "Bảng nhãn viết tay trong giao thức", "100% khớp"],
    ["TH8", "Sửa file ngẫu nhiên", "Bản sao D1", "SHA đã lưu + official_sha256.txt", "100% bị phát hiện"],
    ["TH9", "Chi phí theo kích thước", "D4", "—", "1000 port < 1 s"],
    ["LV1–4", "Trạng thái LAB còn như D1 không", "VM thật, 18/12", "TCP connect + banner, không Nmap", "Đúng MAC, port còn mở, O2"],
  ], { x: 0.6, y: 1.35, w: 12.1, colW: [0.9, 3.0, 1.7, 3.5, 3.0], fontSize: 12, color: INK, border: { type: "solid", color: "9CA3AF", pt: 0.75 }, margin: 0.05, rowH: 0.36 });
  txt(s, [
    { text: "Quy trình: ", options: { bold: true } },
    { text: "giao thức v1 (SHA " + LOCK.protocol_sha256.slice(0, 8) + "…) và v2 (SHA " + LOCK2.protocol_sha256.slice(0, 8) + "…) khóa trước khi chạy; script từ chối chạy nếu bị sửa. Mỗi run là một tiến trình Python riêng; lưu config, log, kết quả thô. Baseline 1.2, đối chứng 1.0, độ nhạy 1.3, cùng dữ liệu và quy trình.", options: { breakLine: true } },
    { text: "Giới hạn của đối chứng: ", options: { bold: true } },
    { text: "bảng nhãn và đếm lại đều viết từ văn bản policy, nên kiểm tra code làm đúng policy, không kiểm tra policy đúng với thực tế. .gnmap cùng lần quét với XML nên kiểm tra parser, không kiểm tra Nmap." },
  ], { x: 0.6, y: 5.15, w: 12.1, h: 1.75, fontSize: 13, paraSpaceAfter: 6 });
  s.addNotes(`Thiết kế thực nghiệm gồm hai vòng, đều là thực nghiệm máy, không có người.
Vòng 1 chạy 5 lần trên file chính thức, kiểm tra KPI đúng, ổn định, truy vết, lỗi tiêm và chi phí, từ TH1 đến TH5.
Vòng 2 đánh giá trên dữ liệu khác: TH6 so với file .gnmap mà Nmap ghi riêng, trên cả hai lần quét LAB. TH7 dùng ${S2.E2[0].n} scan tổng hợp mỗi lần chạy, chấm theo bảng nhãn em viết tay trong giao thức. TH8 sửa file ngẫu nhiên hàng trăm lần. TH9 đo chi phí khi số port tăng.
Tất cả tiêu chí được ghi và khóa bằng SHA-256 trước khi chạy.
Em cũng nói rõ giới hạn: đối chứng của em dựa trên văn bản policy, nên nó chứng minh code làm đúng policy, không chứng minh policy đúng với thực tế. (khoảng 50 giây)`);
}

// =====================================================================================
// 8. Kết quả
{
  const s = newSlide("Kết quả: " + (verdictsPass + v2Pass) + "/" + (nVerdicts + v2N) + " giả thuyết máy đạt; LAB: đợt 1 " + lvPass(LV1) + ", đợt 2 " + lvPass(LV2));
  const cats = [], pipe = [], ref = [];
  ["D1", "D2"].forEach(ds => POL3.forEach(l => { cats.push(ds + " · " + short(l)); pipe.push(E1[ds].policies[l].pipeline["KPI-1"]); ref.push(E1[ds].policies[l].gnmap_oracle["KPI-1"]); }));
  s.addChart(pres.charts.BAR, [{ name: "Pipeline (XML)", labels: cats, values: pipe }, { name: "Đối chứng (.gnmap)", labels: cats, values: ref }], {
    x: 0.6, y: 1.35, w: 5.3, h: 3.2, barDir: "col", barGapWidthPct: 50, chartColors: [BLUE, "9CA3AF"], ...chartStyle(), catAxisLabelFontSize: 10,
    title: "KPI-1 trên 2 lần quét LAB, theo policy", dataLabelPosition: "outEnd", dataLabelFontSize: 10, showLegend: true, legendPos: "b", legendFontSize: 10,
    valAxisMinVal: 0, valAxisMaxVal: 8, valAxisMajorUnit: 2 });
  s.addChart(pres.charts.LINE, [{ name: "Median (ms)", labels: scale.map(r => String(r.n)), values: scale.map(r => Math.round(r.ms)) }], {
    x: 6.0, y: 1.35, w: 3.4, h: 3.2, chartColors: [BLUE], lineDataSymbol: "circle", lineDataSymbolSize: 7, ...chartStyle(), catAxisLabelFontSize: 10,
    title: "Thời gian máy theo số port (ms)", dataLabelPosition: "t", dataLabelFormatCode: "0", dataLabelFontSize: 10, showLegend: false, valAxisLogScaleBase: 10, valAxisLabelFontSize: 10 });
  const hdr = ["Chỉ tiêu", "Kết quả"].map(t => ({ text: t, options: { bold: true, fill: { color: LBLUE } } }));
  s.addTable([hdr,
    ["KPI = đếm lại (v1)", (P[v10].kpi_match_runs + P[base].kpi_match_runs + P[v13].kpi_match_runs) + "/" + 3 * S.n_runs],
    ["XML = .gnmap (D1, D2)", nE1 + "/6"],
    ["Tổng hợp = đáp án", thousands(synAgree) + "/" + thousands(synTotal)],
    ["Trong đó WITHIN → O1", within12.join(", ") + " scan"],
    ["Truy vết KPI-1", P[base].trace_ok + "/" + P[base].trace_total],
    ["Lỗi tiêm F1–F8", nFaults + "/" + nFaults + " × " + S.n_runs + " run"],
    ["Sửa byte / cắt cụt bị bắt", flipDet + "/" + flipN + "; " + truncDet + "/" + truncN],
    ["1000 port", num(sc(1000).ms) + " ms, " + num(sc(1000).mib, 2) + " MiB"],
    ["LAB 18/12: port KPI-1 còn mở", Math.min(...lvOpen) + "/6, " + lvRec + " × " + LV2.n_runs],
    ["LAB: xác minh bằng banner", Math.min(...lvVerified) + "/6 (" + LV2.per_run[0].kpi1_verified_ports.join(", ") + ")"],
  ], { x: 9.6, y: 1.35, w: 3.1, colW: [1.7, 1.4], fontSize: 11, color: INK, border: { type: "solid", color: "9CA3AF", pt: 0.75 }, margin: 0.04 });
  boxText(s, 0.6, 4.9, 6.0, 1.6, "Ý nghĩa: hệ thống tính đúng theo policy trên file khác và dữ liệu khác S03, kể cả nhánh WITHIN chưa có trong LAB. Có " + flipSilent +
    " lần sửa byte làm đổi KPI mà file vẫn đọc được; chỉ kiểm tra SHA mới bắt được. Đổi policy chỉ đổi quyết định ở " + diff10.slice(0, -1).join(", ") + " và " + diff10.slice(-1) + " trên " + S2.E2[0].n + " scan tổng hợp (1.0 so với 1.2).",
    { fill: LBLUE, line: BLUE, fontSize: 13, align: "left" });
  boxText(s, 6.9, 4.9, 5.8, 1.6, "Giới hạn: thời gian tăng nhanh hơn tuyến tính (" + thousands(sc(5000).n) + " port mất " + num(sc(5000).ms / 1000, 1) +
    " s). CHƯA ĐO Decision Time, KPI Comprehension, Traceability của người; thời gian ở đây là thời gian máy.", { fontSize: 13, align: "left" });
  s.addNotes(`Kết quả: ${verdictsPass + v2Pass} trên ${nVerdicts + v2N} giả thuyết kỹ thuật đạt.
Biểu đồ trái: trên cả hai lần quét LAB, KPI-1 của pipeline trùng với số tính từ file .gnmap ở cả 3 policy.
Bảng bên phải: trên dữ liệu tổng hợp, ${thousands(synAgree)} trên ${thousands(synTotal)} kết quả khớp đáp án, trong đó có ${within12.join(", ")} scan ở trạng thái trong ngưỡng, nhánh này chưa từng có trong LAB. Truy vết ${P[base].trace_ok} trên ${P[base].trace_total}; mọi lần sửa byte và cắt cụt đều bị phát hiện.
Một kết quả đáng chú ý: có ${flipSilent} lần sửa một byte làm KPI thay đổi mà file vẫn đọc được bình thường; nếu không kiểm tra SHA thì sẽ không ai biết. Ngoài ra, đổi policy chỉ làm đổi quyết định ở số ít scan, cụ thể ${diff10.join(", ")} trên ${S2.E2[0].n}.
Giới hạn: biểu đồ giữa cho thấy thời gian tăng nhanh hơn tuyến tính, ${thousands(sc(5000).n)} port mất khoảng ${num(sc(5000).ms / 1000, 1)} giây. Ngày 18/12 em kiểm tra lại máy ảo thật mà không dùng Nmap: đợt đầu quét lúc máy đang khởi động nên ra kết luận sai O1, em giữ nguyên kết quả đó; đợt sau chờ máy ổn định thì ${Math.min(...lvOpen)} trên 6 port của KPI-1 vẫn mở và khuyến nghị vẫn ${lvRec}, nhưng chỉ ${Math.min(...lvVerified)} dịch vụ xác minh được bằng byte của chính nó. Và một lần nữa: các chỉ số của người chưa đo. (khoảng 75 giây)`);
}

// =====================================================================================
// 9. Đóng góp, hạn chế, kết luận
section("Kết thúc");
{
  const s = newSlide("Đóng góp, hạn chế và kết luận");
  const col = (x, title, items, fill, line) => {
    box(s, x, 1.45, 3.85, 3.9, { fill, line });
    txt(s, title, { x: x + 0.2, y: 1.6, w: 3.45, h: 0.4, fontSize: 17, bold: true });
    txt(s, bullets(items), { x: x + 0.2, y: 2.1, w: 3.45, h: 3.15, fontSize: 14 });
  };
  col(0.6, "Đóng góp", [
    "Vận hành hóa ô Routine của khung: file quét → KPI → khuyến nghị",
    "KPI, ngưỡng khóa trước; truy vết tới dòng XML + SHA-256",
    "Thực nghiệm kỹ thuật 2 vòng, có dữ liệu thứ hai, đối chứng ngoài parser, dữ liệu có đáp án",
    "App thực nghiệm với người đã khóa đáp án, sẵn sàng chạy",
  ], LBLUE, BLUE);
  col(4.725, "Hạn chế", [
    "Chưa có người tham gia",
    "LAB: quét lúc VM khởi động cho O1 sai; chưa tạo được trạng thái trong ngưỡng",
    "1 máy mục tiêu, 2 lần quét cùng ngày; chỉ giai đoạn Routine",
    "Danh mục dịch vụ do nhóm chọn; đối chứng dựa trên văn bản policy",
    "Ngưỡng KPI-2 và mức chịu đựng chưa chốt; DB thật chưa đồng bộ",
  ], "FFFFFF", INK);
  col(8.85, "Kết luận", [
    "MT1 đạt cho S03; MT2 đạt ở mức kỹ thuật",
    "Không tuyên bố vượt bài gốc: bài gốc không có số liệu để so",
    "Tiếp theo: chạy buổi thực nghiệm có người; quét thêm kịch bản S01, S02, S04",
  ], "FFFFFF", INK);
  txt(s, "Kết quả: experiments/tech_eval/runs/" + RUN + "/ · experiments/tech_eval2/runs/" + RUN2 + "/ · Mô tả: docs/final/07, 08, 09", { x: 0.6, y: 5.6, w: 12.1, h: 0.4, fontSize: 12, color: GREY });
  s.addNotes(`Tóm lại. Đóng góp chính của em là biến ô Routine của khung thành một quy trình chạy được: từ file quét ra KPI và khuyến nghị, mỗi con số truy được về file gốc, cùng một bộ thực nghiệm kỹ thuật có tiêu chí khóa trước và có đánh giá trên dữ liệu khác.
Hạn chế lớn nhất là chưa có người tham gia; dữ liệu LAB chỉ có một máy và hai lần quét; danh mục dịch vụ do nhóm chọn, và đối chứng dựa trên chính văn bản policy.
Kết luận: mục tiêu 1 đạt cho kịch bản S03, mục tiêu 2 đạt ở mức kỹ thuật. Em không tuyên bố vượt bài gốc. Bước tiếp theo là chạy buổi thực nghiệm có người và thu dữ liệu cho các kịch bản còn lại. (khoảng 40 giây)`);
}

// =====================================================================================
// 10. Tài liệu tham khảo
{
  const s = newSlide("Tài liệu tham khảo (DOI đã kiểm tra trên Crossref và doi.org)");
  const order = ["10.1093/cybsec/tyaf021", "10.2307/256522", "10.2307/259138", "10.1016/j.cose.2009.04.006", "10.6028/NIST.IR.8286",
    "10.1016/j.ssci.2020.105143", "10.1093/cybsec/tyad015", "10.1093/cybsec/tyae013", "10.6028/NIST.CSWP.29"];
  // Crossref gives Thomas 1993 in all caps and Forbes 1999 without the end page; use the paper's reference list for these two
  const FIX = { "10.2307/256522": { title: "Strategic sensemaking and organizational performance: linkages among scanning, interpretation, action, and outcomes" },
    "10.2307/259138": { pages: "489-505" } };
  const ref = d => {
    const r = DOI.find(x => x[0] === d);
    let [doi, year, authors, title, venue, volume, pages, publisher] = r;
    title = ((FIX[d] || {}).title || title).replace(/\.+$/, ""); pages = (FIX[d] || {}).pages || pages;
    const au = authors ? authors.split("; ").join(", ") : "National Institute of Standards and Technology";
    const where = venue ? venue + (volume ? ", " + volume : "") + (pages ? ", " + pages : "") : publisher;
    return { text: au + " (" + year + "). " + title + ". " + where + ". https://doi.org/" + doi };
  };
  txt(s, order.map((d, i) => ({ text: "[" + (i + 1) + "] " + ref(d).text, options: { breakLine: i < order.length - 1, paraSpaceAfter: 5 } })),
    { x: 0.6, y: 1.35, w: 12.1, h: 5.5, fontSize: 13 });
  s.addNotes(`Đây là danh sách tài liệu tham khảo. Tất cả đều là bài báo hoặc báo cáo đã xuất bản chính thức, không có bản preprint. Em kiểm tra từng DOI trên Crossref và đường dẫn doi.org trỏ về trang nhà xuất bản; kết quả lưu ở file docs/final/doi_kiem_tra.csv.
Em xin cảm ơn thầy cô đã lắng nghe, và sẵn sàng nhận câu hỏi. (khoảng 20 giây)`);
}

pres.writeFile({ fileName: OUT }).then(async () => {
  if (process.env.PPTX_SKILL) {
    const { applyTheme } = require(process.env.PPTX_SKILL + "/scripts/apply_theme.js");
    await applyTheme(OUT, THEME);
  }
  console.log("wrote " + OUT + " (" + n + " slides)");
});
