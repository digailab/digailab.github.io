# DIGAI Lab

[Research projects](https://digailab.github.io/) · [中文主页](https://digailab.github.io/zh/) · [中文项目贡献指南](CONTRIBUTING.md)

The Data Intelligence and Geometric AI Laboratory at HKUST(GZ) shares papers, code and research collections here.

## Research areas

Edit the bilingual summaries and labels in [research.toml](research.toml). Project metadata uses the same keys in `topics`. A paper may appear in several areas.

## Add a publication

- **Markdown project page** — Copy [the starter folder](templates/paper/) to `projects/<slug>/`. Replace the HypLoRA example in `project.toml`, `page.md` and `tables/results.md`. Translate `page.zh.md` or remove it to use English on both pages. See [HypLoRA](projects/hyplora/) for figures and shared results tables.
- **Short project page** — Copy [the single-file template](templates/project.toml) to `projects/<slug>/project.toml`. Fill in the method and findings as in [HeLa-Mem](projects/hela-mem/).
- **Existing project site** — Use the single-file template and set `page` to the public HTTPS URL as in [PCB-Bench](projects/pcb-bench/).

Open a pull request against `main`. GitHub Actions checks contributions and publishes merged changes to GitHub Pages. Keep published folder names stable so incoming links continue to work.

## Preview and test

Use Python 3.11 or newer. The build uses only the standard library.

```sh
python3 build.py
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --directory _site --bind 127.0.0.1
```

Open [the preview](http://127.0.0.1:8000/). Each build replaces the generated `_site/` directory. Project cards sort by year and then folder name.

## Sources

The [lab wordmark](https://yangmenglinsite.github.io/recruitment_en/) and [selected publications](https://yangmenglinsite.github.io/publications/) come from the principal investigator’s public pages. Each project links to its paper. The site includes [Inter](https://fonts.google.com/specimen/Inter) under the [SIL Open Font License](assets/inter-OFL.txt).
