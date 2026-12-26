"""Crop Table 1 of the original paper (Harel & Carmeli 2025) for the defense deck. Run from the project root:

    python presentation/final/make_figures.py

Needs PyMuPDF (tooling only, not a runtime dependency). Other diagrams are drawn as native PowerPoint shapes
in build_deck.js; charts are native PowerPoint charts built from the tech-eval summary.json.
"""

from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
PDF = ROOT / "docs" / "paper" / "Harel_Carmeli_2025_Cybersecurity_Oversight_Framework.pdf.pdf"
OUT = ROOT / "presentation" / "final" / "assets"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(PDF)
    doc[2].get_pixmap(dpi=220, clip=pymupdf.Rect(56, 46, 565, 214)).save(OUT / "paper_table1.png")  # page 3, Table 1
    # page 5, Table 2 (printed sideways): header + "In Routine" key practice / key inquiry rows, turned upright
    t2 = OUT / "paper_table2_routine.png"
    doc[4].get_pixmap(dpi=220, clip=pymupdf.Rect(55, 52, 224, 742)).save(t2)
    from PIL import Image
    Image.open(t2).rotate(-90, expand=True).save(t2)
    print("ok")
