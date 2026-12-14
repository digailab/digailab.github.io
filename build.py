"""Build both language editions with the Python 3.11+ standard library."""

from html import escape
from pathlib import Path
import re
import shutil
from string import Template
import tomllib
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
ORIGIN = "https://digailab.github.io"
GITHUB = "https://github.com/digailab"
PI = "https://yangmenglinsite.github.io/"
TOPICS = {
    "llm": ("LLMs & Agents", "大模型与智能体"),
    "geometry": ("Geometric Learning", "几何学习"),
    "retrieval": ("Retrieval & Recommendation", "检索与推荐"),
}
REQUIRED = {"name", "title", "authors", "year", "venue", "paper", "topics", "summary"}
HOSTED = {"method", "results", "booktitle"}
OPTIONAL = {"page", "code", "demo", "data", "distinction", "bibtex", "comparison", "doi", "pages",
            "method_zh", "results_zh", "summary_zh"}


def valid_url(value):
    url = urlsplit(value)
    return (url.scheme == "https" and url.hostname and not url.username
            and not re.search(r'[\s\\<>"]', value))


def validate(p, slug):
    if not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"Invalid project directory {slug!r}")
    missing = (REQUIRED if "page" in p else REQUIRED | HOSTED) - p.keys()
    extra = p.keys() - REQUIRED - HOSTED - OPTIONAL
    if missing or extra:
        raise ValueError(f"{slug} missing {sorted(missing)}, unknown {sorted(extra)}")
    if "comparison" in p:
        chart = p["comparison"]
        if not isinstance(chart, dict):
            raise ValueError(f"{slug} needs a comparison table")
        for field in ("metric", "baseline", "source"):
            if not isinstance(chart.get(field), str) or not chart[field].strip():
                raise ValueError(f"{slug} needs text for comparison.{field}")
        if not isinstance(chart.get("metric_zh", ""), str) or not valid_url(chart["source"]):
            raise ValueError(f"{slug} has invalid comparison text or source")
        if type(chart.get("table")) is not int or chart["table"] < 1:
            raise ValueError(f"{slug} needs the paper's table number")
        for field in ("baseline_score", "score"):
            if type(chart.get(field)) not in (int, float) or not 0 <= chart[field] <= 100:
                raise ValueError(f"{slug} needs a percentage for comparison.{field}")
    for field in p.keys() - {"authors", "topics", "year", "comparison"}:
        if not isinstance(p[field], str) or not p[field].strip():
            raise ValueError(f"{slug} needs text for {field}")
    if type(p["year"]) is not int or not 1900 <= p["year"] <= 2100:
        raise ValueError(f"{slug} needs a four-digit year")
    for field in ("authors", "topics"):
        items = p[field]
        if not isinstance(items, list) or not items or not all(
                isinstance(x, str) and x.strip() for x in items):
            raise ValueError(f"{slug} needs a nonempty list for {field}")
    if set(p["topics"]) - TOPICS.keys():
        raise ValueError(f"{slug} has an unknown topic")
    for field in p.keys() & {"paper", "code", "demo", "data", "page"}:
        if not valid_url(p[field]):
            raise ValueError(f"{slug} needs an HTTPS address for {field}")


def load_projects():
    projects = []
    for folder in sorted((ROOT / "projects").iterdir()):
        if not folder.is_dir():
            continue
        slug = folder.name
        path = folder / "project.toml"
        with path.open("rb") as source:
            project = tomllib.load(source)
        validate(project, slug)
        if any(old["paper"] == project["paper"] for old in projects):
            raise ValueError(f"Duplicate paper in {slug}")
        covers = [f for f in folder.glob("cover.*") if f.suffix in (".webp", ".jpg", ".png")]
        if len(covers) > 1 or any(f.is_symlink() or not f.is_file() for f in covers):
            raise ValueError(f"Check the cover file in {slug}")
        cover = "/assets/covers/" + slug + covers[0].suffix if covers else "/assets/surface.webp"
        projects.append(dict(project, slug=slug, cover=cover, source=covers[0] if covers else None))
    return sorted(projects, key=lambda p: -p["year"])


def template(file, **fields):
    html = (ROOT / "templates" / f"{file}.html").read_text(encoding="utf-8")
    return Template(html).substitute(fields)


def icon(name):
    return f'<svg aria-hidden="true" class="icon i-{name}"><use href="/assets/icons.svg#{name}"/></svg>'


def link(url, label, symbol=""):
    return f'<a href="{escape(url)}">{icon(symbol) if symbol else ""}{escape(label)}</a>'


