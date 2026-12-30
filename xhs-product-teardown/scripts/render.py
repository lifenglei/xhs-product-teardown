#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书产品拆解图文渲染器。

读取一个 JSON 配置，生成封面 + N 个内页 + 结尾的 1080x1440 PNG。
依赖：系统 Chrome（macOS 用 /Applications/Google Chrome.app/...）+ Python PIL（仅做拼图预览，可选）。
渲染用 Chrome headless，无需 playwright。

用法：
    python3 render.py config.json

config.json 结构见 references/template-guide.md，示例见 assets/example_config.json。
"""
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

CHROME_MAC = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# 默认输出根目录：桌面/小红书素材/MMDD（如 1214），打开即当日全部产物
DEFAULT_OUTPUT_ROOT = Path.home() / "Desktop" / "小红书素材"


def find_chrome():
    p = Path(CHROME_MAC)
    if p.exists():
        return str(p)
    for name in ("google-chrome", "chromium", "chromium-browser"):
        from shutil import which
        if which(name):
            return which(name)
    raise RuntimeError("未找到 Chrome，请确认已安装 Google Chrome")


def mark_red(text):
    """把 [[...]] 标记转成红色 span。"""
    import re
    parts = re.split(r"(\[\[.*?\]\])", text)
    out = []
    for part in parts:
        if part.startswith("[[") and part.endswith("]]"):
            out.append('<span class="red">' + part[2:-2] + "</span>")
        elif part:
            out.append(part)
    return "".join(out)


# ---------- 版式 CSS（与验证过的小红书模板一致） ----------
BASE_CSS = """
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1440px; }
  body {
    background:#fff;
    font-family:"PingFang SC","Hiragino Sans GB","STHeiti",sans-serif;
    color:#111;
    -webkit-font-smoothing:antialiased;
    overflow:hidden;
  }
