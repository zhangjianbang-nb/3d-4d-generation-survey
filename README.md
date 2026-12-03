# 3D 与 4D 生成算法全景 · 深度调研报告

**从"搬一个场景"到"生成一个世界"** — 36 篇深度解读 + 130 篇速览 + 72 张论文原文插图，覆盖 text/image-to-3D 与 text/image/video-to-4D 的全部主流监督路线。

在线阅读：<https://zhangjianbang-nb.github.io/3d-4d-generation-survey/>

## 报告内容

| 区块 | 内容 |
|---|---|
| 术语表 | 32 条（SDS / VSD / ISM / SLAT / 4DGS / Spherindrical Harmonics / 4D Rotor / FlexiCubes / Objaverse-4D …） |
| 评级方法 | importance 1–10，综合技术原创性、后续影响力、实验可信度、工程参考价值与开源程度 |
| 深度解读 | 36 篇，按机构权威度分 5 组（美国产业界 7 / 美国学界 5 / 中国产业界 4 / 中国高校 14 / 其他 6） |
| 速览表 | 130 篇，10 个主题配额（3D SDS / 多视图 / 前馈重建 / 原生 3D / 场景 / 4D 表征 / 4D SDS / 4D 视频 / 4D 前馈 / 人体 4D） |
| 领域综述 | 9 节：四条 3D 路线、4D 表征、四条 4D 监督路线、方法对比表、开源落地管线、开放问题、阅读路线、口径 |
| 插图 | 72 张论文原文 Figure（36 篇 × 2），裁剪自 arXiv PDF |

## 四条路线速览

**3D 生成**：① SDS/2D-lifting（DreamFusion → Magic3D → ProlificDreamer → DreamGaussian）② 多视图扩散先验（Zero-1-to-3 → MVDream → SyncDreamer → Wonder3D）③ 前馈大重建（LRM → InstantMesh/TripoSR/LGM/CRM → TRELLIS/Hunyuan3D 2.0/3DTopia-XL/MeshAnything）④ 原生 3D（Shap-E / GVGen / LN3Diff / Direct3D）

**4D 生成**：表征层（HexPlane / 4DGS / 4D-Rotor / SC-GS）之上有四条监督路线——① SDS + 多先验（DreamGaussian4D / Animate124 / Consistent4D / 4D-fy / TC4D）② 多视图视频扩散（4Diffusion / Diffusion4D / SV4D / 4Real / CAT4D）③ 前馈 4D（L4GM / 4DNeX / GVF Diffusion）④ 原生 4D（SS4D / TESLA）

## 仓库结构

```
index.html                        网页版报告（GitHub Pages 入口）
REPORT_3D4D_standalone.html       单文件版（72 张插图内嵌为 data URI，离线可开，46MB）
REPORT_3D4D.pdf                   54 页正式 PDF（40MB）
figures/                          72 张论文插图 + manifest.json
notes/deep_notes.json             36 篇结构化笔记
data/quick_final.json             130 篇速览（venue + 中文一句话）
data/glossary.json                32 条术语
data/survey_body.html             领域综述正文
scripts/                          检索、筛选、裁剪、生成、验收脚本
```

## 口径与声明

- 检索范围 arXiv 2022-06 至 2026-12，15 组查询去重 3810 篇；36 篇深读为人工精选，130 篇速览按主题配额抽取。
- 所有速度、数据规模等数字均为**论文作者报告**，未经独立复现；不同工作的硬件与设置不可直接横向比较。
- 2026 年条目多为预印本或刚接收，独立复现与横向对比尚不充分。
- venue 以 arXiv 元数据、OpenReview 与论文项目页为准（2026-12-03 核验）；未能核验的条目标为"预印本"。
- 插图为论文原文裁剪，版权归原论文作者，引用请回源 arXiv。

## 复现

```bash
python3 scripts/build_report.py   # 生成 REPORT_3D4D.html
python3 scripts/build_site.py     # 生成 index.html（网页入口）
python3 scripts/verify_report.py  # 21 项断言
```

依赖：Python 3 + PyMuPDF + Pillow + numpy（裁剪与验收）；chromium headless（HTML → PDF）。
