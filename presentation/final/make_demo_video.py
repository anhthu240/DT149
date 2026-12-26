"""Turn the recorded demo frames into an MP4 with PowerPoint (Windows, PowerPoint installed).

    python presentation/final/record_demo.py        # frames + GIF from the running app
    python presentation/final/make_demo_video.py    # presentation/DT149_demo.mp4

Each frame is a real screenshot of the running dashboard; the video only plays them in order with a caption.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[2]
FRAMES = sorted((ROOT / "presentation" / "final" / "demo_frames").glob("*.png"))
OUT = ROOT / "presentation" / "DT149_demo.mp4"
CAPTIONS = {
    "A": "Mức A: chỉ dữ liệu kỹ thuật (danh sách port từ Nmap)",
    "B": "Mức B: thêm KPI, rủi ro và ngưỡng chấp nhận",
    "C": "Mức C: thêm khuyến nghị, giải thích và truy vết",
    "Rủi": "Rủi ro & KPI: KPI-1 so với ngưỡng đã khóa",
    "Dữ": "Dữ liệu kỹ thuật: finding gốc từ file XML",
    "Khuyến": "Khuyến nghị: O2, O3 tạm chấp nhận, O1 không khuyến nghị",
    "Truy": "Truy vết: phương án → rủi ro → KPI → finding → dòng XML + SHA-256",
}

if __name__ == "__main__":
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)
    blank = prs.slide_layouts[6]
    s = prs.slides.add_slide(blank)
    tb = s.shapes.add_textbox(Emu(600000), Emu(2400000), Emu(11000000), Emu(2000000)).text_frame
    tb.text = "DT149 – Demo dashboard HĐQT (kịch bản S03)"
    tb.paragraphs[0].runs[0].font.size = Pt(36)
    p = tb.add_paragraph()
    p.text = "Ảnh chụp từ app đang chạy, nguồn dữ liệu XML, policy 1.2. Không phải số liệu người dùng."
    p.runs[0].font.size = Pt(18)
    for f in FRAMES:
        s = prs.slides.add_slide(blank)
        s.shapes.add_picture(str(f), 0, 0, width=prs.slide_width)
        key = f.stem.split("_", 1)[1]
        cap = s.shapes.add_textbox(Emu(3600000), Emu(6250000), Emu(8400000), Emu(500000)).text_frame
        cap.text = CAPTIONS.get(key, key)
        cap.paragraphs[0].runs[0].font.size = Pt(18)
        cap.paragraphs[0].runs[0].font.bold = True
    tmp = Path(tempfile.mkdtemp(prefix="dt149_video_")) / "demo.pptx"
    prs.save(tmp)
    ps = f"""
$pp = New-Object -ComObject PowerPoint.Application
$p = $pp.Presentations.Open('{tmp}', $true, $false, $false)
foreach ($s in $p.Slides) {{ $s.SlideShowTransition.AdvanceOnTime = -1; $s.SlideShowTransition.AdvanceTime = 4 }}
$p.CreateVideo('{OUT}', $true, 4, 1080, 24, 85)
while ($p.CreateVideoStatus -eq 1 -or $p.CreateVideoStatus -eq 2) {{ Start-Sleep 2 }}
$st = $p.CreateVideoStatus
$p.Close(); $pp.Quit()
"status $st"
"""
    print(subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.strip())
    tmp.unlink(missing_ok=True)
    tmp.parent.rmdir()
    print(f"→ {OUT} ({OUT.stat().st_size / 1e6:.1f} MB)" if OUT.exists() else "không tạo được video")
