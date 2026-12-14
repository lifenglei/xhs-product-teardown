# xhs-product-teardown

一个 WorkBuddy Skill：把「产品拆解文案 + 产品截图素材」批量生成一套小红书图文笔记（7 张 1080×1440 PNG：封面 + 5 内页 + 结尾），并配套生成发布文案包（标题 / 正文 / 标签 / 敏感词自查）。

内页使用用户提供的真实产品截图，封面用产品 logo，结尾用用户头像。版式对齐小红书常见的「AI 产品拆解」博主风格。

## 效果示例

一套 7 张图：

| 页 | 内容 |
|---|---|
| 1 | 封面：产品 logo + 一句话卖点 + 署名徽章 |
| 2–6 | 五段式内页：产品概述 / 解决痛点 / 核心功能 / 竞品对比 / 总结，红字金句 + 一句话理解 + 底部产品截图 |
| 7 | 结尾：点赞收藏关注 + 头像 + CTA 按钮 |

## 安装

将本仓库的 `xhs-product-teardown/` 目录复制到 `~/.workbuddy/skills/` 下即可：

```bash
git clone https://github.com/lifenglei/xhs-product-teardown.git
cp -r xhs-product-teardown/xhs-product-teardown ~/.workbuddy/skills/
```

或在 WorkBuddy 中通过 Skill 安装流程加载。

## 使用

在 WorkBuddy 中说：「把这个产品拆解做成小红书图文」，并提供：

1. 产品拆解内容（文档 / 链接 / 对话）
2. 产品截图素材文件夹
3. 产品 logo、个人头像
4. 账号昵称和 slogan

Skill 会自动完成：图片预处理 → 写内页文案 → 渲染 7 张 PNG → 逐张检查 → 写发布文案 → 打包交付。

## 结构

```
xhs-product-teardown/
├── SKILL.md                        # 触发条件 + 工作流
├── scripts/
│   ├── render.py                   # 核心：配置驱动的 7 图渲染器
│   └── prep_assets.py              # 头像裁圆 + logo 转 PNG
├── references/
│   └── template-guide.md           # 版式参数、文案写法、敏感词表
└── assets/
    └── example_config.json         # config 示例
```

## 渲染依赖

- Python 3 + Pillow（`pip3 install Pillow`，仅预处理用）
- 系统 Google Chrome（macOS: `/Applications/Google Chrome.app/...`）
- 中文字体 PingFang SC / Hiragino Sans GB（macOS 自带）

渲染用 Chrome headless，无需 playwright。

## 说明

本 Skill 只生成图文和文案，不代用户发布——小红书发笔记需本人操作。自动化浏览器访问创作者中心会触发平台风控。

## License

MIT
