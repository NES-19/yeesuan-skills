#!/usr/bin/env python3
"""把 JSON 文章稿生成为公众号排版网页（带“复制正文”按钮）+ 待上传图片包。

  python build_article.py examples/article.json --out out/文章名

输出：
  out/文章名/index.html              —— 浏览器打开，点“复制正文”，到公众号后台粘贴
  out/文章名/<图X-名称>.jpg          —— 处理好的正文图片（圆角/框线/拼图，≤300KB）
  out/文章名-公众号上传图片.zip       —— 同上图片打包

JSON 结构见 examples/article.json；块类型：
  lead / p / section / stats / steps / bars / callout / box / quote / fig / grid / cite / tags
正文里 **加粗** 会变成栏目色加粗。

文末自动按顺序生成：口号块（slogan，默认开）→ 往期推荐（related，可选）→ 文末关注模块 → 声明小字（tail_note）。
  "slogan": false                          不要口号块
  "related": [{"cover": "images/x.jpg", "title": "正式标题", "sub": "一行说明", "name": "轮胎"}]
  "tail_note": []                          不要声明小字（默认“*广告”“*部分素材及图片来源自网络，侵删”）
"""
import argparse, html, json, pathlib, re, shutil, sys, zipfile
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _common import COLUMNS
import image_tools, make_ending

DEFAULT_NOTE = ["*广告", "*部分素材及图片来源自网络，侵删"]

FONT = "-apple-system,BlinkMacSystemFont,'PingFang SC','Microsoft YaHei',sans-serif"
NUMF = "Helvetica,Arial,sans-serif"
INK = "#1B2233"; GREY = "#8C93A8"


def md(t, acc):
    t = html.escape(t)
    return re.sub(r"\*\*(.+?)\*\*", rf'<strong style="color:{acc}">\1</strong>', t)


def P(t, acc, size=15, mb=24, color=INK):
    return (f'<p style="margin:0 0 {mb}px;font-size:{size}px;line-height:1.8;letter-spacing:1px;'
            f'text-align:justify;color:{color}">{md(t, acc)}</p>')


