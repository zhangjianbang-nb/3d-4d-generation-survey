#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Build the 3D/4D generation survey report (HTML, then printed to PDF)."""
import html
import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

DEEP = json.load(open(os.path.join(ROOT, "notes/deep_notes.json")))["notes"]
QUICK = json.load(open(os.path.join(ROOT, "data/quick_final.json")))["papers"]
GLOSSARY = json.load(open(os.path.join(ROOT, "data/glossary.json")))
FIGS = json.load(open(os.path.join(ROOT, "figures/manifest.json")))["figures"]
SURVEY = open(os.path.join(ROOT, "data/survey_body.html"), encoding="utf-8").read()

FIG_BY_ID = defaultdict(list)
for f in FIGS:
    FIG_BY_ID[f["id"]].append(f)

TIER = {}
for i in ["2209.14988", "2211.10440", "2311.04400", "2406.10324", "2406.07472",
          "2407.17470", "2507.23785"]:
    TIER[i] = "US_IND"
for i in ["2303.11328", "2301.09632", "2311.17984", "2405.16645", "2306.16928"]:
    TIER[i] = "US_ACA"
for i in ["2308.16512", "2501.12202", "2404.07191", "2403.02151"]:
    TIER[i] = "CN_IND"
for i in ["2305.16213", "2412.01506", "2310.10642", "2412.20720", "2309.16653",
          "2402.03307", "2311.11284", "2311.02848", "2312.02134", "2312.14937",
          "2611.37387", "2512.14284", "2405.20674", "2311.17061"]:
    TIER[i] = "CN_UNI"
for i in ["2403.17920", "2311.14603", "2409.12957", "2406.10163", "2312.17142",
          "2303.11989"]:
    TIER[i] = "OTHER"
assert set(TIER) == {m["id"] for m in DEEP}, (set(TIER) ^ {m["id"] for m in DEEP})

TIER_ORDER = ["US_IND", "US_ACA", "CN_IND", "CN_UNI", "OTHER"]
TIER_NAME = {
    "US_IND": "美国产业界与实验室（Google / NVIDIA / Adobe / Snap / Stability AI / Microsoft Research）",
    "US_ACA": "美国与加拿大高校（Columbia / Michigan / UCSD / Toronto / Vector）",
    "CN_IND": "中国大厂与 AI 公司（字节跳动 / 腾讯 / Tripo AI）",
    "CN_UNI": "中国高校与实验室（清华 / 北大 / 复旦 / 中科大 / 港中大 / 港大 / 港科大 / 北航 / 哈工大 / 上海 AI Lab）",
    "OTHER": "其他国家和地区（新加坡 NTU/NUS、德国 TUM、加拿大 Toronto 等）",
}
TIER_SHORT = {"US_IND": "美国产业界", "US_ACA": "美加高校", "CN_IND": "中国大厂",
              "CN_UNI": "中国高校", "OTHER": "其他机构"}

CAT_NAME = {
    "3d_sds": "SDS/2D-lifting", "3d_mv": "多视图扩散", "3d_ff": "前馈重建",
    "3d_native": "原生 3D", "3d_scene": "场景生成", "4d_repr": "4D 表征",
    "4d_sds": "4D SDS/多先验", "4d_video": "视频→4D", "4d_human": "人体 4D",
    "4d_physics": "物理与运动",
}


def badge(imp):
    if imp >= 9:
        c, lab = "#c62828", "里程碑"
    elif imp >= 8:
        c, lab = "#ef6c00", "重要进展"
    else:
        c, lab = "#455a64", "扎实工作"
    return f'<span class="badge" style="background:{c}">{imp:g}&#9733; {lab}</span>'


def figs_html(pid):
    parts = []
    for f in FIG_BY_ID.get(pid, []):
        rel = "figures/" + f["png"]
        parts.append(
            f'<figure><a href="{rel}" target="_blank"><img loading="lazy" src="{rel}" '
            f'alt="{pid} Figure {f["fig"]}"></a>'
            f'<figcaption>论文原文 Figure {f["fig"]}（第 {f["page"]} 页裁剪）</figcaption></figure>')
    if not parts:
        return ""
    return '<div class="figs">' + "".join(parts) + "</div>"


