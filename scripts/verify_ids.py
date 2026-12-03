#!/usr/bin/env python3
"""Verify a candidate ID list against arXiv: fetch metadata by id_list and report."""
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote_plus
import xml.etree.ElementTree as ET
import re

ROOT = Path(__file__).resolve().parent.parent
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
API = "https://export.arxiv.org/api/query"


def fetch(ids):
    url = f"{API}?id_list={','.join(ids)}&max_results=100"
    r = subprocess.run(["curl", "-sS", "-m", "60", "--socks5-hostname", "127.0.0.1:1083", url],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr[:200])
    return r.stdout


def main():
    ids = [l.strip() for l in Path(sys.argv[1]).read_text().splitlines() if l.strip() and not l.startswith("#")]
    out = []
    for i in range(0, len(ids), 50):
        chunk = ids[i:i+50]
        root = ET.fromstring(fetch(chunk))
        for e in root.findall("a:entry", NS):
            aid = e.find("a:id", NS).text.strip()
            m = re.search(r"abs/([0-9]{4}\.[0-9]{4,5})v?(\d*)", aid)
            cm = e.find("arxiv:comment", NS)
            out.append({
                "id": m.group(1) if m else aid,
                "title": " ".join(e.find("a:title", NS).text.split()),
                "published": e.find("a:published", NS).text.strip()[:10],
                "comment": " ".join(cm.text.split()) if cm is not None and cm.text else "",
            })
    found = {o["id"] for o in out}
    missing = [x for x in ids if x not in found]
    print(f"requested={len(ids)} found={len(out)} missing={len(missing)}")
    for m in missing:
        print(f"  MISSING {m}")
    for o in out:
        print(f"{o['id']} {o['published']} {o['title'][:90]} | {o['comment'][:60]}")
    Path(ROOT / "data" / "id_check.json").write_text(json.dumps({"found": out, "missing": missing}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
