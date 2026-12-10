# yeesuan-brand｜灵犀易算云品牌视觉 & 公众号运营 Skill

一个 Claude Skill，用来生成灵犀易算云（YEESUAN）的公众号头条封面、转发方图、长文排版、文末品牌区（口号块、往期推荐、关注模块、声明小字）和 PPT 模板，并附带一份运营手册。

## 目录

```
SKILL.md                 品牌与排版规范（Claude 读这个）
scripts/
  make_covers.py         头条封面 + 转发方图 + 拼图
  build_article.py       JSON 文章稿 → 公众号排版网页（复制即贴）+ 图片包
  make_ending.py         文末口号块、往期推荐卡片
  make_footer.py         文末关注横幅（易算蓝 + 二维码）
  image_tools.py         正文图片：圆角｜框线｜拼图
  motifs.json            六个栏目的主图形
  _common.py             品牌常量与无头 Chrome 渲染
assets/                  标志（白｜蓝）、公众号二维码
templates/               PPT 模板：头条 900×383、方图 500×500
docs/wechat-ops.md       公众号运营手册
examples/article.json    文章稿示例（含往期推荐写法）
```

## 环境

- Python 3.9+，需要 `pip install pillow`
- Chrome 或 Edge；找不到时用 `CHROME_BIN=/path/to/chrome` 指定
- 安装字体：思源黑体（Source Han Sans SC / Noto Sans CJK SC）和 Inter

## 快速开始

```bash
cd scripts
python make_covers.py --column case --title "轮胎屑正在|加速雪山消融" \
  --sub "用户研究登上 Nature Climate Change" --square "易算|案例" --out ../out/轮胎屑
python build_article.py ../examples/article.json --out ../out/示例文章
```

算力福利封面记得加 `--badge`，例如 `--column benefit --badge "2万"`。

栏目取值：`release` 易算上新、`lesson` 算力课堂、`case` 案例实验室、`benefit` 算力福利、`insight` 易算观察、`event` 易算现场。

## 文末品牌区

`build_article.py` 会在正文之后自动按固定顺序生成：

```
论文出处（cite 块）
  → 口号块        深空蓝底 + 易算蓝灵犀点阵光环，“让计算更简单更高效”
  → 往期推荐      标题行 + 每篇一张大卡片（头条封面 + 标题 + 说明 + 阅读全文）
  → 文末关注模块  易算蓝横幅 + 二维码
  → 声明小字      *广告 / *部分素材及图片来源自网络，侵删
```

在文章 JSON 顶层控制：

```json
{
  "slogan": true,
  "related": [
    {"cover": "images/轮胎-头条封面.jpg", "title": "轮胎屑正在加速雪山消融",
     "sub": "用户研究登上 Nature Climate Change", "name": "轮胎"}
  ],
  "tail_note": ["*广告", "*部分素材及图片来源自网络，侵删"]
}
```

- `slogan`：默认 `true`，写 `false` 不出口号块。
- `related`：可选。每篇一张卡片图，因为公众号里一张图只能挂一个链接；发文时在后台给每张卡片图加对应文章链接。`title` 要和正式发布标题一致，`cover` 用那篇文章的正式头条封面。
- `tail_note`：不写就用默认两行，写 `[]` 关闭。

也可以单独出图：

```bash
python make_ending.py slogan --out ../out/口号.jpg
python make_ending.py related --cover 轮胎-头条封面.jpg --title "轮胎屑正在加速雪山消融" \
  --sub "用户研究登上 Nature Climate Change" --out ../out/往期推荐-轮胎.jpg
python make_footer.py --out ../out/文末关注模块.jpg
```

## 发文流程

1. 用 Chrome 打开 `index.html`，点顶部“复制正文”，粘贴到公众号后台。
2. 每张图的位置会变成一行橙色提示，按提示从图片包上传对应编号的图片，再删掉提示行。
3. 给“往期推荐”卡片图加超链接，填入对应文章的公众号链接。
4. 确认声明小字在全文最底部。

## 规范要点

- 只用真实信息，缺的写“按实填写”。
- 不用间隔号“·”，所有分隔一律用全角竖线“｜”。
- 不用渐变色块铺底、左侧色条卡片和 emoji。
- 封面主标题每行不超过 8 字，全部文字放在中间安全区。

完整规范见 `SKILL.md`。

## 更新记录

### 2026-12-10（二）

- `make_covers.py` 新增 `--badge`：算力福利栏目主图形里的数字按本篇内容填写（如“2万”），不再固定显示“2048”，不填则留空。

### 2026-12-10

- 新增 `make_ending.py`：文末口号块、往期推荐大卡片。
- `build_article.py` 自动生成文末品牌区：口号块 → 往期推荐 → 关注模块 → 声明小字；新增 JSON 字段 `slogan`、`related`、`tail_note`，图片块新增 `gap` 控制下间距。
- 全部“·”改为“｜”：正文顶部栏目标签、页面署名、关注模块卖点行、封面示例。
- 修复粘贴到公众号后出现灰色底纹：备用复制通道强制白底。
- 示例文章去掉结尾的口号 callout，改由口号块负责，并加入往期推荐示例。

## 作为 Skill 使用

把整个文件夹打包成 zip（`SKILL.md` 放在顶层），然后在 Claude 的 Skills 设置里上传。也可以直接放进 `~/.claude/skills/yeesuan-brand/`。
