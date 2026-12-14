# 把论文加入 DIGAI Lab 主页

每篇论文只需提交一个 `project.toml` 文件。网站会生成首页卡片和中英文项目页。已有独立项目页的论文也可以直接链接过去。

## 1. 新建项目

在[主页仓库](https://github.com/digailab/digailab.github.io)从 `main` 新建分支。没有写入权限时，先 Fork 到自己的账号。

复制[项目模板](templates/project.toml)，保存为 `projects/<slug>/project.toml`。将 `<slug>` 换成简短、唯一的项目名，只用小写英文字母、数字和连字符，例如 `psi-rag`。发布后请保留这个目录名，以免旧链接失效。

也可以直接在 GitHub 网页上操作。打开目标分支，选择 **Add file → Create new file**，在文件名栏输入完整路径，再粘贴模板内容。

## 2. 填写论文信息

按论文正式发表版本填写标题、作者顺序、年份和发表场所。用一句英文写清楚这项工作解决了什么问题。链接均使用可公开访问的 HTTPS 地址。

- **由实验室托管**　参考 [HeLa-Mem](projects/hela-mem/project.toml)，填写论文集全称 `booktitle`、英文方法 `method` 和英文结果 `results`，保留 `page` 行的注释。项目页地址为 `/projects/<slug>/` 和 `/zh/projects/<slug>/`。
- **已有独立项目页**　参考 [PCB-Bench](projects/pcb-bench/project.toml)，取消 `page` 行的注释并填入网址。首页卡片会直接跳转到该网站，不再生成站内项目页。

建议补齐中文译文，未翻译的部分会显示英文。可以在同一目录放一张有权公开使用的封面图，文件名为 `cover.webp`、`cover.png` 或 `cover.jpg`，建议尺寸为 1200 × 580 像素。没有封面时网站会使用默认图。

## 3. 预览并提交

本地预览可选。使用 Python 3.11 或更高版本，在仓库根目录运行以下命令。

```sh
python3 build.py
python3 -m http.server 8000 --directory _site --bind 127.0.0.1
```

打开[英文首页](http://127.0.0.1:8000/)和[中文首页](http://127.0.0.1:8000/zh/)，从项目卡片进入论文页面，核对文字、图片和链接。修改文件后重新运行构建命令并刷新页面。

将项目目录提交到你的分支，向 `digailab/digailab.github.io` 的 `main` 发起 Pull Request。只提交源文件，跳过生成的 `_site/`。GitHub Actions 会自动检查提交，合并后自动发布到[实验室主页](https://digailab.github.io/)。
