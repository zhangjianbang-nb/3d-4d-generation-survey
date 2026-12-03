#!/usr/bin/env python3
"""Build the GitHub Pages entry (index.html) from the print report HTML."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "REPORT_3D4D.html"
OUT = ROOT / "index.html"
PDF = "REPORT_3D4D.pdf"

FAVICON = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect width='64' height='64' rx='12' fill='%23141b52'/%3E"
    "%3Ctext x='32' y='42' font-size='26' text-anchor='middle' fill='%23ffb300'"
    " font-family='sans-serif' font-weight='bold'%3E3D%3C/text%3E%3C/svg%3E"
)

PILL = f"""
<style>
#pdf-pill{{position:fixed;right:18px;bottom:18px;z-index:99;display:flex;gap:8px;
  align-items:center;background:#141b52;color:#fff;text-decoration:none;
  padding:10px 16px;border-radius:999px;font-size:13px;font-weight:600;
  box-shadow:0 6px 20px rgba(20,27,82,.35);transition:transform .15s ease}}
#pdf-pill:hover{{transform:translateY(-2px)}}
#pdf-pill small{{font-weight:400;opacity:.75;font-size:11px}}
/* mobile-only layout fixes (screen); print/PDF untouched */
@media screen and (max-width:640px){{
  .wrap{{padding:16px 12px 76px}}
  .cover{{padding:34px 22px 28px;min-height:auto}}
  .cover h1{{font-size:27px}}
  .cover .stat{{min-width:calc(50% - 6px);padding:10px 14px}}
  .cover .cover-date{{position:static;margin:0 0 14px;font-size:11.5px}}
  .cover .kicker{{font-size:10.5px;letter-spacing:.18em;margin-bottom:14px}}
  .tscroll{{overflow-x:auto;-webkit-overflow-scrolling:touch}}
  .tscroll table{{min-width:840px}}
  .survey pre{{max-width:100%}}
  .figs figure{{flex:1 1 100%;max-width:100%}}
  #pdf-pill{{right:12px;bottom:12px;padding:9px 14px;font-size:12px}}
}}
@media print{{#pdf-pill{{display:none}}}}
</style>
<a id="pdf-pill" href="{PDF}" download>下载 PDF <small>54 页 · 40 MB</small></a>
"""

WIDE_TABLES = [
    re.compile(r'(<table class="lo">.*?</table>)', re.S),
    re.compile(r'(<table>.*?</table>)', re.S),
]


def wrap_wide_tables(h: str) -> str:
    for rx in WIDE_TABLES:
        h = rx.sub(lambda m: f'<div class="tscroll">{m.group(1)}</div>', h)
    return h


def main():
    h = SRC.read_text(encoding="utf-8")
    assert "</body>" in h
    h = wrap_wide_tables(h)
    if 'rel="icon"' not in h:
        h = h.replace("</title>", "</title>"
                      f'<link rel="icon" href="{FAVICON}">', 1)
    h = h.replace("</body>", PILL + "</body>", 1)
    OUT.write_text(h, encoding="utf-8")
    print("wrote", OUT.name, len(h), "bytes")


if __name__ == "__main__":
    main()
