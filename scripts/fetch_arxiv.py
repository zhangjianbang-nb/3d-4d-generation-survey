#!/usr/bin/env python3
"""Fetch arXiv metadata for 3D generation + 4D generation survey.

Runs curl through the local SSH socks5 tunnel (127.0.0.1:1083) because direct
HTTPS to export.arxiv.org is blocked on this host.
"""
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

PROXY = "socks5h://127.0.0.1:1083"
API = "https://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom", "arxiv": "http://arxiv.org/schemas/atom"}
OUT = Path(__file__).resolve().parent.parent / "data" / "arxiv_raw.json"

DATE = "submittedDate:[202206010000 TO 202612312359]"
QUERIES = [
    # ---- 3D generation ----
    ('abs:"text-to-3D"', "3d_text"),
    ('abs:"image-to-3D"', "3d_image"),
    ('abs:"3D generation" AND abs:diffusion', "3d_diffusion"),
    ('abs:"score distillation sampling"', "3d_sds"),
    ('abs:"3D Gaussian Splatting" AND abs:generation', "3dgs_gen"),
    ('abs:"3D asset generation" OR abs:"mesh generation"', "3d_asset"),
    ('abs:"large reconstruction model" OR abs:"3D foundation model"', "3d_lrm"),
    ('abs:"multi-view diffusion" AND abs:3D', "3d_mvdiff"),
    ('abs:"3D content generation" OR abs:"generative 3D"', "3d_content"),
    # ---- 4D generation ----
    ('abs:"4D generation" OR abs:"4D content generation"', "4d_gen"),
    ('abs:"text-to-4D" OR abs:"image-to-4D" OR abs:"video-to-4D"', "4d_ti_v"),
    ('abs:"4D Gaussian" OR abs:"dynamic Gaussian splatting"', "4dgs"),
    ('abs:"animatable 3D" OR abs:"animatable Gaussian"', "4d_anim"),
    ('abs:"dynamic 3D generation" OR abs:"4D scene generation"', "4d_scene"),
    ('abs:"4D reconstruction" AND abs:generation', "4d_recon"),
]


def curl_json(url):
    cmd = ["curl", "-sS", "-m", "60", "--socks5-hostname", "127.0.0.1:1083", url]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"curl failed rc={r.returncode}: {r.stderr[:200]}")
    return r.stdout


def parse_atom(xml_text):
    root = ET.fromstring(xml_text)
    total = root.find("{http://a9.com/-/spec/opensearch/1.1/}totalResults")
    total = int(total.text) if total is not None else 0
    entries = []
    for e in root.findall("a:entry", NS):
        aid = e.find("a:id", NS).text.strip()
        m = re.search(r"abs/([0-9]{4}\.[0-9]{4,5})v?(\d*)", aid)
        if not m:
            continue
        arxiv_id = m.group(1)
        title = " ".join(e.find("a:title", NS).text.split())
        abstract = " ".join(e.find("a:summary", NS).text.split())
        published = e.find("a:published", NS).text.strip()
        updated = e.find("a:updated", NS).text.strip()
        authors = [a.find("a:name", NS).text.strip() for a in e.findall("a:author", NS)]
        cats = [c.get("term") for c in e.findall("a:category", NS)]
        comment_el = e.find("arxiv:comment", NS)
        comment = " ".join(comment_el.text.split()) if comment_el is not None and comment_el.text else ""
        journal_el = e.find("arxiv:journal_ref", NS)
        journal = " ".join(journal_el.text.split()) if journal_el is not None and journal_el.text else ""
        doi_el = e.find("arxiv:doi", NS)
        doi = doi_el.text.strip() if doi_el is not None and doi_el.text else ""
        entries.append({
            "id": arxiv_id,
            "title": title,
            "abstract": abstract,
            "published": published,
            "updated": updated,
            "authors": authors,
            "categories": cats,
            "comment": comment,
            "journal_ref": journal,
            "doi": doi,
        })
    return total, entries


def main():
    db = {}
    stats = {}
    for q, tag in QUERIES:
        query = f"({q}) AND {DATE}"
        start = 0
        per_page = 100
        got = 0
        total = None
        while True:
            url = (f"{API}?search_query={subprocess.list2cmdline([query]).replace(' ', '+')}"
                   f"&start={start}&max_results={per_page}&sortBy=submittedDate&sortOrder=descending")
            # list2cmdline quoting is wrong for URL; build manually
            from urllib.parse import quote_plus
            url = (f"{API}?search_query={quote_plus(query)}"
                   f"&start={start}&max_results={per_page}&sortBy=submittedDate&sortOrder=descending")
            try:
                xml_text = curl_json(url)
                total, entries = parse_atom(xml_text)
            except Exception as exc:
                print(f"[{tag}] page start={start} FAILED: {exc}", flush=True)
                break
            for e in entries:
                if e["id"] not in db:
                    e["query_tags"] = [tag]
                    db[e["id"]] = e
                else:
                    db[e["id"]]["query_tags"].append(tag)
            got += len(entries)
            print(f"[{tag}] start={start} got={len(entries)} total={total} accumulated={len(db)}", flush=True)
            start += per_page
            if start >= total or not entries or start >= 300:
                break
            time.sleep(3.0)
        stats[tag] = {"query": q, "total": total, "fetched": got}
        time.sleep(3.0)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"stats": stats, "papers": list(db.values())}, ensure_ascii=False, indent=1))
    print(f"WROTE {OUT} papers={len(db)}")
    for k, v in stats.items():
        print(f"  {k}: total={v['total']} fetched={v['fetched']}")


if __name__ == "__main__":
    main()