def venue(p):
    tag = f'<span class="award">{escape(p["distinction"])}</span>' if "distinction" in p else ""
    return f'<span>{escape(p["venue"])} {p["year"]}</span>{tag}'


def citation(p):
    if "bibtex" in p:
        return p["bibtex"].strip()
    key = p["slug"].replace("-", "") + str(p["year"])
    extra = "".join(f"  {key:<9} = {{{p[key]}}},\n" for key in ("doi", "pages") if key in p)
    title = p["title"].replace("&", r"\&")
    return (f"@inproceedings{{{key},\n"
            f"  title     = {{{{{title}}}}},\n"
            f"  author    = {{{' and '.join(p['authors'])}}},\n"
            f"  booktitle = {{{p['booktitle']}}},\n"
            f"  year      = {{{p['year']}}},\n"
            f"{extra}  url       = {{{p['paper']}}}\n}}")


def local(p, field, zh):
    return escape(p.get(field + "_zh", p[field]) if zh else p[field])


def make_card(p, home, zh):
    target = p.get("page", f"{home}projects/{p['slug']}/")
    search = " ".join([p["name"], p["slug"], p["title"], *p["authors"], p["venue"],
                       str(p["year"]), p.get("distinction", ""), p["summary"], p.get("summary_zh", "")])
    links = link(p["paper"], "论文" if zh else "Paper", "paper")
    if "code" in p:
        links += link(p["code"], "代码" if zh else "Code", "github")
    return f"""
    <article class="card" data-topics="{' '.join(p['topics'])}" data-year="{p['year']}" data-search="{escape(search)}">
      <a class="visual" href="{escape(target)}" tabindex="-1" aria-hidden="true">
        <img src="{p['cover']}" alt="" width="1200" height="580" loading="lazy">
      </a>
      <div class="info">
        <div class="metadata">{venue(p)}</div>
        <h3><a href="{escape(target)}">{escape(p['name'])} {icon('out' if 'page' in p else 'arrow')}</a></h3>
        <p>{local(p, "summary", zh)}</p>
        <div class="actions">{links}</div>
      </div>
    </article>"""


def home_html(projects, resources, home, zh):
    buttons = "".join(
        f'<button data-topic="{key}" aria-pressed="{str(not key).lower()}">{label[zh]}</button>'
        for key, label in {"": ("All", "全部"), **TOPICS}.items()
    )
    years = sorted({p["year"] for p in projects}, reverse=True)
    papers = []
    for r in resources:
        if not valid_url(r["paper"]) or not re.fullmatch("[a-zA-Z0-9._-]+", r["repo"]):
            raise ValueError(f"Invalid resource link in {r['title']}")
        papers.append(f"""
        <article class="resource">
          <span>{escape(r['venue'])}</span>
          <h3 lang="en">{link(r['paper'], r['title'])}</h3>
          {link(GITHUB + "/" + r["repo"], "论文列表" if zh else "Reading list", "github")}
        </article>""")
    pi = link(PI, "杨萌林" if zh else "Menglin Yang")
    intro = (f"DIGAI Lab 由香港科技大学（广州）人工智能学域的{pi}教授带领。"
             "我们研究语言模型与智能体如何记忆和推理，探索检索与推荐中的个性化问题，并用双曲几何刻画数据中的层次结构。"
             if zh else
             f"{pi} leads DIGAI Lab in the Artificial Intelligence Thrust at HKUST(GZ). "
             "We study how language models and agents remember and reason, how search and "
             "recommendation systems adapt to people, and how hyperbolic geometry captures hierarchies in data.")
    return template(
        "home", fullname="数据智能与几何人工智能实验室" if zh else "Data Intelligence and Geometric AI Laboratory",
        campus=icon("campus"), school="香港科技大学（广州）" if zh else
        "The Hong Kong University of Science and Technology (Guangzhou)",
        research="研究项目" if zh else "Research Projects", buttons=buttons,
        topic_label="研究方向" if zh else "Research area", year_label="发表年份" if zh else "Publication year",
        years="全部年份" if zh else "All years", down=icon("down"), search_icon=icon("search"),
        options="".join(f"<option>{year}</option>" for year in years),
        search="搜索项目、作者或会议" if zh else "Search projects", reset="清除筛选" if zh else "Clear filters",
        empty="没有匹配的项目。试试其他关键词或清除筛选。" if zh else "No matching projects. Try another keyword or clear the filters.",
        cards="".join(make_card(p, home, zh) for p in projects), papers="".join(papers),
        resources="综述与资源" if zh else "Surveys & Resources", about="关于实验室" if zh else "About the Lab",
        intro=intro, join="加入我们" if zh else "Join the lab", out=icon("out"),
        recruit=PI + ("recruitment/" if zh else "recruitment_en/"),
        publications="更多论文" if zh else "More publications",
    )


