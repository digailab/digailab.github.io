"""Build both language editions with the Python 3.11+ standard library."""

from html import escape
from pathlib import Path
import re
import shutil
from string import Template
import tomllib
from urllib.parse import urlsplit
from xml.etree import ElementTree

from paper_markdown import render

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "_site"
ORIGIN = "https://digailab.github.io"
GITHUB = "https://github.com/digailab"
PI = "https://yangmenglinsite.github.io/"
TOPICS = tomllib.loads((ROOT / "research.toml").read_text(encoding="utf-8"))
REQUIRED = {"name", "title", "authors", "year", "venue", "paper", "topics", "summary"}
HOSTED = {"method", "results", "booktitle"}
RESOURCE_LINKS = {"code", "related_code", "restricted_code", "reading_list"}
OPTIONAL = {"page", "demo", "data", "distinction", "bibtex", "comparison", "doi", "pages",
            "method_zh", "results_zh", "summary_zh"}


def valid_url(value):
    url = urlsplit(value)
    return (url.scheme == "https" and url.hostname and not url.username
            and not re.search(r'[\s\\<>"]', value))


CREDITS = {"affiliations", "author_affiliations", "corresponding", "equal_contribution"}
OPTIONAL |= CREDITS | RESOURCE_LINKS | {"arxiv", "pdf", "website"}


def validate_credits(p):
    def indices(items, size):
        return (isinstance(items, list) and items and
                all(type(i) is int and 1 <= i <= size for i in items))

    for field in ("corresponding", "equal_contribution"):
        if field in p and not indices(p[field], len(p["authors"])):
            raise ValueError(f"Use 1-based author numbers in {field}")
    if "affiliations" in p or "author_affiliations" in p:
        orgs = p.get("affiliations")
        refs = p.get("author_affiliations")
        if (not isinstance(orgs, list) or not all(isinstance(n, str) and n.strip() for n in orgs)
                or not isinstance(refs, list) or len(refs) != len(p["authors"])
                or not all(indices(entry, len(orgs)) for entry in refs)):
            raise ValueError("Give each author a list of 1-based affiliation numbers")


def validate(p, slug, markdown=False):
    if not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"Invalid project directory {slug!r}")
    required = REQUIRED
    if "page" not in p:
        required = REQUIRED | ({"booktitle"} if markdown else HOSTED)
    if markdown and "page" in p:
        raise ValueError(f"{slug} cannot use both an external page and page.md")
    missing = required - p.keys()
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
    for field in p.keys() - CREDITS - {"authors", "topics", "year", "comparison"}:
        if not isinstance(p[field], str) or not p[field].strip():
            raise ValueError(f"{slug} needs text for {field}")
    if type(p["year"]) is not int or not 1900 <= p["year"] <= 2100:
        raise ValueError(f"{slug} needs a four-digit year")
    for field in ("authors", "topics"):
        items = p[field]
        if not isinstance(items, list) or not items or not all(
                isinstance(x, str) and x.strip() for x in items):
            raise ValueError(f"{slug} needs a nonempty list for {field}")
    validate_credits(p)
    if set(p["topics"]) - TOPICS.keys():
        raise ValueError(f"{slug} has an unknown topic")
    if len(p.keys() & RESOURCE_LINKS) > 1:
        raise ValueError(f"{slug}: choose one code or reading list link")
    for field in p.keys() & (RESOURCE_LINKS | {"paper", "demo", "data", "page", "arxiv", "pdf", "website"}):
        if not valid_url(p[field]):
            raise ValueError(f"{slug} needs an HTTPS address for {field}")


def read_document(path):
    """Read a plain article or a single-file paper with TOML front matter."""
    if path.is_symlink():
        raise ValueError(f"Use a local Markdown file: {path}")
    text = path.read_text(encoding="utf-8-sig")
    if not text.startswith("+++\n"):
        return None, text
    header, closing, body = text[4:].partition("\n+++\n")
    if not closing or path.name != "page.md":
        raise ValueError(f"Use a closed +++ metadata block only in page.md: {path}")
    return tomllib.loads(header), body


