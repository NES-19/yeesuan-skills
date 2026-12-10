#!/usr/bin/env python3
"""生成文末关注横幅：易算蓝底 + 灵犀点阵与光环底纹，二维码在右侧。

  python make_footer.py --out out/文末关注模块.jpg
  python make_footer.py --slogan "一站式计算服务平台" --line "5 秒注册 · 15 秒接入超算资源 · 让计算更简单更高效" --out x.jpg
"""
import argparse, pathlib, tempfile, os
from _common import SANS, INTER, LOGO_WHITE, QR, page, render, crop_white


def html(slogan, line, url, qr):
    return f'''<div style="width:382px;font-family:{SANS}">
<div style="position:relative;overflow:hidden;display:flex;align-items:center;padding:14px 16px;border-radius:10px;background:#234CF8">
 <div style="position:absolute;inset:0;background:radial-gradient(circle at 300px 40px, rgba(120,150,255,.55) 0px, rgba(120,150,255,0) 170px)"></div>
 <div style="position:absolute;inset:0;background-image:radial-gradient(circle, rgba(255,255,255,.30) 0.9px, rgba(255,255,255,0) 1.2px);background-size:10px 10px;-webkit-mask-image:radial-gradient(ellipse 230px 140px at 300px 50px,#000 0%,rgba(0,0,0,.4) 55%,transparent 100%)"></div>
 <svg width="382" height="130" viewBox="0 0 382 130" style="position:absolute;left:0;top:0"><g fill="none" stroke="#fff"><circle cx="330" cy="62" r="46" stroke-opacity=".22"/><circle cx="330" cy="62" r="74" stroke-opacity=".14"/><circle cx="330" cy="62" r="106" stroke-opacity=".08"/></g><circle cx="284" cy="20" r="2.2" fill="#fff" fill-opacity=".8"/><circle cx="262" cy="108" r="1.8" fill="#fff" fill-opacity=".6"/></svg>
 <div style="position:relative;flex:1">
  <img src="{LOGO_WHITE}" style="width:62px;display:block">
  <div style="margin-top:7px;font-size:14px;font-weight:700;color:#fff;letter-spacing:.5px">{slogan}</div>
  <div style="margin-top:3px;font-size:11px;line-height:1.5;color:#DCE4FF">{line}</div>
  <div style="margin-top:5px;font-size:10px;color:rgba(255,255,255,.85);font-family:{INTER}">{url}</div>
 </div>
 <div style="position:relative;flex:none;margin-left:12px;text-align:center">
  <img src="{qr}" style="width:64px;height:64px;display:block;border-radius:6px;background:#fff;padding:3px">
  <div style="margin-top:4px;font-size:9px;color:#DCE4FF">长按关注</div>
 </div>
</div></div>'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--slogan", default="一站式计算服务平台")
    ap.add_argument("--line", default="5 秒注册 · 15 秒接入超算资源 · 让计算更简单更高效")
    ap.add_argument("--url", default="www.yeesuan.com")
    ap.add_argument("--qr", default="", help="二维码图片路径（默认 assets/qr-official.png）")
    ap.add_argument("--out", default="文末关注模块.jpg")
    a = ap.parse_args()
    qr = pathlib.Path(a.qr).resolve().as_uri() if a.qr else QR
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.mktemp(suffix=".png")
    render(page(html(a.slogan, a.line, a.url, qr), bg="#fff"), 382, 160, tmp, scale=3)
    crop_white(tmp, a.out); os.unlink(tmp)
    print("已生成：", a.out)


if __name__ == "__main__":
    main()