def comparison(p, zh):
    if "comparison" not in p:
        return ""
    chart = p["comparison"]
    source = escape(chart["source"])
    table = ("表 " if zh else "Table ") + str(chart["table"])
    rows = []
    for name, score in [(chart["baseline"], chart["baseline_score"]), (p["name"], chart["score"])]:
        rows.append(f'<div class="chart-row"><span>{escape(name)}</span>'
                    f'<span class="track" aria-hidden="true"><i style="width:{score}%"></i></span>'
                    f'<b>{score}%</b></div>')
    return (f'<figure class="chart"><figcaption>{local(chart, "metric", zh)}'
            f'<a href="{source}">{table} {icon("out")}</a></figcaption>{"".join(rows)}</figure>')


def project_html(p, home, zh):
    links = [("paper", "Paper", "论文", "paper"), ("code", "Code", "代码", "github"),
             ("data", "Data", "数据", "link"), ("demo", "Demo", "演示", "link")]
    return template(
        "project", home=home, projects="研究项目" if zh else "All projects", back=icon("back"),
        title=escape(p["title"]), venue=venue(p),
        authors=", ".join(f"<span>{escape(a)}</span>" for a in p["authors"]), chart=comparison(p, zh),
        links="".join(link(p[key], cn if zh else en, symbol) for key, en, cn, symbol in links if key in p),
        cover=p["cover"], method=local(p, "method", zh), results=local(p, "results", zh),
        approach="研究方法" if zh else "Approach", findings="主要发现" if zh else "Key findings",
        copy_icon=icon("copy"), copy="复制" if zh else "Copy", ok="已复制" if zh else "Copied",
        manual="请手动复制" if zh else "Select and copy", bib=escape(citation(p)),
    )


def write_page(zh, subpath, content, title, description, cover):
    home = "/zh/" if zh else "/"
    target = home + subpath
    other = ("/" if zh else "/zh/") + subpath
    html = template(
        "base", origin=ORIGIN, home=home, path=target, en_path="/" + subpath, zh_path="/zh/" + subpath,
        other=other, lang="zh-Hans" if zh else "en", other_lang="en" if zh else "zh-Hans",
        language="EN" if zh else "中文", title=escape(title), description=description,
        cover=cover, content=content, nav="导航" if zh else "Navigation", skip="跳到正文" if zh else "Skip to content",
        projects="研究项目" if zh else "Projects", resources="资源" if zh else "Resources",
        about="关于我们" if zh else "About", contribute="提交项目" if zh else "Submit a project",
        github=icon("github"), globe=icon("globe"), out=icon("out"), menu=icon("menu"), close=icon("close"),
    )
    directory = OUT / target.lstrip("/")
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "index.html").write_text(html, encoding="utf-8")
    return ORIGIN + target


def build():
    projects = load_projects()
    resources = tomllib.loads((ROOT / "resources.toml").read_text(encoding="utf-8"))["resources"]
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / "assets" / "covers").mkdir(exist_ok=True)
    for p in projects:
        if p["source"]:
            shutil.copyfile(p["source"], OUT / p["cover"].lstrip("/"))
    urls = []
    for zh in (False, True):
        home = "/zh/" if zh else "/"
        title = "DIGAI Lab · 香港科技大学（广州）" if zh else "DIGAI Lab · HKUST(GZ)"
        desc = ("香港科技大学（广州）数据智能与几何人工智能实验室的研究项目、论文和代码。" if zh else
                "Research projects, papers and code from the Data Intelligence and Geometric AI Laboratory at HKUST(GZ).")
        urls.append(write_page(zh, "", home_html(projects, resources, home, zh), title, desc, "/assets/surface.webp"))
        for p in projects:
            if "page" not in p:
                urls.append(write_page(zh, f"projects/{p['slug']}/", project_html(p, home, zh),
                                       p["name"] + " · DIGAI Lab", local(p, "summary", zh), p["cover"]))
    (OUT / "sitemap.txt").write_text("\n".join(urls) + "\n")
    (OUT / "robots.txt").write_text(f"Sitemap: {ORIGIN}/sitemap.txt\n")
    print(f"Built {len(urls)} pages from {len(projects)} projects and {len(resources)} surveys")


if __name__ == "__main__":
    build()
