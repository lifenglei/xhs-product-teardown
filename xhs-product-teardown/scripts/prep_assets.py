#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片预处理：把头像裁成圆形透明 PNG，把 app 图标转成 PNG。

用法：
    python3 prep_assets.py <头像图片> <logo图片> <输出目录>

输出：
    <输出目录>/avatar_round.png   圆形透明头像（结尾页用）
    <输出目录>/logo.png           PNG 格式 logo（封面用，通常是 app 图标）
"""
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("需要 Pillow：pip3 install Pillow")
    sys.exit(1)


def round_crop(src: Path, dst: Path):
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    side = min(w, h)
    left, top = (w - side) // 2, (h - side) // 2
    im = im.crop((left, top, left + side, top + side))
    mask = Image.new("L", (side, side), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, side - 1, side - 1), fill=255)
    im.putalpha(mask)
    im.save(dst)
    print(f"圆形头像: {dst}")


def to_png(src: Path, dst: Path):
    Image.open(src).convert("RGBA").save(dst)
    print(f"PNG logo: {dst}")


def main():
    if len(sys.argv) < 4:
        print("用法: python3 prep_assets.py <头像图片> <logo图片> <输出目录>")
        sys.exit(1)
    avatar, logo, outdir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    outdir.mkdir(parents=True, exist_ok=True)
    round_crop(avatar, outdir / "avatar_round.png")
    to_png(logo, outdir / "logo.png")


if __name__ == "__main__":
    main()
