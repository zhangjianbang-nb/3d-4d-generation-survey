#!/usr/bin/env python3
"""Programmatic acceptance checks for the 3D/4D survey PDF."""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pymupdf as fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "REPORT_3D4D.pdf"
HTML = ROOT / "REPORT_3D4D.html"
DEEP = json.load(open(ROOT / "notes/deep_notes.json"))["notes"]
QUICK = json.load(open(ROOT / "data/quick_final.json"))["papers"]
FIGS = json.load(open(ROOT / "figures/manifest.json"))["figures"]

fails = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" | " + detail) if detail else ""))
    if not ok:
        fails.append(name)


def main():
    check("pdf exists", PDF.exists(), f"{PDF.stat().st_size/1e6:.1f} MB" if PDF.exists() else "")
    doc = fitz.open(PDF)
    n = doc.page_count
    check("page count >= 30", n >= 30, f"pages={n}")

    # cover is exactly one page: page 2 must start with glossary, not cover leftovers
    p1 = doc[0].get_text()
    p2 = doc[1].get_text()
    check("cover has title", "3D 与 4D 生成算法全景" in p1.replace("\n", ""))
    check("cover has stats", "3810" in p1 and "130" in p1 and "72" in p1)
    check("page2 starts glossary", "术语表" in p2[:200], repr(p2[:60]))

    full = "".join(doc[i].get_text() for i in range(n))
    for kw in ["评级方法", "深度解读", "速览表", "领域综述", "阅读路线", "报告完", "本报告的边界与口径"]:
        check(f"contains {kw}", kw in full)

    # all deep ids present
    miss = [m["id"] for m in DEEP if m["id"] not in full]
    check("all 36 deep ids present", not miss, str(miss[:5]))
    # all quick ids present
    qmiss = [x["id"] for x in QUICK if x["id"] not in full]
    check("all 130 quick ids present", not qmiss, str(qmiss[:5]))
    # figure captions count
    figcap = full.count("论文原文 Figure")
    check("72 figure captions", figcap == len(FIGS), f"found={figcap} expected={len(FIGS)}")

    # embedded images
    imgs = 0
    for i in range(n):
        imgs += len(doc[i].get_images(full=True))
    check("embedded images >= 70", imgs >= 70, f"images={imgs}")

    # text inside page bounds (no clipped overflow)
    oob = []
    for i in range(n):
        pg = doc[i]
        W, H = pg.rect.width, pg.rect.height
        for b in pg.get_text("blocks"):
            x0, y0, x1, y1 = b[:4]
            if x0 < -2 or y0 < -2 or x1 > W + 2 or y1 > H + 2:
                oob.append((i + 1, [round(v) for v in (x0, y0, x1, y1)]))
    check("no text out of page bounds", not oob, str(oob[:5]))

    # blank / near-blank pages (render low dpi)
    blank = []
    tmp = ROOT / "tmp_pages"
    tmp.mkdir(exist_ok=True)
    subprocess.run(["pdftoppm", "-r", "24", "-png", str(PDF), str(tmp / "p")], check=True)
    for f in sorted(tmp.glob("p-*.png")):
        a = np.asarray(Image.open(f).convert("L"))
        ink = (a < 245).mean()
        if ink < 0.004:
            blank.append((f.name, round(float(ink), 4)))
    check("no blank pages", not blank, str(blank[:6]))

    # page-level ink sanity for cover (should be dark) and last page
    first = np.asarray(Image.open(sorted(tmp.glob('p-*.png'))[0]).convert("L"))
    check("cover is visually dense", (first < 200).mean() > 0.3, f"{(first<200).mean():.3f}")

    # HTML checks
    h = HTML.read_text(encoding="utf-8")
    check("html has no unresolved placeholder", "{" not in re.sub(r"<style>.*?</style>", "", h, flags=re.S)[:200000])
    refs = re.findall(r'<img[^>]+src="([^"]+)"', h)
    missing = [r for r in refs if not (ROOT / r).exists()]
    check("html img refs all exist", refs and not missing,
          f"refs={len(refs)} missing={missing[:3]}")

    print("\nFAILS:", len(fails))
    if fails:
        print(fails)
        sys.exit(1)


if __name__ == "__main__":
    main()