def load_projects():
    projects = []
    for folder in sorted((ROOT / "projects").iterdir()):
        if not folder.is_dir():
            continue
        slug = folder.name
        path = folder / "project.toml"
        if folder.is_symlink() or path.is_symlink():
            raise ValueError(f"Use local project files: {folder}")
        article = folder / "page.md"
        markdown = article.is_file()
        project = read_document(article)[0] if markdown else None
        if project is not None and path.exists():
            raise ValueError(f"{slug}: keep metadata in either page.md or project.toml")
        if project is None:
            if not path.is_file():
                raise ValueError(f"{slug}: missing +++ metadata block or project.toml")
            project = tomllib.loads(path.read_text(encoding="utf-8"))
        if not markdown and (folder / "page.zh.md").exists():
            raise ValueError(f"{slug} needs page.md alongside page.zh.md")
        validate(project, slug, markdown)
        if any(old["paper"] == project["paper"] for old in projects):
            raise ValueError(f"Duplicate paper in {slug}")
        covers = [f for f in folder.glob("cover.*") if f.suffix in (".webp", ".jpg", ".png")]
        if len(covers) > 1 or any(f.is_symlink() or not f.is_file() for f in covers):
            raise ValueError(f"Check the cover file in {slug}")
        cover = "/assets/covers/" + slug + covers[0].suffix if covers else "/assets/surface.webp"
        projects.append(dict(project, slug=slug, cover=cover, source=covers[0] if covers else None,
                             markdown=markdown))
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


def publication_button(p):
    if "pdf" not in p and "/poster/" in p["paper"]:
        return ("paper", "Poster", "海报", "paper")
    return ("pdf" if "pdf" in p else "paper", "Paper", "论文", "paper")


def code_button(p):
    if "restricted_code" in p:
        return ("restricted_code", "Private code", "代码（需授权）", "lock")
    if "related_code" in p:
        return ("related_code", "Related code", "相关代码", "github")
    if "reading_list" in p:
        return ("reading_list", "Reading list", "论文列表", "github")
    url = urlsplit(p.get("code", ""))
    if url.path.lower().endswith(".zip"):
        return ("code", "Code (ZIP)", "代码包", "link")
    return ("code", "Code", "代码", "github" if url.hostname == "github.com" else "link")


def make_card(p, home, zh, pinned=False, display=None):
    display = display or {}
    name = display.get("name", p["name"])
    caption = display.get("title", p["title"].removeprefix(name + ": "))
    alias = name if name.casefold() not in p["title"].casefold() else ""
    tag = f'<span class="project-alias">{escape(alias)}</span>' if alias else ""
    if "tag" in display:
        tag += f'<span class="focus-tag">{local(display, "tag", zh)}</span>'
    description = local(p, "summary", zh)
    marker = ""
    if pinned:
        label = "置顶" if zh else "Pinned"
        marker = f'<span class="pinned">{icon("pin")}<span>{label}</span></span>'

    target = p.get("page", f"{home}projects/{p['slug']}/")
    # Separate fields so a match cannot span the end of a slug and the start of a title.
    search = " | ".join([name, caption, display.get("title_zh", ""), display.get("tag", ""),
                         display.get("tag_zh", ""), p["name"], p["slug"], p["title"],
                         *p["authors"], f"{p['venue']} {p['year']}", p.get("distinction", ""),
                         p["summary"], p.get("summary_zh", "")])
    _, en, cn, glyph = publication_button(p)
    links = link(p["paper"], cn if zh else en, glyph)
    key, en, cn, glyph = code_button(p)
    if key == "restricted_code" and "page" not in p:
        links += link(target + "#resources", "代码访问" if zh else "Code access", glyph)
    elif key in p:
        links += link(p[key], cn if zh else en, glyph)
    elif urlsplit(p.get("website", "")).hostname == "github.com":
        links += link(p["website"], "项目仓库" if zh else "Repository", "github")
    return f"""
    <article class="card" data-topics="{' '.join(p['topics'])}" data-year="{p['year']}" data-search="{escape(search)}">
      <a class="visual" href="{escape(target)}" tabindex="-1" aria-hidden="true">
        <img src="{p['cover']}" alt="" width="1200" height="580" loading="lazy">
      </a>
      <div class="info">
        <div class="metadata">{marker}{venue(p)}{tag}</div>
        <h3 lang="en"><a href="{escape(target)}">{escape(p['title'])}</a></h3>
        <p><strong lang="en">TL;DR</strong> {description}</p>
        <div class="actions">{links}</div>
      </div>
    </article>"""


def homepage_settings():
    config = ROOT / "pinned.toml"
    return tomllib.loads(config.read_text(encoding="utf-8")) if config.exists() else {}


