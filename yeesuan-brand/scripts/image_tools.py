#!/usr/bin/env python3
"""公众号正文图片处理：统一 JPG、宽 1200、≤300KB 左右。

  python image_tools.py round   in.jpg out.jpg            # 照片：圆角
  python image_tools.py frame   in.png out.jpg            # 论文图/截图：浅灰圆角框 + 白色留白
  python image_tools.py grid    a.jpg b.jpg c.jpg d.jpg --out out.jpg   # 2 列拼图（2 张或 4 张）
"""
import argparse
from PIL import Image, ImageDraw

W = 1200


def _rr(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    bg = Image.new("RGB", im.size, "white"); bg.paste(im, (0, 0), m); return bg


def _fit(im, w, h):
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r + 1), int(im.height * r + 1)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def save(im, out):
    q = 90
    while True:
        im.save(out, quality=q)
        import os
        if os.path.getsize(out) <= 300 * 1024 or q <= 70:
            break
        q -= 5


def round_(src, out, r=18):
    im = Image.open(src).convert("RGB"); im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
    save(_rr(im, r), out)


def frame(src, out, pad=28, r=22):
    im = Image.open(src).convert("RGB"); iw = W - 2 * pad
    im = im.resize((iw, int(im.height * iw / im.width)), Image.LANCZOS); H = im.height + 2 * pad
    c = Image.new("RGB", (W + 8, H + 8), "white"); d = ImageDraw.Draw(c)
    d.rounded_rectangle((4, 4, W + 3, H + 3), radius=r, fill="white", outline=(226, 229, 238), width=3)
    c.paste(im, (4 + pad, 4 + pad)); save(c, out)


def grid(srcs, out, g=16):
    cw = (W - g) // 2; ch = int(cw * 2 / 3); rows = (len(srcs) + 1) // 2
    c = Image.new("RGB", (W, rows * ch + (rows - 1) * g), "white")
    for k, s in enumerate(srcs):
        c.paste(_rr(_fit(Image.open(s).convert("RGB"), cw, ch), 18), ((k % 2) * (cw + g), (k // 2) * (ch + g)))
    save(c, out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["round", "frame", "grid"])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.mode == "grid":
        grid(a.files, a.out)
    elif a.mode == "round":
        round_(a.files[0], a.out or a.files[1])
    else:
        frame(a.files[0], a.out or a.files[1])
    print("done")
