#!/usr/bin/env python3
"""Filter + heuristic score the raw arXiv dump for the 3D/4D generation survey."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "arxiv_raw.json"
OUT = ROOT / "data" / "candidates.json"

# Landmark titles (case-insensitive substring match) -> force-include, high score.
LANDMARKS_3D = [
    "dreamfusion", "magic3d", "prolificdreamer", "dreamgaussian", "gsgen", "luciddreamer",
    "mvdream", "zero-1-to-3", "one-2-3-45", "instant3d", "large reconstruction model",
    "instantmesh", "triposr", "trellis", "hunyuan3d", "wonder3d", "syncdreamer",
    "gaussiandreamer", "clay", "xcube", "direct3d", "shape-e", "point-e", "meshgpt",
    "meshanything", "lgm", "grm", "sv3d", "cat3d", "reconfusion", "zeronvs",
    "3d gaussian splatting", "sugar", "2d gaussian splatting", "gaussiancube",
    "3dtopia", "craftsman", "text2room", "scenecraft", "citydreamer", "holodeck",
    "layoutgpt", "commonscenes", "atiss", "get3d", "eva3d", "dreamavatar", "dreamwaltz",
    "human gaussian", "gaussianavatar", "splattingavatar", "champ", "magicanimate",
    "animatediff", "animateanyone", "motiondreamer", "midi", "volume diffusion",
    "nerfdiff", "diffusion as shader", "gaussiananything", "meshtron", "hunyuan3d 2.0",
]
LANDMARKS_4D = [
    "4d gaussian splatting", "sc-gs", "4dgen", "animate124", "dream-in-4d", "consistent4d",
    "4d-fy", "diffusion4d", "l4gm", "sv4d", "tc4d", "dg4d", "4real", "hexplane",
    "k-planes", "d-nerf", "nerfies", "dynamic 3d gaussians", "spacetime gaussian",
    "4d-rotor", "gaussian4d", "dreamgaussian4d", "vidu4d", "4d human", "human4dit",
    "animatable gaussians", "exavatar", "avatarbooth", "text2avatar", "4d scene",
    "dynamic 3d generation", "4d content", "4d generation", "4d synthesis",
]
LANDMARKS = LANDMARKS_3D + LANDMARKS_4D

VENUE_RE = re.compile(r"\b(CVPR|ICCV|ECCV|NeurIPS|ICLR|ICML|SIGGRAPH|SIGGRAPH Asia|TPAMI|TOG|3DV|AAAI|IJCV|TMLR)\b", re.I)
GITHUB_RE = re.compile(r"github\.com/[\w\-]+/[\w\-]+", re.I)

# Off-domain exclusions (4D in medical/flow imaging, 3D printing, pure reconstruction-only).
EXCLUDE_RE = re.compile(
    r"\b(4D[- ]flow|4D[- ]CT|4D[- ]MRI|radiotherapy|3D print|3D printing|additive manufactur|"
    r"protein|molecul|crystal|drug|weather|climate|fluid simulation|turbulence|"
    r"SLAM|odometry|pose estimation|LiDAR|autonomous driving|medical image|segmentation)\b", re.I)

RELEVANT_RE = re.compile(
    r"(generat|synthes|text-to-3d|text-to-4d|image-to-3d|image-to-4d|video-to-4d|"
    r"diffusion|score distillation|gaussian splatting|nerf|mesh|asset|avatar)", re.I)


def score(p, tags):
    text = (p["title"] + " " + p["abstract"] + " " + p["comment"]).lower()
    s = 0.0
    if any(lm in text for lm in LANDMARKS):
        s += 6.0
    if VENUE_RE.search(p["comment"]):
        s += 3.0
    if GITHUB_RE.search(p["abstract"] + " " + p["comment"]):
        s += 2.0
    if re.search(r"\b(first|novel|state-of-the-art|sota)\b", text):
        s += 0.8
    if p["published"][:4] >= "2024":
        s += 0.6
    if any(t.startswith("4d") for t in tags):
        s += 0.8
    if len(p["abstract"]) > 900:
        s += 0.3
    # penalize pure reconstruction papers that never mention generation
    if not re.search(r"generat", text):
        s -= 2.0
    return round(s, 2)


def main():
    data = json.loads(RAW.read_text())
    papers = data["papers"]
    kept = []
    dropped_offdomain = 0
    for p in papers:
        text = (p["title"] + " " + p["abstract"]).lower()
        if EXCLUDE_RE.search(text) and not any(lm in text for lm in LANDMARKS):
            dropped_offdomain += 1
            continue
        if not RELEVANT_RE.search(text):
            continue
        s = score(p, p["query_tags"])
        if s < 1.0 and not any(lm in text for lm in LANDMARKS):
            continue
        p["score"] = s
        p["is_landmark"] = any(lm in text for lm in LANDMARKS)
        kept.append(p)
    kept.sort(key=lambda x: (-x["score"], x["published"]), reverse=False)
    kept.sort(key=lambda x: (-x["score"], x["published"]))
    OUT.write_text(json.dumps({"count": len(kept), "papers": kept}, ensure_ascii=False, indent=1))
    print(f"raw={len(papers)} kept={len(kept)} dropped_offdomain={dropped_offdomain}")
    print(f"landmarks_in_kept={sum(1 for p in kept if p['is_landmark'])}")
    for p in kept[:15]:
        print(f"  {p['score']:5.2f} {p['published'][:10]} {p['id']} {p['title'][:80]}")


if __name__ == "__main__":
    main()
