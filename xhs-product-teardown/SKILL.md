---
name: "xhs-product-teardown"
display_name: "小红书产品拆解图文"
display_name_en: "XHS Product Teardown Post"
description: "把一份产品拆解文案 + 一组产品截图素材，批量生成一套小红书图文笔记（7张 1080x1440 PNG：封面+5内页+结尾）和配套的发布文案包（标题/正文/标签/敏感词自查）。当用户说「把产品拆解做成小红书图文」「按拆解模板出图」「做一套小红书笔记」「生成拆解图文」等需求时使用；适用于 AI 产品、App、数字产品的拆解种草笔记。内页使用用户提供的真实产品截图，封面/结尾用产品 logo 和用户头像。"
description_zh: "把一份产品拆解文案 + 一组产品截图素材，批量生成一套小红书图文笔记（7张 1080x1440 PNG：封面+5内页+结尾）和配套的发布文案包（标题/正文/标签/敏感词自查）。当用户说「把产品拆解做成小红书图文」「按拆解模板出图」「做一套小红书笔记」「生成拆解图文」等需求时使用；适用于 AI 产品、App、数字产品的拆解种草笔记。内页使用用户提供的真实产品截图，封面/结尾用产品 logo 和用户头像。"
description_en: "Turn a product teardown write-up plus a set of product screenshots into a ready-to-post Xiaohongshu (RED) image note: 7 uniform 1080x1440 PNGs (cover + 5 inner pages + ending) and a publishing copy pack (titles, body, hashtags, sensitive-word check). Use when the user asks to turn a product teardown into a Xiaohongshu image post; suited for AI products, apps, and digital products. Inner pages use the user's real product screenshots; the cover and ending use the product logo and the user's avatar."
version: "1.0.3"
agent_created: true
---

# 小红书产品拆解图文生成

## 用途

把「产品拆解文案 + 产品截图素材」转化为一套可直接发布的小红书图文笔记：7 张统一版式的 PNG（封面 + 5 内页 + 结尾），外加一份小红书发布文案（标题备选、正文、标签、敏感词自查）。版式经过实战验证，与小红书常见的「AI 产品拆解」博主风格一致。

## 何时使用

- 用户提供了产品拆解文档/数据，要求做成小红书图文笔记
- 用户提供了产品截图素材，要求按拆解模板出图
- 用户说「按上次那套模板做」「生成拆解图文」「做一套小红书笔记」

## 所需输入

**极简模式（默认）**：用户通常只提供 ①拆解产品的链接 + ②素材文件夹，即可完成全套。其余信息按下列默认值自动补全，无需逐项询问：

1. **产品拆解内容**：从用户给的链接抓取（如 stringers.io/appdb 的产品页），提取功能、用户、收费、竞品、结论
2. **产品截图素材**：用户给的本地文件夹，每张截图对应一个内页
3. **产品 logo**：从素材文件夹里找 app 图标（如 `play_ai.seachat.mobile.jpg`）；找不到就用第一张截图裁切
4. **用户头像**：默认用 `assets/默认头像.jpg`（已存用户头像），无需再要
5. **账号信息**：固定为 昵称「程序员端哥」、slogan「专注讲人话的AI知识科普」、CTA「关注端哥，继续用大白话拆AI爆款产品」

仅当链接打不开、素材里没有可用截图、或用户明确要换头像/账号信息时，才询问。

## 工作流程

### 1. 预处理图片

```bash
python3 SKILL_DIR/scripts/prep_assets.py <头像图片> <logo图片> <工作目录>
```

头像默认用 `SKILL_DIR/assets/默认头像.jpg`；logo 从用户素材文件夹找。产出 `avatar_round.png`（圆形透明头像）和 `logo.png`。

### 2. 撰写内容并组装 config.json

按 `references/template-guide.md` 第三节的口吻写 5 个内页文案（第一人称、短句、红字金句、一句话理解），参考 `assets/example_config.json` 的结构生成 config.json，与素材图片放在同一目录。

