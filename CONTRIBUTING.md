# 把论文加入 DIGAI Lab 主页

在[主页仓库](https://github.com/digailab/digailab.github.io)从 `main` 新建分支。没有写入权限时，先 Fork 到自己的账号。每篇论文放在一个 `projects/<slug>/` 目录里。将 `<slug>` 换成简短、唯一的英文项目名，只用小写字母、数字和连字符，例如 `psi-rag`。发布后保留目录名，原链接就能一直使用。

| 适用情况 | 复制的模板 | 参考项目 |
| --- | --- | --- |
| 用 Markdown 介绍方法、插图和实验 | [完整目录](templates/paper/) | [HypLoRA](projects/hyplora/) |
| 用两段文字简要介绍工作 | [单个文件](templates/project.toml) | [HeLa-Mem](projects/hela-mem/project.toml) |
| 已有独立网站，从主页直接跳转 | [单个文件](templates/project.toml) | [PCB-Bench](projects/pcb-bench/project.toml) |

## 新建 Markdown 项目页

在仓库根目录运行以下命令，先把 `my-project` 换成尚未使用的目录名。

```sh
cp -R templates/paper projects/my-project
```

也可以使用 GitHub 网页的 **Add file → Create new file**，逐个创建下表中的文件并粘贴模板。模板使用已收录的 HypLoRA 作示例。**提交前请替换示例论文网址和全部示例内容**，同一篇论文只收录一次。

| 文件 | 填写内容 |
| --- | --- |
| [project.toml](templates/paper/project.toml) | 项目名、正式标题、作者、年份、会议或期刊、研究方向、论文链接和一句英文简介 |
| [page.md](templates/paper/page.md) | 英文正文，介绍研究问题、方法和结果 |
| [tables/results.md](templates/paper/tables/results.md) | 中英文共用的对比数据。如不需要，删除表格及正文中引用它的链接 |
| [page.zh.md](templates/paper/page.zh.md) | 中文正文。如暂时没有翻译，删除此文件，中文页会显示英文正文 |

`project.toml` 的必填字段为 `name`、`title`、`authors`、`year`、`venue`、`booktitle`、`topics`、`paper`、`summary`。按正式论文顺序填写作者，年份用整数。`venue` 填简称，`booktitle` 填用于引用的全称。`topics` 从 `agents`（智能体世界模型）、`llm`（大语言模型）、`retrieval`（检索与推荐）、`geometry`（几何学习） 中至少选一个。

- 可补充中文简介 `summary_zh`、报告类型 `distinction`、`doi` 和公开的 HTTPS 链接 `pdf`、`arxiv`、`code`、`data`、`demo`。
- `affiliations` 和 `author_affiliations` 成对填写。每位作者对应一个单位编号列表。例如 `[[1], [1, 2]]` 表示第一位作者来自单位 1，第二位来自单位 1 和 2。`corresponding = [1]` 表示第一位作者是通讯作者。两套编号都从 1 开始。
- 网站自动生成题头和引用。可用 `bibtex` 覆盖默认引文。正文无需重复标题和引用，也无需在 TOML 填写 `method` 或 `results`。

### 写正文

沿用模板的四个二级标题。中文可以翻译标题文字，保留花括号里的锚点，便于跨语言定位。

```md
## Overview {#overview}
## Motivation {#motivation}
## Method {#method}
## Experiments {#experiments}
```

用空行分隔段落。支持 `###` 小标题、`**粗体**`、`*斜体*`、行内代码、简短的有序和无序列表、引用块、围栏代码块、HTTPS 链接和竖线表格。可以直接参考 [HypLoRA 英文正文](projects/hyplora/page.md)。

### 加插图和结果表

首页封面可放在项目根目录，文件名为 `cover.webp`、`cover.png` 或 `cover.jpg`，建议 1200 × 580 像素。项目页可另放 `hero.webp` 作为头图。没有头图时使用封面，两者都缺失时使用站点默认图。

将正文插图、方法图或从 LaTeX 导出的公式放进项目的 `assets/`，支持 SVG、PNG、WebP 和 JPG。图片和表格文件名以英文字母或数字开头，可含连字符和下划线，扩展名用小写。图片单独占一段，方括号里写替代文字，引号里写图注。

```md
![低秩更新分支与主干并行](assets/method.svg "更新分支的输出与主干输出相加。")
```

把需要中英文共用的表格单独保存为 `tables/results.md`。两个正文文件各用一行链接引用同一份表格，链接文字作为表题。

```md
[算术推理准确率](tables/results.md)
```

要生成交互式对比图，参考 [HypLoRA 的算术推理表](projects/hyplora/tables/arithmetic.md)。前三列依次为 `Model`、`Method` 和 `Params (%)`，之后每列对应一个任务。每个模型用相邻两行列出基线和新方法。分数填 0 到 100 的数字，单位写在表头。正文请注明数据集、评价指标和原论文表格链接。

[HypLoRA 的配置](projects/hyplora/project.toml)还示范了如何在概览旁显示一组核心结果。将可选的 `[comparison]` 表放在 TOML 文件末尾，填写指标、两种方法的分数和出处。用 `metric_zh` 提供中文指标名。

## 简介页或已有网站

这两种方式都只需把[单文件模板](templates/project.toml)保存为 `projects/<slug>/project.toml`，替换示例信息。

- **简介页**保留 `page` 行的注释，填写 `booktitle`、`method` 和 `results`。中文译文和百分制对比图可选。
- **已有网站**取消 `page` 行的注释，填入公开的 HTTPS 地址。首页卡片直接跳转到该网站。

## 预览并提交

本地预览可选。使用 Python 3.11 或更高版本，在仓库根目录运行以下命令。

```sh
python3 build.py
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --directory _site --bind 127.0.0.1
```

打开[英文首页](http://127.0.0.1:8000/)和[中文首页](http://127.0.0.1:8000/zh/)。站内项目页地址分别为 `/projects/<slug>/` 和 `/zh/projects/<slug>/`。修改源文件后重新运行构建并刷新页面。

将项目目录提交到你的分支，向 `digailab/digailab.github.io` 的 `main` 发起 Pull Request。跳过生成的 `_site/`。GitHub Actions 会自动检查提交，合并后自动发布到[实验室主页](https://digailab.github.io/)。
