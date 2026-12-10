# yeesuan-brand · 灵犀易算云品牌视觉 & 公众号运营 Skill

一个 Claude Skill，用来生成灵犀易算云（YEESUAN）的公众号头条封面、转发方图、长文排版、文末关注横幅和 PPT 模板，并附带一份运营手册。

## 目录

```
SKILL.md                 品牌与排版规范（Claude 读这个）
scripts/
  make_covers.py         头条封面 + 转发方图 + 拼图
  build_article.py       JSON 文章稿 → 公众号排版网页（复制即贴）+ 图片包
  make_footer.py         文末关注横幅（易算蓝 + 二维码）
  image_tools.py         正文图片：圆角 / 框线 / 拼图
  motifs.json            六个栏目的主图形
  _common.py             品牌常量与无头 Chrome 渲染
assets/                  标志（白 / 蓝）、公众号二维码
templates/               PPT 模板：头条 900×383、方图 500×500
docs/wechat-ops.md       公众号运营手册
examples/article.json    文章稿示例
```

## 环境

- Python 3.9+，需要 `pip install pillow`
- Chrome 或 Edge；找不到时用 `CHROME_BIN=/path/to/chrome` 指定
- 安装字体：思源黑体（Source Han Sans SC / Noto Sans CJK SC）和 Inter

## 快速开始

```bash
cd scripts
python make_covers.py --column insight --title "青年突击队|风采展示" \
  --sub "易算云团队获济南共青团专栏报道" --square "易算|资讯" --out ../out/qnt
python build_article.py ../examples/article.json --out ../out/示例文章
python make_footer.py --out ../out/文末关注模块.jpg
```

栏目取值：`release` 易算上新、`lesson` 算力课堂、`case` 案例实验室、`benefit` 算力福利、`insight` 易算观察、`event` 易算现场。

## 作为 Skill 使用

把整个文件夹打包成 zip（`SKILL.md` 放在顶层），然后在 Claude 的 Skills 设置里上传。也可以直接放进 `~/.claude/skills/yeesuan-brand/`。
