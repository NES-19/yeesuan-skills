#!/usr/bin/env python3
"""生成公众号头条封面（900×383）+ 转发方图（383×383），并横向拼成一张。

示例：
  python make_covers.py --column case --title "轮胎屑正在|加速雪山消融" \
      --sub "用户研究登上 Nature Climate Change" --square "易算|案例" --out out/轮胎屑
  python make_covers.py --column event --tag "易算技术沙龙｜北京站" \
      --title "MATS 软件培训会|招募启动" --sub "11.29｜北京科技大学" --square "易算|资讯" --out out/mats

输出：<out>-头条封面.png、<out>-转发方图.png、<out>-封面+转发图.png（均为 2 倍图）
"""
import argparse, json, pathlib, html
from PIL import Image
from _common import COLUMNS, SANS, INTER, LOGO_WHITE, page, render, ROOT

MOTIFS = json.loads((pathlib.Path(__file__).parent / "motifs.json").read_text(encoding="utf-8"))


def headline(col, tag, en, title_lines, sub, weight, badge=""):
    name, en0, acc, rgb, *_ = COLUMNS[col]
    tag = tag or name
    en = en or en0
    title = "<br>".join(title_lines)
    motif = MOTIFS["head"][col]["motif"].replace(">2048<", ">" + html.escape(badge) + "<")
    return f'''<div style="width:900px;height:383px;position:relative;overflow:hidden;background:#0B1435;font-family:{SANS};color:#FFFFFF">
  <div style="position:absolute;inset:0;background:radial-gradient(circle at 760px 191px, rgba({rgb},0.55) 0px, rgba({rgb},0.18) 150px, rgba({rgb},0) 360px)"></div>
  <div style="position:absolute;inset:0;background-image:radial-gradient(circle, rgba(255,255,255,0.30) 1.1px, rgba(255,255,255,0) 1.4px);background-size:16px 16px;-webkit-mask-image:radial-gradient(ellipse 470px 300px at 760px 191px, #000 0%, rgba(0,0,0,0.5) 55%, transparent 100%)"></div>
  <div style="position:absolute;inset:0;background-image:radial-gradient(circle, rgba(255,255,255,0.16) 1.1px, rgba(255,255,255,0) 1.4px);background-size:16px 16px;-webkit-mask-image:radial-gradient(ellipse 240px 220px at 90px 191px, #000 0%, transparent 100%)"></div>
  <svg width="900" height="383" viewBox="0 0 900 383" style="position:absolute;left:0;top:0">{motif}</svg>
  <div style="position:absolute;inset:0;background:radial-gradient(ellipse 250px 190px at 450px 186px, rgba(11,20,53,0.92) 0%, rgba(11,20,53,0.6) 55%, rgba(11,20,53,0) 100%)"></div>
  <div style="position:absolute;left:258px;top:0;width:384px;height:383px;display:flex;flex-direction:column;align-items:center;text-align:center">
    <div style="margin-top:64px;display:flex;align-items:center;gap:10px">
      <span style="width:8px;height:8px;border-radius:4px;background:{acc};box-shadow:0 0 10px {acc}"></span>
      <span style="font-size:15px;font-weight:700;letter-spacing:2px;white-space:nowrap">{tag}</span>
      <span style="width:1px;height:12px;background:rgba(255,255,255,0.35)"></span>
      <span style="font-family:{INTER};font-size:11px;font-weight:700;letter-spacing:0.28em;color:{acc};white-space:nowrap">{en}</span>
    </div>
    <div style="margin-top:22px;font-size:44px;font-weight:{weight};line-height:1.25;letter-spacing:1.5px;white-space:nowrap">{title}</div>
    <div style="margin-top:14px;font-size:15px;color:#AEB9DA;letter-spacing:1px;white-space:nowrap">{sub}</div>
    <img src="{LOGO_WHITE}" alt="YEESUAN" style="position:absolute;left:157px;top:334px;width:70px;height:auto;opacity:0.9">
  </div>
</div>'''