def deep_card(m, rank):
    i = m["id"]
    tier = TIER[i]
    method = m.get("method") or []
    if isinstance(method, list):
        method = "；".join(method)
    rows = [
        ("problem", "问题"), ("method", "方法/机制"), ("training", "训练"),
        ("data", "数据"), ("results", "核心结果"), ("limitations", "不足"),
        ("related", "关联论文"), ("open_source", "开源"),
    ]
    body = "".join(
        f'<tr><th>{lab}</th><td>{E(str(m.get(k, "")))}</td></tr>'
        for k, lab in rows if m.get(k)
    )
    head = (f'<div class="card-head"><span class="rank">#{rank}</span>{badge(m["importance"])}'
            f'<span class="tier t-{tier}">{TIER_SHORT[tier]}</span>'
            f'<span class="venue">{E(m["venue"])}</span></div>')
    title = (f'<h3><a href="{m["arxiv_url"]}" target="_blank">{E(m["title"])}</a></h3>')
    authors = m.get("authors") or []
    if authors:
        au = ", ".join(authors[:3]) + (" et al." if len(authors) > 3 else "")
    else:
        au = ""
    meta = (f'<div class="meta">{E(au)} · arXiv <a href="{m["arxiv_url"]}" target="_blank">{i}</a> · '
            f'<a href="{m["pdf_url"]}" target="_blank">PDF</a></div>')
    one = f'<p class="one"><b>一句话：</b>{E(m["one_line"])}</p>'
    idea = f'<div class="idea"><b>核心思想：</b>{E(m["core_idea"])}</div>'
    return (f'<article class="card" id="{i}">{head}{title}{meta}{one}{idea}'
            f'{figs_html(i)}<table class="detail">{body}</table></article>')


def quick_row(x):
    return (f'<tr><td class="cat">{CAT_NAME.get(x["_cat"], x["_cat"])}</td>'
            f'<td><a href="https://arxiv.org/abs/{x["id"]}" target="_blank">{E(x["title"][:96])}</a>'
            f'<div class="qid">arXiv {x["id"]}</div></td>'
            f'<td>{x["published"][:7]}<br><span class="qv">{E(x["venue"] or "预印本")}</span></td>'
            f'<td>{E(x["one_line"])}</td></tr>')


