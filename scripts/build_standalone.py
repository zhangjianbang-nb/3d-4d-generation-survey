#!/usr/bin/env python3
"""Build a single-file standalone HTML: all 72 figures embedded as data URIs."""
import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "index.html"
OUT = ROOT / "REPORT_3D4D_standalone.html"
SITE = "https://zhangjianbang-nb.github.io/3d-4d-generation-survey"


def main():
    h = SRC.read_text(encoding="utf-8")
    # full-size links -> online copies (standalone has no figures/ dir)
    h = h.replace('href="figures/', f'href="{SITE}/figures/')
    h = h.replace('href="REPORT_3D4D.pdf"', f'href="{SITE}/REPORT_3D4D.pdf"')

    pngs = sorted((ROOT / "figures").glob("*.png"))
    n = 0
    for p in pngs:
        token = f'src="figures/{p.name}"'
        if token not in h:
            continue
        b64 = base64.b64encode(p.read_bytes()).decode("ascii")
        h = h.replace(token, f'src="data:image/png;base64,{b64}"')
        n += 1
    left = len(re.findall(r'src="figures/', h))
    assert left == 0, f"{left} figure refs not embedded"
    OUT.write_text(h, encoding="utf-8")
    print("embedded", n, "figures; wrote", OUT.name,
          f"{OUT.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    main()
