#!/usr/bin/env python3
"""生成公众号文末的两种品牌图片：口号块、往期推荐卡片。

  python make_ending.py slogan --out out/口号.jpg
  python make_ending.py related --cover 轮胎-头条封面.jpg --title "轮胎屑正在加速雪山消融" \
      --sub "用户研究登上 Nature Climate Change" --out out/往期推荐-轮胎.jpg

口号块：深空蓝底 + 易算蓝灵犀点阵与光环，“YEESUAN / 让计算更简单更高效 / 一站式计算服务平台｜网址”。
往期推荐卡片：整张头条封面 + 标题 + 一行说明 + “阅读全文 →”，浅灰细描边、大圆角、无阴影。
每篇往期文章单独一张图，因为公众号里一张图只能挂一个链接。
"""
import argparse, pathlib, tempfile, os, html as H
from _common import SANS, INTER, page, render, crop_white


def slogan_html(text, line, url):
    return f'''<div style="width:382px;font-family:{SANS}"><div style="position:relative;overflow:hidden;background:#0B1435;border-radius:12px;padding:26px 16px 22px;text-align:center">
<div style="position:absolute;inset:0;background-image:radial-gradient(circle, rgba(91,124,255,.45) 0.9px, rgba(0,0,0,0) 1.3px);background-size:12px 12px;-webkit-mask-image:radial-gradient(ellipse 260px 150px at 320px 30px,#000 0%,rgba(0,0,0,.35) 60%,transparent 100%)"></div>
<div style="position:absolute;inset:0;background:radial-gradient(circle at 330px 20px, rgba(35,76,248,.45) 0px, rgba(35,76,248,0) 150px)"></div>
<svg width="382" height="150" style="position:absolute;left:0;top:0"><g fill="none" stroke="#5B7CFF"><circle cx="350" cy="18" r="34" stroke-opacity=".55"/><circle cx="350" cy="18" r="58" stroke-opacity=".35"/><circle cx="350" cy="18" r="86" stroke-opacity=".18"/></g><circle cx="300" cy="62" r="1.8" fill="#fff" fill-opacity=".7"/><circle cx="40" cy="110" r="1.5" fill="#fff" fill-opacity=".5"/></svg>
<div style="position:relative;display:inline-flex;align-items:center;gap:7px;font-size:11px;letter-spacing:3px;color:#7F9BFF;font-family:{INTER}"><span style="width:7px;height:7px;border-radius:50%;background:#234CF8;box-shadow:0 0 0 3px rgba(91,124,255,.3)"></span>YEESUAN</div>
<div style="position:relative;color:#fff;font-size:21px;letter-spacing:4px;margin:10px 0 8px">{H.escape(text)}</div>
<div style="position:relative;width:30px;height:2px;background:#234CF8;margin:0 auto 10px"></div>
<div style="position:relative;font-size:11px;color:#AEB9DA;letter-spacing:1px">{H.escape(line)}｜<span style="font-family:{INTER}">{H.escape(url)}</span></div>
</div></div>'''


def related_html(cover, title, sub):
    c = pathlib.Path(cover).resolve().as_uri()
    subl = f'<div style="margin-top:4px;font-size:12px;color:#6B7389;line-height:1.6">{H.escape(sub)}</div>' if sub else ""
    return f'''<div style="width:382px;font-family:{SANS};padding:4px 2px 6px">
<div style="border:1px solid #E6EAF2;border-radius:14px;overflow:hidden;background:#fff">
 <img src="{c}" style="display:block;width:100%;aspect-ratio:900/383;object-fit:cover">
 <div style="padding:14px 16px 0">
  <div style="font-size:17px;font-weight:700;color:#1B2233;line-height:1.45;letter-spacing:.5px">{H.escape(title)}</div>{subl}
 </div>
 <div style="margin:14px 16px 0;padding:11px 0 13px;border-top:1px solid #EEF1F6;display:flex;align-items:center;justify-content:space-between">
  <span style="font-size:12px;color:#234CF8;font-weight:700;letter-spacing:1px">阅读全文</span>
  <span style="width:22px;height:22px;border-radius:50%;background:#234CF8;color:#fff;display:flex;align-items:center;justify-content:center;font-size:13px;line-height:1">→</span>
 </div>
</div></div>'''


def _go(h, out, height):
    pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.mktemp(suffix=".png")
    render(page(h, bg="#fff"), 382, height, tmp, scale=3)
    crop_white(tmp, out); os.unlink(tmp)
    return out


def slogan(out, text="让计算更简单更高效", line="一站式计算服务平台", url="www.yeesuan.com"):
    return _go(slogan_html(text, line, url), out, 200)


def related(out, cover, title, sub=""):
    return _go(related_html(cover, title, sub), out, 420)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("kind", choices=["slogan", "related"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--text", default="让计算更简单更高效")
    ap.add_argument("--line", default="一站式计算服务平台")
    ap.add_argument("--url", default="www.yeesuan.com")
    ap.add_argument("--cover", help="往期文章的头条封面（related 必填）")
    ap.add_argument("--title", help="往期文章标题，与正式发布标题一致（related 必填）")
    ap.add_argument("--sub", default="", help="一行说明，可省略")
    a = ap.parse_args()
    if a.kind == "slogan":
        slogan(a.out, a.text, a.line, a.url)
    else:
        if not (a.cover and a.title):
            raise SystemExit("related 需要 --cover 和 --title")
        related(a.out, a.cover, a.title, a.sub)
    print("已生成：", a.out)


if __name__ == "__main__":
    main()