def carousel(projects, home, zh, settings):
    projects_by_slug = {p["slug"]: p for p in projects}
    selected = settings.get("carousel", [])
    if (not isinstance(selected, list) or (selected and len(selected) != 4)
            or any(not isinstance(s, str) or s not in projects_by_slug for s in selected)
            or len(set(selected)) != len(selected)):
        raise ValueError("pinned.toml carousel needs four distinct project directory names")

    title = "数据智能与<br>几何人工智能实验室" if zh else "Data Intelligence<br><em>&amp;</em> Geometric AI"
    summary = ("我们研究智能体如何从经验中学习、语言模型如何推理，以及如何用几何方法组织和检索知识。"
               if zh else "We study how AI systems learn from experience, reason through problems, and find relevant evidence.")
    slides = [(title, summary, "DIGAI Lab <span>/</span> HKUST(GZ)", "/assets/terrain.webp",
               "#research", "探索研究方向" if zh else "Explore research")]
    for slug in selected:
        p = projects_by_slug[slug]
        label = settings.get("cards", {}).get(slug, {}).get("name", p["name"])
        slides.append((escape(label), local(p, "summary", zh), venue(p),
                       p.get("hero", p["cover"]), escape(p.get("page", f"{home}projects/{slug}/")),
                       "查看项目" if zh else "View project"))

    markup = []
    for i, (headline, text, kicker, src, url, action) in enumerate(slides):
        heading = "h2" if i else "h1"
        hidden = " hidden" if i else ""
        image_style = 'class="feature-art" loading="lazy"' if i else 'class="terrain" fetchpriority="high"'
        description = "轮播内容" if zh else "slide"
        markup.append(f"""
    <div class="slide" role="group" aria-roledescription="{description}" aria-label="{i+1} / {len(slides)}"{hidden}>
      <img {image_style} src="{src}" alt="" draggable="false">
      <div class="wrap">
        <div class="headline">
          <p class="eyebrow">{kicker}</p>
          <{heading}>{headline}</{heading}>
          <p class="mission">{text}</p>
          <a class="slide-link" href="{url}">{action} {icon("arrow")}</a>
        </div>
      </div>
    </div>""")
    return "".join(markup), len(slides)


def project_cards(projects, home, zh, data=None):
    if data is None:
        data = homepage_settings()
    groups = data.get("groups", [data])
    labels = data.get("cards", {})
    remaining = {p["slug"]: p for p in projects}
    cards = []
    for group in groups:
        pins = group.get("projects", [])
        if not isinstance(pins, list) or not all(isinstance(s, str) for s in pins):
            raise ValueError("pinned.toml expects a list of project directory names")
        if pins and "title" in group:
            cards.append(f'<h3 class="group-title">{local(group, "title", zh)}</h3>')
        for slug in pins:
            if slug not in remaining:
                raise ValueError(f"Unknown or duplicate project in pinned.toml: {slug}")
            cards.append(make_card(remaining.pop(slug), home, zh, pinned=True, display=labels.get(slug)))
    cards.extend(make_card(p, home, zh) for p in remaining.values())
    return "".join(cards)