CSS = """
body{font-family:"Noto Sans CJK SC","PingFang SC","Microsoft YaHei",sans-serif;
  margin:0;background:#f4f6f8;color:#1f2328;line-height:1.7}
.wrap{max-width:1080px;margin:0 auto;padding:24px 18px 70px}
.cover{background:linear-gradient(150deg,#0b1030 0%,#141b52 38%,#243089 72%,#3f51b5 100%);
  color:#fff;border-radius:16px;padding:58px 52px 40px;margin:0 0 26px;position:relative;
  overflow:hidden;page-break-after:always;break-after:page;min-height:calc(100vh - 120px);
  display:flex;flex-direction:column}
.cover:after{content:"";position:absolute;right:-90px;top:-90px;width:320px;height:320px;
  border-radius:50%;background:rgba(255,255,255,.05)}
.cover .kicker{letter-spacing:.32em;font-size:12.5px;opacity:.72;margin-bottom:22px}
.cover h1{font-size:37px;line-height:1.32;margin:0 0 16px;font-weight:800;letter-spacing:.01em}
.cover .sub{font-size:15.5px;opacity:.9;margin:0 0 26px;line-height:1.85}
.cover .rule{width:70px;height:4px;background:#ffb300;border-radius:2px;margin:0 0 28px}
.cover .stats{display:flex;gap:12px;flex-wrap:wrap;margin-bottom:30px}
.cover .stat{background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.20);
  border-radius:12px;padding:12px 18px;min-width:132px}
.cover .stat b{display:block;font-size:24px;font-weight:800}
.cover .stat span{font-size:11.5px;opacity:.82}
.cover .meta-block{margin-top:auto;font-size:12.5px;opacity:.86;line-height:1.95}
.cover .meta-block b{opacity:1}
.cover .cover-date{position:absolute;top:34px;right:44px;font-size:12.5px;opacity:.72}
.toc{background:#fff;border-radius:12px;padding:16px 22px;margin-bottom:20px;
  box-shadow:0 1px 3px rgba(0,0,0,.07);font-size:13.5px}
.toc a{color:#283593;text-decoration:none;margin-right:14px;white-space:nowrap}
h2.sec{margin:30px 0 12px;padding-left:10px;border-left:5px solid #283593;font-size:20px}
.card{background:#fff;border-radius:12px;padding:20px 24px;margin:16px 0;
  box-shadow:0 1px 3px rgba(0,0,0,.07);page-break-inside:avoid;break-inside:avoid}
.card-head{display:flex;align-items:center;gap:9px;flex-wrap:wrap;margin-bottom:5px}
.rank{font-weight:700;color:#90a4ae}
.badge{color:#fff;border-radius:10px;padding:2px 9px;font-size:11.5px;white-space:nowrap}
.tier{color:#fff;border-radius:10px;padding:2px 9px;font-size:11.5px;white-space:nowrap}
.t-US_IND{background:#1a237e}.t-US_ACA{background:#283593}.t-CN_IND{background:#b71c1c}
.t-CN_UNI{background:#e65100}.t-OTHER{background:#546e7a}
.venue{color:#546e7a;font-size:12.5px}
.card h3{margin:5px 0 3px;font-size:17px;line-height:1.5}
.card h3 a{color:#141b52;text-decoration:none}
.meta{font-size:11.5px;color:#78909c;margin-bottom:7px}
.meta a{color:#3949ab}
.one{background:#fff8e1;border-left:4px solid #ffb300;padding:8px 12px;border-radius:4px;
  font-size:13.5px;margin:9px 0}
.idea{background:#e0f2f1;border-left:4px solid #00695c;padding:9px 12px;border-radius:4px;
  font-size:13.5px;margin:9px 0}
.figs{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0}
.figs figure{margin:0;flex:1 1 46%;max-width:49%}
.figs img{width:100%;border:1px solid #e0e0e0;border-radius:6px;display:block}
.figs figcaption{font-size:10.5px;color:#90a4ae;text-align:center;margin-top:2px}
table.detail{width:100%;border-collapse:collapse;font-size:12.8px;margin-top:6px}
table.detail th{width:74px;text-align:left;color:#fff;background:#3f51b5;padding:6px 8px;
  vertical-align:top;white-space:nowrap}
table.detail td{padding:6px 10px;border-bottom:1px solid #eceff1;word-break:break-word}
h3.grp{margin:24px 0 4px;padding:9px 14px;background:#e8eaf6;border-radius:8px;
  color:#141b52;font-size:16px}
table.lo{width:100%;border-collapse:collapse;font-size:11.8px;background:#fff;
  border-radius:8px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.07)}
table.lo th{background:#283593;color:#fff;padding:7px 8px;text-align:left;font-size:12px}
table.lo td{padding:6px 8px;border-bottom:1px solid #eceff1;vertical-align:top;word-break:break-word}
table.lo tr:hover{background:#eef1fb}
td.cat{color:#455a64;white-space:nowrap;font-size:11px}
.qid{color:#90a4ae;font-size:10.5px}
.qv{color:#607d8b;font-size:10.5px}
.survey{background:#fff;border-radius:12px;padding:24px 30px;box-shadow:0 1px 3px rgba(0,0,0,.07);
  font-size:13.8px}
.survey h2{color:#141b52;border-bottom:1px solid #e8eaf6;padding-bottom:4px;margin-top:26px;font-size:18px}
.survey h3{color:#283593;font-size:15px;margin:18px 0 6px}
.survey pre{background:#1f2430;color:#e8eaf6;padding:13px;border-radius:8px;overflow-x:auto;
  font-size:11.5px;line-height:1.55;white-space:pre-wrap}
.survey table{border-collapse:collapse;width:100%;font-size:12.5px;margin:10px 0}
.survey table th{background:#e8eaf6;padding:6px 8px;text-align:left}
.survey table td{border-bottom:1px solid #eceff1;padding:6px 8px;vertical-align:top}
.survey ol,.survey ul{padding-left:22px}
.rating-note{margin:0 0 8px;font-size:12.8px;color:#455a64;padding:14px 22px}
.endblock{text-align:center;margin-top:44px;padding:26px 20px;background:#fff;border-radius:12px;
  box-shadow:0 1px 3px rgba(0,0,0,.07)}
.endline{font-size:16px;font-weight:700;color:#141b52;letter-spacing:.2em;margin-bottom:6px}
.endnote{font-size:11.8px;color:#78909c;line-height:1.8}
footer{text-align:center;color:#90a4ae;font-size:11.5px;margin-top:34px}
@media print{
  body{background:#fff}
  .wrap{max-width:none;padding:0}
  .cover{height:238mm;min-height:0;border-radius:0;margin:0;padding:40px 46px 26px;overflow:hidden}
  .card,table.lo tr{page-break-inside:avoid;break-inside:avoid}
  h2.sec{page-break-after:avoid}
  table.lo{font-size:10.6px}
  .survey{font-size:12.6px;padding:16px 20px}
  .figs img{max-height:74mm;object-fit:contain;width:auto;max-width:100%}
}
"""