def square(col, tag, en, lines, big=True, badge=""):
    name, en0, acc, rgb, *_ = COLUMNS[col]
    tag = tag or name
    en = en or en0
    motif = MOTIFS["square"][col].replace(">2048<", ">" + html.escape(badge) + "<")
    if big:
        tstyle = "left:26px;top:162px;font-size:58px;line-height:1.16;letter-spacing:6px"
    else:
        tstyle = "left:28px;top:196px;font-size:32px;line-height:1.32;letter-spacing:1px"
    return f'''<div style="width:383px;height:383px;position:relative;overflow:hidden;background:#0B1435;font-family:{SANS};color:#FFFFFF">
<div style="position:absolute;inset:0;background:radial-gradient(circle at 280px 105px, rgba({rgb},0.5) 0px, rgba({rgb},0.16) 130px, rgba({rgb},0) 300px)"></div>
<div style="position:absolute;inset:0;background-image:radial-gradient(circle, rgba(255,255,255,0.28) 1.1px, rgba(255,255,255,0) 1.4px);background-size:16px 16px;-webkit-mask-image:radial-gradient(ellipse 300px 260px at 280px 105px, #000 0%, rgba(0,0,0,0.45) 55%, transparent 100%)"></div>
<svg width="383" height="383" viewBox="0 0 383 383" style="position:absolute;left:0;top:0">{motif}</svg>
<div style="position:absolute;inset:0;background:radial-gradient(ellipse 230px 170px at 90px 280px, rgba(11,20,53,0.85) 0%, rgba(11,20,53,0) 100%)"></div>
<span style="position:absolute;left:28px;top:34px;width:7px;height:7px;border-radius:4px;background:{acc}"></span>
<span style="position:absolute;left:43px;top:28px;font-size:14px;font-weight:700;letter-spacing:1px;line-height:20px;white-space:nowrap">{tag}</span>
<div style="position:absolute;{tstyle};font-weight:900;white-space:nowrap">{"<br>".join(lines)}</div>
<span style="position:absolute;left:28px;top:316px;font-family:{INTER};font-size:11px;font-weight:700;letter-spacing:3px;color:{acc}">{en}</span>
<img src="{LOGO_WHITE}" style="position:absolute;left:28px;top:347px;width:70px;height:auto">
</div>'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--column", required=True, choices=list(COLUMNS), help="栏目")
    ap.add_argument("--title", required=True, help="主标题，两行用 | 分隔，每行不超过 8 字")
    ap.add_argument("--sub", default="", help="副标题（日期｜地点 / 一句话补充）")
    ap.add_argument("--tag", default="", help="覆盖标签行的栏目名，例如“易算技术沙龙｜北京站”")
    ap.add_argument("--en", default="", help="覆盖英文标签")
    ap.add_argument("--square", default="", help="转发方图文字，两行用 | 分隔，默认大字版，例如“易算|资讯”")
    ap.add_argument("--square-small", action="store_true", help="转发方图用小字版（适合较长的两行标题）")
    ap.add_argument("--badge", default="", help="算力福利栏目主图形大方块里的数字，按本篇内容填，如“2048”“2万”；不填则留空")
    ap.add_argument("--bold", action="store_true", help="主标题加粗（默认常规粗细 400）")
    ap.add_argument("--out", required=True, help="输出前缀，例如 out/轮胎屑")
    a = ap.parse_args()

    out = pathlib.Path(a.out); out.parent.mkdir(parents=True, exist_ok=True)
    lines = [s.strip() for s in a.title.split("|") if s.strip()][:2]
    for s in lines:
        if len(s.replace(" ", "")) > 9:
            print(f"提醒：标题行“{s}”超过 8 字，可能超出安全区。")
    sq_lines = [s.strip() for s in (a.square or a.title).split("|") if s.strip()][:2]
    h = render(page(headline(a.column, a.tag, a.en, lines, a.sub, 900 if a.bold else 400, a.badge)), 900, 383, f"{out}-头条封面.png")
    s = render(page(square(a.column, a.tag, a.en, sq_lines, big=not a.square_small, badge=a.badge)), 383, 383, f"{out}-转发方图.png")
    A, B = Image.open(h).convert("RGB"), Image.open(s).convert("RGB")
    C = Image.new("RGB", (A.width + B.width, A.height)); C.paste(A, (0, 0)); C.paste(B, (A.width, 0))
    C.save(f"{out}-封面+转发图.png")
    print("已生成：", h, s, f"{out}-封面+转发图.png", sep="\n  ")


if __name__ == "__main__":
    main()