class Builder:
    def __init__(self, spec, outdir, base):
        self.s = spec; self.out = outdir; self.base = base
        name, en, light, rgb, acc, soft = COLUMNS[spec.get("column", "insight")]
        self.name, self.en, self.acc, self.soft = name, en, acc, soft
        self.names = {}; self.n = 0

    def img(self, b, kind):
        """处理图片并返回占位 div（复制时替换成上传提示）。"""
        self.n += 1
        label = b.get("name") or f"图{self.n}"
        if not label.startswith("图"):
            label = f"图{self.n}-{label}"
        fn = label + ".jpg"; dst = self.out / fn
        if kind == "grid":
            image_tools.grid([str(self.base / x) for x in b["srcs"]], str(dst))
        elif b.get("frame"):
            image_tools.frame(str(self.base / b["src"]), str(dst))
        elif b.get("raw"):
            shutil.copy(self.base / b["src"], dst)
        else:
            image_tools.round_(str(self.base / b["src"]), str(dst))
        cap = (f'<p style="margin:8px 0 24px;text-align:center;font-size:12px;color:{GREY};letter-spacing:.5px">▲ {html.escape(b["caption"])}</p>'
               if b.get("caption") else f'<p style="margin:0 0 {b.get("gap", 24)}px"></p>')
        return (f'<section style="margin:0" data-img="{html.escape(label)}"><img src="{fn}" style="display:block;width:100%;height:auto;margin:0"></section>{cap}')

    def block(self, b):
        a, soft = self.acc, self.soft
        t = b["type"]
        if t == "p":
            return P(b["text"], a)
        if t == "lead":
            return (f'<section style="margin:0 0 28px;padding:16px 18px;background:#F7F8FC;border-radius:10px">'
                    f'<p style="margin:0 0 8px;font-size:12px;font-weight:700;color:{a};letter-spacing:2px">{html.escape(b.get("title", "导读"))}</p>'
                    + P(b["text"], a, size=14, mb=0) + '</section>')
        if t == "section":
            en = f'<p style="margin:4px 0 0;font-size:11px;color:{GREY};letter-spacing:3px;font-family:{NUMF}">{html.escape(b["en"])}</p>' if b.get("en") else ""
            return (f'<section style="margin:40px 0 20px;text-align:center"><p style="margin:0;font-size:30px;line-height:1;font-weight:800;color:{a};letter-spacing:2px;font-family:{NUMF}">{html.escape(b["no"])}</p>'
                    f'<p style="margin:8px 0 0;font-size:18px;line-height:1.5;font-weight:700;color:{INK};letter-spacing:2px">{html.escape(b["title"])}</p>{en}</section>')
        if t == "stats":
            cells = "".join(
                f'<section style="flex:1;min-width:0;padding:14px 8px;background:{soft};border-radius:10px;text-align:center">'
                f'<p style="margin:0;font-size:26px;line-height:1.1;font-weight:800;color:{a};font-family:{NUMF}">{html.escape(str(x["num"]))}<span style="font-size:13px;font-weight:700;margin-left:2px">{html.escape(x.get("unit", ""))}</span></p>'
                f'<p style="margin:6px 0 0;font-size:12px;line-height:1.5;color:#5B6478">{html.escape(x["label"])}</p></section>'
                for x in b["items"])
            return f'<section style="display:flex;gap:10px;margin:0 0 24px">{cells}</section>'
        if t == "steps":
            rows = "".join(
                f'<section style="display:flex;gap:12px;margin:0 0 14px"><span style="flex:none;width:26px;height:26px;border-radius:13px;background:{a};color:#fff;font-size:13px;font-weight:700;line-height:26px;text-align:center;font-family:{NUMF}">{i + 1}</span>'
                f'<section style="flex:1"><p style="margin:2px 0 4px;font-size:15px;font-weight:700;color:{INK}">{html.escape(x["title"])}</p>'
                f'<p style="margin:0;font-size:14px;line-height:1.7;color:#5B6478;text-align:justify">{md(x.get("text", ""), a)}</p></section></section>'
                for i, x in enumerate(b["items"]))
            return f'<section style="margin:0 0 24px;padding:16px;border:1px solid #E3E6EE;border-radius:10px">{rows}</section>'
        if t == "bars":
            mx = max(float(x["value"]) for x in b["items"])
            rows = "".join(
                f'<section style="margin:0 0 12px"><p style="margin:0 0 4px;font-size:13px;color:{INK};display:flex;justify-content:space-between"><span>{html.escape(x["label"])}</span><strong style="color:{a};font-family:{NUMF}">{html.escape(str(x.get("display", x["value"])))}</strong></p>'
                f'<section style="height:10px;background:#EEF0F5;border-radius:5px"><section style="height:10px;width:{max(4, float(x["value"]) / mx * 100):.1f}%;background:{a};border-radius:5px"></section></section></section>'
                for x in b["items"])
            title = f'<p style="margin:0 0 12px;font-size:14px;font-weight:700;color:{INK}">{html.escape(b["title"])}</p>' if b.get("title") else ""
            note = f'<p style="margin:4px 0 0;font-size:11px;color:{GREY}">{html.escape(b["note"])}</p>' if b.get("note") else ""
            return f'<section style="margin:0 0 24px;padding:16px;background:#F7F8FC;border-radius:10px">{title}{rows}{note}</section>'
        if t == "callout":
            return (f'<section style="margin:0 0 24px;padding:14px 18px;background:{a};border-radius:10px">'
                    f'<p style="margin:0;font-size:15px;line-height:1.7;font-weight:700;color:#fff;text-align:center;letter-spacing:1px">{html.escape(b["text"])}</p></section>')
        if t == "box":
            title = f'<p style="margin:0 0 8px;font-size:14px;font-weight:700;color:{a}">{html.escape(b["title"])}</p>' if b.get("title") else ""
            return (f'<section style="margin:0 0 24px;padding:14px 16px;border:1px solid #E3E6EE;border-radius:10px">{title}'
                    + P(b["text"], a, size=14, mb=0) + '</section>')
        if t == "quote":
            who = f'<p style="margin:8px 0 0;font-size:12px;color:{GREY};text-align:right">—— {html.escape(b["who"])}</p>' if b.get("who") else ""
            return (f'<section style="margin:0 0 24px;padding:16px 18px;background:{soft};border-radius:10px">'
                    f'<p style="margin:0;font-size:15px;line-height:1.8;color:{INK};letter-spacing:1px">“{md(b["text"], a)}”</p>{who}</section>')
        if t == "tags":
            tags = "".join(f'<span style="display:inline-block;margin:0 6px 8px 0;padding:3px 10px;border-radius:12px;background:{soft};color:{a};font-size:12px">{html.escape(x)}</span>' for x in b["items"])
            return f'<section style="margin:0 0 20px">{tags}</section>'
        if t == "fig":
            return self.img(b, "fig")
        if t == "grid":
            return self.img(b, "grid")
        if t == "cite":
            return (f'<section style="margin:32px 0 24px;padding:12px 0;border-top:1px solid #E3E6EE;border-bottom:1px solid #E3E6EE">'
                    f'<p style="margin:0;font-size:12px;line-height:1.7;color:{GREY};word-break:break-all">{html.escape(b["text"])}</p></section>')
        raise SystemExit(f"未知块类型：{t}")

    def ending(self):
        """文末品牌区：口号块 → 往期推荐。都做成图片，图片才能挂链接、保留点阵光环。"""
        s, out = self.s, []
        if s.get("slogan", True):
            tmp = (self.out / ".slogan.jpg").resolve()
            make_ending.slogan(str(tmp))
            out.append(self.img({"src": str(tmp), "raw": True, "name": "口号", "gap": 36}, "fig"))
            tmp.unlink()
        rel = s.get("related") or []
        if rel:
            out.append(f'<section style="margin:8px 0 14px;padding:0 2px 10px;border-bottom:1px solid #E6EAF2;display:flex;align-items:flex-end;justify-content:space-between">'
                       f'<p style="margin:0;font-size:15px;font-weight:700;color:{INK};letter-spacing:1px;border-left:3px solid #234CF8;padding-left:8px;line-height:1">往期推荐</p>'
                       f'<p style="margin:0;font-size:10px;color:#9AA2B6;letter-spacing:2.5px;font-family:{NUMF}">MORE CASES</p></section>')
            for i, r in enumerate(rel):
                tmp = (self.out / f".rel{i}.jpg").resolve()
                make_ending.related(str(tmp), str(self.base / r["cover"]), r["title"], r.get("sub", ""))
                out.append(self.img({"src": str(tmp), "raw": True, "name": "往期推荐-" + r.get("name", r["title"][:8]), "gap": 12}, "fig"))
                tmp.unlink()
        return out

    def build(self):
        s = self.s
        body = [f'<section style="text-align:center;margin:0 0 24px"><span style="display:inline-block;padding:4px 12px;border-radius:14px;background:{self.soft};color:{self.acc};font-size:12px;font-weight:700;letter-spacing:2px">{self.name}｜{self.en.split()[0]}</span></section>']
        body += [self.block(b) for b in s["blocks"]]
        body += self.ending()
        foot = ""
        if s.get("footer", True):
            fsrc = s.get("footer_image")
            fdst = self.out / "文末关注模块.jpg"
            if fsrc:
                shutil.copy(self.base / fsrc, fdst)
            else:
                import subprocess
                subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "make_footer.py"), "--out", str(fdst)], check=True)
            foot = '<section id="foot" style="margin:32px 0 16px"><img src="文末关注模块.jpg" style="display:block;width:100%;height:auto"></section>'
        notes = s.get("tail_note", DEFAULT_NOTE)
        if notes:
            foot += ('<section style="margin:16px 0 24px">' + "".join(
                f'<p style="margin:0;font-size:11px;line-height:1.8;color:#B4B9C8;letter-spacing:.5px">{html.escape(x)}</p>' for x in notes) + '</section>')
        wx = f'<section style="padding:8px 16px 0;font-family:{FONT}">' + "".join(body) + foot + '</section>'
        return TEMPLATE.replace("{{TITLE}}", html.escape(s["title"])).replace("{{META}}", html.escape(s.get("author", "灵犀易算云") + "｜" + self.name)).replace("{{WX}}", wx)