def build():
    n_deep = len(DEEP)
    n_quick = len(QUICK)
    n_fig = len(FIGS)
    years = Counter(m["year"] for m in DEEP)
    cats = Counter(m["category"] for m in DEEP)

    parts = ['<!DOCTYPE html><html lang="zh"><head><meta charset="utf-8">'
             '<meta name="viewport" content="width=device-width,initial-scale=1">'
             '<title>3D 与 4D 生成算法：36 篇深度解读与 130 篇速览</title>'
             f'<style>{CSS}</style></head><body><div class="wrap">']

    parts.append(
        '<section class="cover">'
        '<div class="cover-date">2026 年 12 月 3 日</div>'
        '<div class="kicker">TECHNICAL RESEARCH REPORT</div>'
        '<h1>从"雕一个场景"到"生成一个世界"<br>3D 与 4D 生成算法全景</h1>'
        '<p class="sub">36 篇论文深度解读 · 130 篇速览 · 72 张论文原文插图<br>'
        'SDS / 多视图先验 / 前馈大重建 / 原生 3D ｜ 4D 表征 / 多先验 / 视频扩散 / 前馈 / 原生 4D</p>'
        '<div class="rule"></div>'
        '<div class="stats">'
        f'<div class="stat"><b>3810</b><span>篇 arXiv 论文检索去重</span></div>'
        f'<div class="stat"><b>{n_deep}</b><span>篇深度解读卡（8★ 以上）</span></div>'
        f'<div class="stat"><b>{n_quick}</b><span>篇速览条目</span></div>'
        f'<div class="stat"><b>{n_fig}</b><span>张论文原文插图裁剪</span></div>'
        '</div>'
        '<div class="meta-block">'
        '<b>摘要</b>　本报告覆盖 2022-06 至 2026-12 的 3D 与 4D 生成文献：'
        '3D 侧沿 SDS/2D-lifting、多视图扩散、前馈大重建、原生 3D 四条路线展开；'
        '4D 侧先梳理 HexPlane→4DGS 的表征演进，再比较 SDS/多先验、多视图视频扩散、前馈 4D、原生 4D 四条监督路线。'
        '每篇深度卡给出核心思想、问题、方法、训练、数据、结果、不足与开源状态，并附论文原文插图。'
        '<br><b>排序</b>　机构权威度优先（美国产业界 → 美加高校 → 中国大厂 → 中国高校 → 其他），同档内按重要性排序。'
        '<br><b>口径</b>　importance 为 1-10 综合评分（原创性/影响力/可信度/工程价值/开源），9★=里程碑、8★=重要进展；'
        '速度与规模数字均为论文作者报告，未经独立复现。'
        '</div></section>')

    parts.append('<div class="toc"><b>目录：</b>'
                 '<a href="#glossary">术语表（32 条）</a>'
                 '<a href="#rating">评级方法</a>'
                 '<a href="#deep">深度解读（36 篇）</a>'
                 '<a href="#quick">速览表（130 篇）</a>'
                 '<a href="#s1">领域综述</a>'
                 '<a href="#s8">阅读路线</a></div>')

    parts.append('<h2 class="sec" id="glossary">〇、术语表（32 条核心缩写）</h2>')
    rows = "".join(f'<tr><th>{E(k)}</th><td>{E(v)}</td></tr>' for k, v in GLOSSARY)
    parts.append('<div class="survey"><p>报告正文大量使用领域缩写，首现处已带全称；'
                 '此处集中给出 32 条核心术语的中文解释，按"监督信号—表示—训练—评测"相关度排列。</p>'
                 f'<table class="gloss">{rows}</table></div>')

    parts.append('<div class="survey rating-note" id="rating"><b>评级方法</b>　importance 为 1-10 评分，'
                 '综合五个维度：技术原创性（是否提出新范式/新表示）、后续影响力（被引、复现、后续工作是否沿用）、'
                 '实验可信度（基准权威性与消融完整度）、工程参考价值（能否直接用于资产/引擎管线）、'
                 '开源程度（代码/权重/许可）。9★=里程碑（开创新范式），8★=重要进展（显著 SOTA 或广泛采用），'
                 '7★=扎实工作（可靠增量）。评分为逐篇全文精读后的主观综合判断，仅用于排序；'
                 '同一星级内按机构权威度与发表时间排序。</div>')

    parts.append('<h2 class="sec" id="deep">一、深度解读（36 篇，按机构权威度分组）</h2>')
    rank = 0
    for tier in TIER_ORDER:
        group = [m for m in DEEP if TIER[m["id"]] == tier]
        group.sort(key=lambda m: (-m["importance"], -m["year"]))
        parts.append(f'<h3 class="grp">{TIER_NAME[tier]}（{len(group)} 篇）</h3>')
        for m in group:
            rank += 1
            parts.append(deep_card(m, rank))

    parts.append('<h2 class="sec" id="quick">二、速览表（130 篇，按主题分组）</h2>')
    parts.append('<p style="font-size:12.5px;color:#546e7a">速览表按 10 个主题分组、组内按发表时间倒序；'
                 'venue 取自 arXiv comment/journal_ref（104 篇可解析），其余标注"预印本"。</p>')
    parts.append('<table class="lo"><tr><th>主题</th><th>论文（点击到 arXiv）</th>'
                 '<th>时间 / 出处</th><th>一句话</th></tr>')
    cat_order = ["3d_sds", "3d_mv", "3d_ff", "3d_native", "3d_scene",
                 "4d_repr", "4d_sds", "4d_video", "4d_human", "4d_physics"]
    for c in cat_order:
        group = sorted([x for x in QUICK if x["_cat"] == c],
                       key=lambda x: x["published"], reverse=True)
        for x in group:
            parts.append(quick_row(x))
    parts.append('</table>')

    parts.append('<h2 class="sec" id="s1">三、领域综述</h2>')
    parts.append('<div class="survey">' + SURVEY + '</div>')

    parts.append('<div class="endblock"><div class="endline">— 报告完 —</div>'
                 '<div class="endnote">36 篇精读笔记（notes/deep_notes.json）、130 篇速览（data/quick_final.json）'
                 '与 72 张插图（figures/）可复用；插图为论文原文裁剪，版权归原论文作者，引用请回源 arXiv。'
                 '</div></div>')
    parts.append('<footer>生成于 2026-12-03 · 基于逐篇全文精读 · 检索 3810 篇 / 深读 36 篇 / 速览 130 篇</footer>')
    parts.append('</div></body></html>')

    out = os.path.join(ROOT, "REPORT_3D4D.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    print("written:", out, os.path.getsize(out), "bytes")
    print("deep:", n_deep, "quick:", n_quick, "figs:", n_fig)
    print("years:", dict(sorted(years.items())), "cats:", dict(cats))


if __name__ == "__main__":
    build()