def home_html(projects, resources, home, zh):
    areas = []
    labels = {"": "全部" if zh else "All"}
    related = "查看相关项目" if zh else "View related projects"
    for topic, area in TOPICS.items():
        if not re.fullmatch("[a-z0-9-]+", topic):
            raise ValueError(f"Invalid research key: {topic}")
        labels[topic] = local(area, "filter", zh)
        name = local(area, "name", zh)
        expanded = " open" if not areas else ""
        areas.append(f"""
        <details class="area" name="research-areas"{expanded}>
          <summary>
            <img src="/assets/research/{topic}.webp" width="840" height="564" alt="">
            <span>{name}</span>
          </summary>
          <div class="area-body">
            <p>{local(area, "text", zh)}</p>
            <a data-area="{topic}" href="{home}?topic={topic}#projects" aria-label="{name} · {related}">
              {related} {icon("arrow")}
            </a>
          </div>
        </details>""")
    buttons = []
    for key, label in labels.items():
        hint = local(TOPICS[key], "name", zh) if key else label
        tooltip = f' data-tip="{hint}"' if hint != label else ""
        buttons.append(
            f'<button type="button" role="tab" id="topic-{key or "all"}" data-topic="{key}" '
            f'aria-controls="project-results" aria-selected="{str(not key).lower()}" '
            f'tabindex="{-1 if key else 0}"{tooltip}>{label}</button>'
        )
    settings = homepage_settings()
    slides, slide_total = carousel(projects, home, zh, settings)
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
    intro = (f"数据智能与几何人工智能实验室（DIGAI Lab）隶属香港科技大学（广州）人工智能学域，由{pi}教授带领。"
             if zh else
             f"{pi} leads the Data Intelligence and Geometric AI Laboratory (DIGAI Lab) in the "
             "Artificial Intelligence Thrust at The Hong Kong University of Science and Technology (Guangzhou).")
    return template(
        "home", home=home, slides=slides, slide_total=slide_total,
        hero_label="实验室与精选项目" if zh else "Lab and featured projects",
        carousel_label="轮播" if zh else "carousel", allow_many="允许同时展开" if zh else "Open multiple areas",
        previous="上一张" if zh else "Previous slide", next="下一张" if zh else "Next slide",
        areas="".join(areas), areas_title="研究方向" if zh else "Research Areas",
        arrow=icon("arrow"), view_all="所有项目" if zh else "All projects",
        pager="项目分页" if zh else "Project pages",
        total=len(projects), research="研究项目" if zh else "Research Projects", buttons="".join(buttons),
        topic_label="研究方向" if zh else "Research area", year_label="发表年份" if zh else "Publication year",
        years="全部年份" if zh else "All years", down=icon("down"), search_icon=icon("search"),
        options="".join(f"<option>{year}</option>" for year in years),
        search="搜索项目、作者或会议" if zh else "Search projects", reset="清除筛选" if zh else "Clear filters",
        empty="没有匹配的项目。试试其他关键词或清除筛选。" if zh else "No matching projects. Try another keyword or clear the filters.",
        cards=project_cards(projects, home, zh, settings), papers="".join(papers),
        resources="综述与资源" if zh else "Surveys & Resources", about="关于实验室" if zh else "About the Lab",
        intro=intro, join="加入我们" if zh else "Join the lab",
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


def credits(p, zh):
    authors = []
    for i, name in enumerate(p["authors"], 1):
        refs = []
        if "author_affiliations" in p:
            refs = list(map(str, p["author_affiliations"][i-1]))
        if i in p.get("equal_contribution", []):
            refs.append("†")
        if i in p.get("corresponding", []):
            refs.append("*")
        marker = f'<sup>{",".join(refs)}</sup>' if refs else ""
        comma = "," if i < len(p["authors"]) else ""
        authors.append(f'<span>{escape(name)}{marker}{comma}</span>')
    orgs = [f'<span><sup>{i}</sup>{escape(name)}</span>'
            for i, name in enumerate(p.get("affiliations", []), 1)]
    if p.get("equal_contribution"):
        orgs.append("<span><sup>†</sup>" + ("共同贡献" if zh else "Equal contribution") + "</span>")
    if p.get("corresponding"):
        orgs.append("<span><sup>*</sup>" + ("通讯作者" if zh else "Corresponding author") + "</span>")
    affiliations = '<p class="institutions">' + " ".join(orgs) + "</p>" if orgs else ""
    return " ".join(authors), affiliations


def paper_html(p, home, zh):
    folder = ROOT / "projects" / p["slug"]
    src = folder / "page.zh.md" if zh and (folder / "page.zh.md").exists() else folder / "page.md"
    body, toc = render(read_document(src)[1], folder, p["slug"])
    if "comparison" in p:
        body = body.replace("</section>", comparison(p, zh) + "</section>", 1)
    cite = "引用" if zh else "Citation"
    toc.append(("citation", cite))
    authors, affiliations = credits(p, zh)
    website = (("website", "Repository", "项目仓库", "github")
               if urlsplit(p.get("website", "")).hostname == "github.com"
               else ("website", "Project site", "原项目站", "globe"))
    links = [publication_button(p), code_button(p), ("arxiv", "arXiv", "arXiv", "link"),
             ("data", "Data", "数据", "link"), ("demo", "Demo", "演示", "link"),
             website]
    return template(
        "paper", home=home, hero=p.get("hero", p["cover"]), content=body,
        title_class="wide" if len(p["name"]) > 12 else "",
        name=escape(p["name"]), title=escape(p["title"].removeprefix(p["name"] + ": ")),
        authors=authors, affiliations=affiliations, venue=venue(p),
        links="".join(link(p[key], cn if zh else en, symbol) for key, en, cn, symbol in links if key in p),
        sections="".join(link("#" + anchor, label) for anchor, label in toc),
        top="回到顶部" if zh else "Back to top", contents="文章目录" if zh else "On this page",
        arrow=icon("arrow"), back=icon("back"), out=icon("out"), paper=escape(p["paper"]),
        projects="所有项目" if zh else "All projects", proceedings="正式论文" if zh else "Publication",
        cite="引用" if zh else "Cite", citation_title=cite,
        copy_icon=icon("copy"), copy="复制 BibTeX" if zh else "Copy BibTeX", ok="已复制" if zh else "Copied",
        manual="请手动复制" if zh else "Select and copy", bib=escape(citation(p)),
    )


def project_html(p, home, zh):
    if p.get("markdown"):
        return paper_html(p, home, zh)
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


def write_page(zh, subpath, content, title, description, cover, markdown=False):
    home = "/zh/" if zh else "/"
    target = home + subpath
    other = ("/" if zh else "/zh/") + subpath
    extras = ""
    if markdown:
        extras = ('  <link rel="stylesheet" href="/assets/paper.css">\n'
                  '  <script defer src="/assets/paper.js"></script>\n')
    html = template(
        "base", paper_assets=extras, origin=ORIGIN, home=home, path=target, en_path="/" + subpath, zh_path="/zh/" + subpath,
        other=other, lang="zh-Hans" if zh else "en", other_lang="en" if zh else "zh-Hans",
        language="EN" if zh else "中文", title=escape(title), description=description,
        cover=cover, content=content, nav="导航" if zh else "Navigation", skip="跳到正文" if zh else "Skip to content",
        research_nav="研究方向" if zh else "Research",
        projects="研究项目" if zh else "Projects", resources="资源" if zh else "Resources",
        about="关于我们" if zh else "About", contribute="提交项目" if zh else "Submit a project",
        github_tip="在 GitHub 查看实验室项目" if zh else "Browse our GitHub repositories",
        language_tip="Switch to English" if zh else "切换至中文",
        github=icon("github"), globe=icon("globe"), menu=icon("menu"), close=icon("close"),
    )
    directory = OUT / target.lstrip("/")
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "index.html").write_text(html, encoding="utf-8")
    return ORIGIN + target