"""

COVER_CSS = BASE_CSS + """
  body { display:flex; flex-direction:column; align-items:center; position:relative; }
  .top { margin-top:150px; text-align:center; font-size:64px; font-weight:400; line-height:1.28; letter-spacing:2px; }
  .name { margin-top:210px; font-size:132px; font-weight:800; letter-spacing:-2px; line-height:1; }
  .tagline { margin-top:56px; font-size:40px; font-weight:400; letter-spacing:1px; }
  .logo { margin-top:26px; width:340px; height:340px; object-fit:cover; border-radius:64px; }
  .tagline { max-width:1000px; text-align:center; }
  .footer { position:absolute; bottom:70px; display:flex; flex-direction:column; align-items:center; gap:26px; }
  .badge { display:flex; align-items:center; gap:18px; border:2px solid #cfcfcf; border-radius:100px; padding:14px 36px 14px 16px; font-size:32px; font-weight:600; }
  .avatar { width:56px; height:56px; border-radius:50%; overflow:hidden; background:#f2c9b8; }
  .avatar img { width:56px; height:56px; object-fit:cover; }
  .slogan { font-size:30px; color:#333; letter-spacing:1px; }
"""

PAGE_CSS = BASE_CSS + """
  body { padding:60px 92px 64px; display:flex; flex-direction:column; }
  .nav { font-size:36px; color:#b0b0b0; text-align:center; white-space:nowrap; letter-spacing:1px; }
  .nav .cur { color:#111; font-weight:700; }
  .nav .sep { color:#d0d0d0; margin:0 14px; }
  h1 { font-size:72px; font-weight:800; margin-top:68px; margin-bottom:40px; letter-spacing:-1px; }
  .body-text { font-size:38px; line-height:1.55; letter-spacing:0.5px; }
  .body-text p { margin-bottom:22px; }
  .red { color:#d8446b; }
  .oneline { margin-top:8px; }
  .oneline b { font-weight:700; }
  .shots { flex:1; margin-top:30px; display:flex; gap:18px; align-items:flex-start; justify-content:center; overflow:hidden; }
  .shots img { height:100%; max-height:392px; width:auto; border-radius:18px; border:1px solid #e8e8e8; }
  .shots img.single { border-radius:20px; }
  .shots.wide { flex:0 0 auto; height:360px; margin-top:14px; }
  .shots.wide img { height:auto; max-height:100%; width:auto; max-width:92%; }
"""

END_CSS = BASE_CSS + """
  body { display:flex; flex-direction:column; align-items:center; position:relative; }
  .cta { margin-top:110px; text-align:center; font-size:120px; font-weight:800; line-height:1.22; letter-spacing:2px; }
  .hl { background:linear-gradient(transparent 62%, #ffe14d 62%); padding:0 8px; }
  .avatar { margin-top:80px; width:400px; height:400px; object-fit:cover; border-radius:50%; border:14px solid #f5d34a; box-shadow:0 0 0 6px #fff, 0 0 0 8px #f5d34a; }
  .nickname { margin-top:38px; font-size:52px; font-weight:800; }
  .slogan { margin-top:18px; font-size:30px; color:#9a9a9a; letter-spacing:1px; }
  .follow { margin-top:56px; background:#111; color:#fff; border-radius:100px; padding:34px 72px; font-size:36px; font-weight:600; letter-spacing:1px; white-space:nowrap; }
  .endline { position:absolute; bottom:110px; font-size:32px; color:#666; letter-spacing:2px; }
"""


def write_html(path: Path, css: str, body: str):
    path.write_text(
        '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8">\n'
        f"<style>{css}</style>\n</head>\n<body>\n{body}\n</body>\n</html>\n",
        encoding="utf-8",
    )


def render_png(html_path: Path, png_path: Path, chrome: str):
    cmd = [
        chrome, "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
        f"--screenshot={png_path}", "--window-size=1080,1440", html_path.as_uri(),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not png_path.exists():
        raise RuntimeError(f"渲染失败 {html_path.name}: {r.stderr[-500:]}")


def build_cover(work: Path, c: dict):
    top = c.get("cover_top", "每天拆解<br>一个AI产品")
    logo = c["logo"]
    avatar = c["avatar"]
    body = f'''  <div class="top">{top}</div>
  <div class="name">{c["product"]}</div>
  <div class="tagline">{c["tagline"]}</div>
  <img class="logo" src="{logo}">
  <div class="footer">
    <div class="badge">
      <span class="avatar"><img src="{avatar}"></span>
      <span>{c["nickname"]}</span>
    </div>
    <div class="slogan">{c["slogan"]}</div>
  </div>'''
    write_html(work / "_cover.html", COVER_CSS, body)


def build_page(work: Path, idx: int, pg: dict, nav: list):
    nav_parts = []
    for i, name in enumerate(nav):
        if i:
            nav_parts.append('<span class="sep">|</span>')
        nav_parts.append(f'<span class="cur">{name}</span>' if i == idx else name)
    paras = "".join(f"<p>{mark_red(p)}</p>" for p in pg["paras"])
    paras += f'<p class="oneline"><b>一句话理解：</b>{mark_red(pg["summary"])}</p>'
    single = ' class="single"' if len(pg["images"]) == 1 else ""
    imgs = "".join(f'<img{single} src="{im}">' for im in pg["images"])
    # 可选：单页自定义截图最大高度（竖版素材偏小时可放大）
    style = ""
    if pg.get("shot_h"):
        if pg.get("wide"):
            style = f'<style>.shots.wide {{ height:{int(pg["shot_h"])}px; }}</style>'
        else:
            style = f'<style>.shots img {{ max-height:{int(pg["shot_h"])}px; }}</style>'
    # 可选：wide=true 时截图按宽度铺（竖版素材放大用）
    wide = ' wide' if pg.get("wide") else ""
    body = f'''  <div class="nav">{"".join(nav_parts)}</div>
  <h1>{pg["title"]}</h1>
  <div class="body-text">{paras}</div>
  <div class="shots{wide}">{imgs}</div>{style}'''
    write_html(work / f"_page{idx+1}.html", PAGE_CSS, body)


def build_end(work: Path, c: dict):
    body = f'''  <div class="cta"><span class="hl">点赞</span> · 收藏<br>+ 关注</div>
  <img class="avatar" src="{c["avatar_round"]}">
  <div class="nickname">{c["nickname"]}</div>
  <div class="slogan">{c["slogan"]}</div>
  <div class="follow">{c["cta_text"]}</div>
  <div class="endline">{c.get("endline", "感谢看到这里，下期再见！")}</div>'''
    write_html(work / "_end.html", END_CSS, body)


def main():
    if len(sys.argv) < 2:
        print("用法: python3 render.py config.json")
        sys.exit(1)
    cfg_path = Path(sys.argv[1]).resolve()
    c = json.loads(cfg_path.read_text(encoding="utf-8"))
    work = cfg_path.parent

    # 输出目录优先级：config.output_dir > 桌面/小红书素材/MMDD（默认，按日期分文件夹）
    if c.get("output_dir"):
        out = Path(c["output_dir"])
        out = out if out.is_absolute() else (work / out)
    else:
        day_tag = c.get("date_tag", date.today().strftime("%m%d"))
        out = DEFAULT_OUTPUT_ROOT / day_tag
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=True)

    # 素材路径统一相对配置文件目录解析为绝对路径，避免 HTML 路径问题
    def abs_(p):
        p = Path(p)
        return str(p if p.is_absolute() else (work / p).resolve())

    for key in ("logo", "avatar", "avatar_round"):
        c[key] = abs_(c[key])
    for pg in c["pages"]:
        pg["images"] = [abs_(im) for im in pg["images"]]

    chrome = find_chrome()
    build_cover(work, c)
    render_png(work / "_cover.html", out / "page1_封面.png", chrome)

    nav = c.get("nav", ["产品概述", "解决痛点", "核心功能", "竞品对比", "总结"])
    for i, pg in enumerate(c["pages"]):
        build_page(work, i, pg, nav)
        render_png(work / f"_page{i+1}.html", out / f"page{i+2}.png", chrome)

    build_end(work, c)
    render_png(work / "_end.html", out / f"page{len(c['pages'])+2}_结尾.png", chrome)

    # 清理临时 HTML
    for f in work.glob("_*.html"):
        f.unlink()
    print(f"完成：共 {len(c['pages'])+2} 张图，输出到 {out}")


if __name__ == "__main__":
    main()
