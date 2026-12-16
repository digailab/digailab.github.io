# 在 DIGAI Lab 主页添加论文

**只交一个 Markdown 文件就能发布项目。** 网站会从文件中读取论文信息，自动生成首页条目、项目页、章节目录、资源按钮和 BibTeX。代码和格式由主页仓库维护。

## 直接在 GitHub 上添加

1. 打开[单文件模板](templates/new-project.md)，点 **Raw** 并复制全文。模板以 HypLoRA 为例。
2. 在[主页仓库的 projects 目录](https://github.com/digailab/digailab.github.io/tree/main/projects)选择 **Add file → Create new file**。用小写英文字母、数字和连字符给项目命名，例如输入 `my-paper/page.md`。没有写入权限时可以先 Fork。
3. 粘贴模板，把两行 `+++` 之间的 TOML 论文信息和下方正文换成自己的内容。可删除没有的 `code`。项目名和论文网址要与已有项目区分开。
4. 在新分支提交，向 `main` 发起 Pull Request。GitHub Actions 会检查元数据、图片、章节和链接。合并后，项目页自动发布到 `https://digailab.github.io/projects/my-paper/`。

项目目录名决定网址，发布后请保持不变。英语正文是默认内容。中文译文可随时补充到同目录的 `page.zh.md`，直接从 `## 概览 {#overview}` 开始，保留相同章节锚点即可。中英文共用作者、链接和实验数据。

## 在已有项目上修改

- **改正文**。编辑 `page.md` 或 `page.zh.md`。可对照 [HeLa-Mem](projects/hela-mem/page.md) 的案例、原图和消融表，或 [HypLoRA](projects/hyplora/page.md) 的交互结果。
- **改作者、标题或资源链接**。若目录中有 `project.toml`，在其中维护论文信息。否则编辑 `page.md` 开头的 `+++` 区块。两种方式选一种。
- **加入原文截图**。截取完整图片或表格，保留图例、坐标轴、单位与表头。将有权公开的图片放进 `assets/` 目录，图注注明原文图号和来源页。读者可以点击放大。

```md
![记忆图与检索模块的关系](assets/architecture.png "[论文图 3，第 3 页](https://aclanthology.org/2026.acl-long.625.pdf#page=3) · 两种记忆共同提供回答依据。")
```

## 按目录复制模板

如果论文配图和表格较多，可以选择[完整模板](templates/paper/)把元数据和正文分开存放。以下命令在仓库根目录运行，先把 `my-project` 换成尚未使用的目录名。

```sh
cp -R templates/paper projects/my-project
```

也可以使用 GitHub 网页的 **Add file → Create new file**，逐个创建下表中的文件并粘贴模板。模板使用已收录的 HypLoRA 作示例。**提交前请替换示例论文网址和全部示例内容**，同一篇论文只收录一次。

| 文件 | 填写内容 |
| --- | --- |
| [project.toml](templates/paper/project.toml) | 项目名、正式标题、作者、年份、会议或期刊、研究方向、论文链接和一句英文简介 |
| [page.md](templates/paper/page.md) | 英文正文，介绍研究问题、方法和结果 |
| [tables/results.md](templates/paper/tables/results.md) | 中英文共用的对比数据。如不需要，删除表格及正文中引用它的链接 |
| [page.zh.md](templates/paper/page.zh.md) | 中文正文。若暂时没有翻译，不提交这个示例文件即可 |

`project.toml` 的必填字段为 `name`、`title`、`authors`、`year`、`venue`、`booktitle`、`topics`、`paper`、`summary`。按正式论文顺序填写作者，年份用整数。`venue` 填简称，`booktitle` 填用于引用的全称。`topics` 从 `agents`（智能体世界模型）、`llm`（大语言模型）、`retrieval`（检索与推荐）、`geometry`（几何学习） 中至少选一个。

- 首页直接显示完整论文题目 `title`，并将 `summary` 和 `summary_zh` 作为英文和中文 TL;DR。用一句话说清方法和它解决的问题，不需要手写 TL;DR 前缀。
- `code` 用于公开实现。若只有相关实现、综述阅读列表或需授权的代码库，分别用 `related_code`、`reading_list` 或 `restricted_code` 代替。这四项最多填一个。使用 `restricted_code` 时，在中英文正文的 `{#resources}` 小节说明访问方式。
- 可补充中文简介 `summary_zh`、报告类型 `distinction`、`doi` 和公开的 HTTPS 链接 `pdf`、`arxiv`、`code`、`data`、`demo`。
- `affiliations` 和 `author_affiliations` 成对填写。每位作者对应一个单位编号列表。例如 `[[1], [1, 2]]` 表示第一位作者来自单位 1，第二位来自单位 1 和 2。`corresponding = [1]` 表示第一位作者是通讯作者。两套编号都从 1 开始。
- 有共同一作时可用 `equal_contribution = [1, 2]` 标注。另有独立项目站时，用 `website` 添加原站按钮，例如 [PCB-Bench](projects/pcb-bench/project.toml)。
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

首页缩略图优先选用正文中的论文框架图、模型图或流程图。宽图可以截取一个完整模块，保留必要的标注。没有框架图时，可选最能说明研究问题的原文示例或实验图。请将缩略图另存为项目根目录下的 `cover.webp`、`cover.png` 或 `cover.jpg`，建议宽度 780 像素左右，保持原图比例。

正文的高清图保留在 `assets/`。项目页可另放 `hero.webp` 作为头图。没有头图时使用封面，两者都缺失时使用站点默认图。

将正文插图、方法图或从 LaTeX 导出的公式放进项目的 `assets/`，支持 SVG、PNG、WebP 和 JPG。图片和表格文件名以英文字母或数字开头，可含连字符和下划线，扩展名用小写。图片单独占一段，方括号里写替代文字，引号里写图注。

```md
![低秩更新分支与主干并行](assets/method.svg "更新分支的输出与主干输出相加。")
```

把需要中英文共用的表格单独保存为 `tables/results.md`。两个正文文件各用一行链接引用同一份表格，链接文字作为表题。

```md
[算术推理准确率](tables/results.md)
```

要生成交互式对比图，参考 [HypLoRA 的算术推理表](projects/hyplora/tables/arithmetic.md)。前三列依次为 `Model`、`Method` 和 `Params (%)`，之后每列对应一个任务。每个模型用相邻两行列出基线和新方法。分数填 0 到 100 的数字，单位写在表头。正文请注明数据集、评价指标和原论文表格链接。如果紧接着插入同名原表截图，例如 `assets/results.png`，读者就能在原表与交互图之间切换。

[HypLoRA 的配置](projects/hyplora/project.toml)还示范了如何在概览旁显示一组核心结果。将可选的 `[comparison]` 表放在 TOML 文件末尾，填写指标、两种方法的分数和出处。用 `metric_zh` 提供中文指标名。

## 兼容旧版简介页和站外链接

建议新项目统一使用 Markdown。旧版项目仍可把[单文件模板](templates/project.toml)保存为 `projects/<slug>/project.toml`，替换示例信息。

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


## 更新首页轮播

第一张保留实验室介绍。在 [pinned.toml](pinned.toml) 顶部的 `carousel` 列表中按顺序填写四个不同的项目目录名。每张图自动使用项目的 `hero.webp`，缺图时回退到封面。标题和摘要沿用项目元数据及首页别名。更改轮播顺序不会改变论文置顶顺序，所有论文仍可在项目列表中找到。
