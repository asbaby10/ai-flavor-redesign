# ai-flavor-redesign

把「带 AI 味」的界面样本改造成有品牌辨识度的设计稿，并交付可逐层编辑的 Ardot 画板与 design.md。

## 内容

| 路径 | 说明 |
| --- | --- |
| `ai-flavor-redesign/SKILL.md` | Skill 入口：何时用、流程、脚本、产物、验收标准 |
| `ai-flavor-redesign/references/design-rules.md` | 色板、形状、层级、字体、画布、组件规则 |
| `ai-flavor-redesign/references/ardot-import.md` | Ardot 导入链路、导入器限制、路径烘焙要点 |
| `ai-flavor-redesign/references/selfcheck.md` | 去 AI 味清单、四项自检、常见失败模式 |
| `ai-flavor-redesign/scripts/` | 组件库与生成、导出、导入脚本 |
| `design.md` | 波波英语 v2 的完整设计说明 |
| `preview/` | 作品封面、8 屏单图、总览 |

## 参考作品

波波英语 v2（K12 AI 英语学习平板端）：8 屏 `2388 × 1668` + 封面 `2700 × 1800`，全部为可逐层编辑的矢量与原生文本。

- Ardot：https://ardot.tencent.com/file/754069277178438 → 页面「波波英语 v2 · 参赛稿」
- 画板：00 封面 / 01 首页 / 02 课程地图 / 03 口语跟读 / 04 口语反馈 / 05 口语完成 / 06 单词答错 / 07 单词答对 / 08 学习报告

## 脚本

```bash
cd ai-flavor-redesign/scripts
python build.py     # boards/*.svg + renders/*.png
python tablet.py    # tablet/*.svg + ardot-sync-v2/ + selfcheck.txt
python export.py    # 单屏 PNG、封面、总览图、SVG zip
```

依赖：Python 3.10+、Pillow、Playwright（调用本机 Chrome 渲染）。

## 安装为 Skill

把 `ai-flavor-redesign/` 整个目录放进 Agent 的 skills 目录，或作为 Skill 包导入。`SKILL.md` 的 `name` 与目录名一致。

## 换品牌

改 `scripts/kit.py` 的色板与组件默认值，按 `references/design-rules.md` 的结构重新定数值，再跑 `build.py` 验证。

## 声明

原创作品。界面中的品牌角色、插画、图标均为本次设计绘制，字体使用开源或系统字体，不含第三方素材，无版权与肖像权风险。
