# yeesuan-skills

易算云工作相关的 Claude skills。

| Skill | 用途 |
| --- | --- |
| `yeesuan-brand/` | 灵犀易算云品牌视觉与公众号运营：头条封面、转发方图、长文排版、文末品牌区（口号块、往期推荐、关注模块、声明小字）、PPT 模板、运营手册 |
| `my-kepu-style/` | 科普软文与易算云案例稿的文风：面向科研读者，三段式（背景意义 → 技术讲清 → 品牌落脚） |

## 安装

把对应文件夹打包成 zip（`SKILL.md` 放在顶层），在 Claude 的 Skills 设置里上传；或者直接放进 `~/.claude/skills/<skill 名>/`。

## 最近更新（2026-12-10）

- `yeesuan-brand`：新增文末口号块和往期推荐卡片，排版时自动生成；默认加上声明小字；全部分隔符“·”改为“｜”；修复粘贴到公众号后的灰色底纹。详见 `yeesuan-brand/README.md`。