要点：
- `paras` 中关键句用 `[[...]]` 标记，渲染时转红字
- `nav` 默认五段式，与 `pages` 数量一致
- 封面 tagline 写可核对的具体卖点或反差，不写金额数字（如「一张照片跳热门舞，冲上93国榜单，评分只有3.5」）
- **单图页一律加 `"wide": true`** 让竖版 320×480 截图等比放大；再用 `"shot_h"` 按可用高度给足空间，文字多的页（典型是竞品对比）用 `420`，**不要用 300**。详见 `references/template-guide.md` 第四节的估算方法

### 3. 渲染 7 张 PNG

```bash
python3 SKILL_DIR/scripts/render.py <config.json路径>
```

脚本自动调用系统 Chrome headless 渲染，输出 `page1_封面.png` 到 `page7_结尾.png`（数量随 pages 变化）到 config 的 `output_dir`，未指定时默认 `~/Desktop/小红书素材/MMDD/`。

### 4. 逐张检查

用拼图预览（PIL 把 7 张缩略图拼成一张）逐张检查：文字溢出/截断、截图是否太小或被底部裁切、红字标注、logo 与署名徽章间距。**截图偏小或贴底被裁，就调该页 `shot_h`（先量最后一行文字底部 y，取 `1440 − y − 70`），不要靠调小字号或压素材解决。** 发现问题改 config 或调整 `render.py` 的 CSS 参数后重渲染。**交付前必须检查。**

### 5. 写发布文案

按 `references/template-guide.md` 第五、六节写：标题（5 个备选，推荐 1 个）、正文（栏目标识「每天拆解一个AI产品：<产品名>」起手，340–380 中文字，信息密度优先，一句短金句 + 可套用的判断框架，结尾保留「想看更多拆解，翻翻我主页 👉」）、10 个标签、敏感词自查。存为 `发布文案.md`。

敏感词重点：金额具体数字、「月入/变现/赚钱」财富诱导、「成人/17+」、「关注/私信/微信」导流词、绝对化用语、竞品与合作方品牌名（用功能描述替代）。

### 6. 输出到日期文件夹并交付

所有产物统一放到 `~/Desktop/小红书素材/MMDD/`（如 `1214`），render.py 默认已按此输出 7 张 PNG。把 `发布文案.md` 也写进同一日期文件夹，让用户打开文件夹即当日全部产物。

**不要用 present_files 展示 PNG**（客户端打开图片预览时会在同目录生成 `*.miora` 伴生文件，用户明确不要）。只展示 `发布文案.md`，7 张图的路径在回复里用文字说明即可；自检用的拼图预览放在 `/tmp`，不会污染交付目录。

**输出目录规则**：
- 默认：`~/Desktop/小红书素材/MMDD/`（MMDD 为当天日期，可用 config 的 `date_tag` 覆盖）
- **同一天拆多个产品**：先检查日期文件夹里是否已有上一产品的 7 张图；若有，在日期文件夹下按产品名建子文件夹区分（如 `1215/HarkPro/`、`1215/IFDrama/`），通过 config 的 `output_dir` 指定，切勿直接覆盖已有产物。
- config 里指定 `output_dir` 时以它为准（兼容旧用法）
- 不要在工作区里另建「一键发布包」等目录，统一走桌面日期文件夹

## 重要说明

- **不代用户发布**：小红书发笔记属于公开平台发布，需用户本人操作。自动化浏览器（agent-browser）访问小红书创作者中心会触发风控（安全限制/错误码 300012），且代发需用户明确确认。不要尝试自动建草稿或发布，准备好发布包交由用户自己发即可。
- **先看单张再批量**：用户对视觉风格敏感时，先渲染封面给用户确认，再批量生成内页。
- **图片上的金额**：图片中的具体金额（如「月入15万美元」）也是限流风险点，主动提示用户是否改成安全表述。

## 资源

- `scripts/render.py`：配置驱动的 7 图渲染器（核心）
- `scripts/prep_assets.py`：头像裁圆 + logo 转 PNG
- `references/template-guide.md`：版式参数、内容写法、敏感词表、发布文案结构、完整工作流
- `assets/example_config.json`：config 示例，作为新配置的起点