TEMPLATE = r'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>公众号排版：{{TITLE}}</title>
<style>body{margin:0;background:#EEF0F5;font-family:-apple-system,'PingFang SC','Microsoft YaHei',sans-serif;color:#1B2233}
.bar{position:sticky;top:0;z-index:2;background:#fff;border-bottom:1px solid #E3E6EE;padding:12px 16px;display:flex;gap:12px;align-items:center;justify-content:center;flex-wrap:wrap}
.btn{all:unset;cursor:pointer;background:#234CF8;color:#fff;font-size:14px;font-weight:700;padding:8px 16px;border-radius:8px}.btn:hover{background:#1B3BC4}.btn:focus-visible{outline:2px solid #1B2233;outline-offset:2px}
.tip{font-size:13px;color:#5B6478}.phone{max-width:414px;margin:20px auto 40px;background:#fff;border-radius:16px;box-shadow:0 8px 30px rgba(27,34,51,.08);padding:20px 0 8px}
.t{padding:0 16px 4px;font-size:21px;font-weight:700;line-height:1.45}.m{padding:0 16px 16px;font-size:13px;color:#8C93A8}</style></head><body>
<div class="bar"><button class="btn" id="cp">复制正文</button><span class="tip" id="st">复制的正文不含图片，图片位置会变成橙色上传提示，按提示从图片包上传即可</span></div>
<div class="phone"><div class="t">{{TITLE}}</div><div class="m">{{META}}</div>
<div id="wx">{{WX}}</div></div>
<script>
function tip(n){const p=document.createElement('p');p.setAttribute('style','margin:0 0 24px;text-align:center;color:#F08A24;font-size:14px;font-weight:700');p.textContent='↓ 在下一行上传：'+n+'.jpg（上传后删掉本行）';return p;}
function clean(){const c=document.getElementById('wx').cloneNode(true);
 const f=c.querySelector('#foot'); if(f) f.replaceWith(tip('文末关注模块'));
 c.querySelectorAll('[data-img]').forEach(b=>b.replaceWith(tip(b.getAttribute('data-img'))));
 return c;}
document.getElementById('cp').onclick=async()=>{const c=clean();const st=document.getElementById('st');const okMsg='已复制，去公众号后台粘贴，再按橙色提示上传图片';
 try{await navigator.clipboard.write([new ClipboardItem({'text/html':new Blob([c.innerHTML],{type:'text/html'}),'text/plain':new Blob([c.innerText],{type:'text/plain'})})]);st.textContent=okMsg;}
 catch(e){const h=document.createElement('div');h.style.position='fixed';h.style.left='-9999px';h.style.background='#ffffff';h.style.color='#1B2233';c.style.background='#ffffff';h.appendChild(c);document.body.appendChild(h);const r=document.createRange();r.selectNodeContents(c);const sel=getSelection();sel.removeAllRanges();sel.addRange(r);let ok=false;try{ok=document.execCommand('copy')}catch(_){}
  st.textContent=ok?okMsg:'复制被浏览器拦截，请换用 Chrome 打开本页再试';setTimeout(()=>h.remove(),500);}};
</script></body></html>'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec_path = pathlib.Path(a.spec).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    b = Builder(spec, out, spec_path.parent)
    (out / "index.html").write_text(b.build(), encoding="utf-8")
    z = out.parent / (out.name + "-公众号上传图片.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(out.glob("*.jpg")):
            zf.write(f, f.name)
    print("已生成：", out / "index.html", z, sep="\n  ")


if __name__ == "__main__":
    main()
