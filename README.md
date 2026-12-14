# DIGAI Lab

[Research projects](https://digailab.github.io/) · [中文主页](https://digailab.github.io/zh/) · [提交项目](CONTRIBUTING.md) · [项目模板](templates/project.toml)

The Data Intelligence and Geometric AI Laboratory at HKUST(GZ) publishes project pages and links to papers, code and research collections here.

## Add a publication

Copy [the template](templates/project.toml) to `projects/<slug>/project.toml` and open a pull request. Add a cover image in the same folder if available. The site can host the paper directly, as in [HeLa-Mem](projects/hela-mem), or link to a separate project site, as in [PCB-Bench](projects/pcb-bench). Fill in the optional comparison table only for scores on a 0–100 scale. Include the paper table and source URL so readers can check the numbers.

See the [Chinese submission guide](CONTRIBUTING.md) for the GitHub web editor workflow. Each hosted paper has stable English and Chinese paths. Untranslated text falls back to English.

## Preview and test

Use Python 3.11 or newer. The build uses only the standard library.

```sh
python3 build.py
python3 -m unittest discover -s tests -v
python3 -m http.server 8000 --directory _site --bind 127.0.0.1
```

Open [the preview](http://127.0.0.1:8000/). The build replaces the generated `_site/` directory. Keep source changes in `projects/`, `resources.toml`, `templates/`, `assets/` and `build.py`. Project cards sort by year and then directory name.

GitHub Actions checks pull requests and publishes the generated files from `main` to GitHub Pages. To correct a project, edit its original directory and keep its URL unchanged.

## Sources

The [lab identity and wordmark](https://yangmenglinsite.github.io/recruitment_en/) and [selected publications](https://yangmenglinsite.github.io/publications/) come from the principal investigator’s public pages. Each project links to its paper and code. The cover illustrations are conceptual. Numerical comparisons link to their source tables. The site includes [Inter](https://fonts.google.com/specimen/Inter) under the [SIL Open Font License](assets/inter-OFL.txt).
