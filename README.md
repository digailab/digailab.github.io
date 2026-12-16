# DIGAI Lab

[Research projects](https://digailab.github.io/) · [中文主页](https://digailab.github.io/zh/) · [中文项目贡献指南](CONTRIBUTING.md)

The Data Intelligence and Geometric AI Laboratory at HKUST(GZ) shares papers, code and research collections here.

## Research areas

Edit the bilingual summaries and labels in [research.toml](research.toml). Project metadata uses the same keys in `topics`. A paper may appear in several areas.

## Featured slides

The first slide introduces the lab. Set `carousel` at the top of [pinned.toml](pinned.toml) to four different project directory names. Each slide uses the project's existing hero image, short name and localized summary. These projects remain in the main index. The carousel advances only on user input.

## Add a publication

Start with [one Markdown file](templates/new-project.md). Save it as `projects/<slug>/page.md` and replace the example metadata and article with your own. The site generates the project listing, paper page, navigation and citation. An optional `page.zh.md` contains just the translated body. English is the fallback.

For a project with figures and data, [the folder template](templates/paper/) keeps the metadata in `project.toml` instead. Choose one metadata source per project. See [HeLa-Mem](projects/hela-mem/) for paper figures and [HypLoRA](projects/hyplora/) for shared tables with interactive comparisons. To keep a separate project site, link to it via `website`.

Open a pull request against `main`. GitHub Actions checks contributions and publishes merged changes to GitHub Pages. Keep published folder names stable so incoming links continue to work.

## Preview and test

Use Python 3.11 or newer. The build uses only the standard library.

```sh
python3 build.py
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --directory _site --bind 127.0.0.1
```

Open [the preview](http://127.0.0.1:8000/). Each build replaces the generated `_site/` directory. Use [pinned.toml](pinned.toml) to set the first page of both homepages. List project directories inside each `[[groups]]` block in display order. Optional `[cards.<slug>]` labels only affect the index. Set `groups = []` to clear the pins.

The remaining projects start on page two, nine at a time, newest year first and then by directory name. Search and filters apply to all projects before pagination.

## Sources

The [lab wordmark](https://yangmenglinsite.github.io/recruitment_en/) and [selected publications](https://yangmenglinsite.github.io/publications/) come from the principal investigator’s public pages. Each project links to its paper. The site includes [Inter](https://fonts.google.com/specimen/Inter) under the [SIL Open Font License](assets/inter-OFL.txt).