def check_diagram(path):
    # Standalone SVGs are addressable on the same origin as the site.
    root = ElementTree.parse(path).getroot()
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError(f"Expected an SVG drawing: {path}")
    for node in root.iter():
        tag = node.tag.split("}")[-1].lower()
        if tag in {"script", "foreignobject", "animate", "animatetransform", "set", "iframe"}:
            raise ValueError(f"Use static SVG elements in {path}")
        for key, value in node.attrib.items():
            attr = key.split("}")[-1].lower()
            if attr.startswith("on") or (attr in {"href", "src"} and not value.startswith("#")):
                raise ValueError(f"Use local references and no event handlers in {path}")


def publish_art(p):
    # English and Chinese pages both use /projects/<slug>/ for their illustrations.
    folder = ROOT / "projects" / p["slug"]
    dst = OUT / "projects" / p["slug"]
    if folder.is_symlink() or (folder / "assets").is_symlink():
        raise ValueError(f"Symlinked project assets in {folder}")
    for image in [folder / "hero.webp", *(folder / "assets").glob("*")]:
        if not image.exists() or image.suffix not in (".webp", ".png", ".jpg", ".svg"):
            continue
        if image.is_symlink() or not image.is_file():
            raise ValueError(f"Expected a regular illustration file: {image}")
        if image.suffix == ".svg":
            check_diagram(image)
        target = dst / image.relative_to(folder)
        target.parent.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(image, target)
        if image.name == "hero.webp" and image.parent == folder:
            p["hero"] = "/" + str(target.relative_to(OUT))


def build():
    projects = load_projects()
    resources = tomllib.loads((ROOT / "resources.toml").read_text(encoding="utf-8"))["resources"]
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / "assets" / "covers").mkdir(exist_ok=True)
    for p in projects:
        if p["markdown"]:
            publish_art(p)
        if p["source"]:
            shutil.copyfile(p["source"], OUT / p["cover"].lstrip("/"))
    urls = []
    for zh in (False, True):
        home = "/zh/" if zh else "/"
        title = "DIGAI Lab · 香港科技大学（广州）" if zh else "DIGAI Lab · HKUST(GZ)"
        desc = ("香港科技大学（广州）数据智能与几何人工智能实验室研究智能体世界模型、大语言模型、检索与推荐和几何学习。" if zh else
                "DIGAI Lab at HKUST(GZ) studies agentic world models, large language models, retrieval and recommendation, and geometric learning.")
        urls.append(write_page(zh, "", home_html(projects, resources, home, zh), title, desc, "/assets/terrain.webp"))
        for p in projects:
            if "page" not in p:
                urls.append(write_page(zh, f"projects/{p['slug']}/", project_html(p, home, zh),
                                       p["name"] + " · DIGAI Lab", local(p, "summary", zh), p.get("hero", p["cover"]), p["markdown"]))
    (OUT / "sitemap.txt").write_text("\n".join(urls) + "\n")
    (OUT / "robots.txt").write_text(f"Sitemap: {ORIGIN}/sitemap.txt\n")
    print(f"Built {len(urls)} pages from {len(projects)} projects and {len(resources)} surveys")


if __name__ == "__main__":
    build()
