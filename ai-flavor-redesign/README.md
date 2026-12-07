# ai-flavor-redesign

把「带 AI 味」的界面样本改造成有品牌辨识度的设计稿，并交付可逐层编辑的 Ardot 画板与 design.md。

## 目录

```
ai-flavor-redesign/
├── SKILL.md                     入口：何时用、流程、脚本、验收
├── README.md                    本文件
├── references/
│   ├── design-rules.md          色板、形状、层级、字体、画布、组件
│   ├── ardot-import.md          Ardot 导入链路与限制
│   └── selfcheck.md             去 AI 味清单、四项自检、失败模式
└── scripts/
    ├── kit.py                   组件库
    ├── build.py                 逻辑稿分层 SVG + 预览 PNG
    ├── tablet.py                平板画布稿 + Ardot 同步包 + 自检报告
    ├── flatten.py               transform 烘焙，输出可导入 HTML
    ├── upload_all.py            上传 HTML 供 html_to_ardot 使用
    └── export.py                打包交付物
```

## 安装

把整个目录放进 Agent 的 skills 目录，或作为 Skill 包导入。SKILL.md 的 frontmatter 里的 `name` 与目录名一致。

## 使用

对 Agent 说"用 ai-flavor-redesign 改造这份样本"，或直接描述需求，Agent 会按 SKILL.md 的流程执行。

手动跑参考实现：

```bash
cd scripts
python build.py     # boards/*.svg + renders/*.png
python tablet.py    # tablet/*.svg + ardot-sync-v2/ + selfcheck.txt
python export.py    # 单屏 PNG、封面、总览图、SVG zip
```

依赖：Python 3.10+、Pillow、Playwright（本机 Chrome）。

## 换品牌

`scripts/` 是波波英语 v2 的实现。换品牌时改 `kit.py` 的色板与组件默认值，按 `references/design-rules.md` 的结构重新定数值，再跑一遍 `build.py` 验证。

## 参考作品

波波英语 v2（K12 AI 英语学习平板端）：8 屏 2388 × 1668 + 封面 2700 × 1800，全部为可逐层编辑的矢量与原生文本。

Ardot：https://ardot.tencent.com/file/754069277178438 → 页面「波波英语 v2 · 参赛稿」

## 声明

本 Skill 与参考作品为原创，字体使用开源或系统字体，界面中的品牌角色、插画、图标均为本次设计绘制，不含第三方素材，无版权与肖像权风险。
