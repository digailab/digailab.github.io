"""Small, HTML-free Markdown dialect for project pages. See CONTRIBUTING.md."""

from collections import deque
from html import escape
from pathlib import Path
import re
import struct
from urllib.parse import urlsplit


_RESERVED = {"citation", "nav", "main", "copy", "top"}
_INLINE = re.compile(r"`[^`\n]+`|\*\*[^*\n]+\*\*|\*[^*\n]+\*|!?\[[^\]\n]*\]\([^\n)]*\)")
_IMAGE = re.compile(r'!\[([^\]]+)\]\((\S+?)(?:\s+"([^"]+)")?\)')
_TABLE = re.compile(r"\[([^\]]+)\]\((tables/[^)]+)\)")
_BULLET = re.compile(r"[-*+]\s+")
_NUMBER = re.compile(r"\d+\.\s+")
_PATHS = {
    "image": re.compile(r"assets/[A-Za-z0-9][\w-]*\.(?:webp|png|jpg|svg)", re.ASCII),
    "table": re.compile(r"tables/[A-Za-z0-9][\w-]*\.md", re.ASCII),
}


def _inline(text):
    parts = []
    end = 0
    for match in _INLINE.finditer(text):
        parts.append(escape(text[end:match.start()]))
        end = match.end()
        token = match[0]
        if token.startswith("["):
            label, url = token[1:-1].split("](", 1)
            parsed = urlsplit(url)
            if (not label.strip() or parsed.scheme != "https" or not parsed.hostname
                    or parsed.username is not None or re.search(r'[\s\x00-\x1f\\<>"]', url)):
                raise ValueError(f"Use a labeled HTTPS link: {token}")
            parts.append(f'<a href="{escape(url)}">{escape(label)}</a>')
        elif token.startswith("!"):
            raise ValueError("Put each project image on its own line")
        else:
            n = 2 if token.startswith("**") else 1
            tag = {"`": "code", "*": "em", "**": "strong"}[token[:n]]
            parts.append(f"<{tag}>{escape(token[n:-n])}</{tag}>")
    parts.append(escape(text[end:]))
    return "".join(parts)


def _file(folder, ref, kind):
    path = folder / ref
    if (not _PATHS[kind].fullmatch(ref) or folder.is_symlink()
            or path.parent.is_symlink() or path.is_symlink() or not path.is_file()):
        raise ValueError(f"Invalid or missing project {kind}: {ref}")
    return path


def _figure_size(path):
    """Reserve space for lazy PNG figures so deep links land on the intended section."""
    if path.suffix != ".png":
        return ""
    with path.open("rb") as image:
        header = image.read(24)
    if len(header) != 24 or not header.startswith(b"\x89PNG\r\n\x1a\n") or header[12:16] != b"IHDR":
        return ""
    width, height = struct.unpack(">II", header[16:])
    return f' width="{width}" height="{height}"'


def _table(lines):
    rows = [line.strip().removeprefix("|").removesuffix("|").split("|")
            for line in lines if line.strip()]
    if (len(rows) < 3 or any(len(row) != len(rows[0]) for row in rows)
            or not all(re.fullmatch(r":?-{3,}:?", col.strip()) for col in rows[1])):
        raise ValueError("Expected a Markdown header, separator and data rows of equal width")

    def row_html(cells, tag):
        return "<tr>" + "".join(f"<{tag}>{_inline(c.strip())}</{tag}>" for c in cells) + "</tr>"

    body = "".join(row_html(row, "td") for row in rows[2:])
    return ('<div class="table-scroll" tabindex="0"><table>'
            f'<thead>{row_html(rows[0], "th")}</thead><tbody>{body}</tbody></table></div>')


def _block(line):
    if line in ("##", "###"):
        raise ValueError("A heading needs a title")
    for prefix in ("## ", "### ", "```", "![", "|", ">"):
        if line.startswith(prefix):
            return prefix.strip()
    if _TABLE.fullmatch(line):
        return "embed"
    if _BULLET.match(line):
        return "ul"
    if _NUMBER.match(line):
        return "ol"
    return "p"


def render(text: str, folder: Path, slug: str) -> tuple[str, list[tuple[str, str]]]:
    """Return section HTML and (anchor, plain heading) pairs in document order."""
    lines = deque(text.strip().splitlines())
    if not lines or not lines[0].startswith("## "):
        raise ValueError("Start the project page with a ## heading")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        raise ValueError(f"Invalid project slug: {slug}")
    toc = []
    used = _RESERVED.copy()
    html = []
    while lines:
        line = lines.popleft().strip()
        if not line:
            continue
        kind = _block(line)
        if kind == "##":
            label, marker, suffix = line[3:].partition("{#")
            label = label.strip()
            anchor = suffix.removesuffix("}") if marker else f"section-{len(toc) + 1}"
            if (not label or (marker and not suffix.endswith("}")) or anchor in used
                    or not re.fullmatch(r"[a-z0-9-]+", anchor)):
                raise ValueError(f"Invalid or duplicate section heading: {line}")
            if toc:
                html.append("</section>")
            toc.append((anchor, label))
            used.add(anchor)
            html.append(f'<section id="{anchor}"><h2>{escape(label)}</h2>')
        elif kind == "###":
            html.append(f"<h3>{_inline(line[4:])}</h3>")
        elif kind == "```":
            code = []
            while lines and lines[0].strip() != "```":
                code.append(lines.popleft())
            if not lines:
                raise ValueError("Unclosed fenced code block")
            lines.popleft()
            html.append("<pre><code>" + escape("\n".join(code)) + "</code></pre>")
        elif kind == "![":
            image = _IMAGE.fullmatch(line)
            if not image or not image[1].strip():
                raise ValueError(f"Expected a local image with alt text: {line}")
            alt, src, caption = image.groups()
            size = _figure_size(_file(folder, src, "image"))
            note = f"<figcaption>{_inline(caption)}</figcaption>" if caption else ""
            html.append(f'<figure><img loading="lazy" alt="{escape(alt)}" '
                        f'src="/projects/{slug}/{src}"{size}>{note}</figure>')
        elif kind == "embed":
            label, ref = _TABLE.fullmatch(line).groups()
            if not label.strip():
                raise ValueError("A linked table needs a caption")
            table = _file(folder, ref, "table").read_text(encoding="utf-8")
            html.append(f'<figure class="results-table" data-table="{Path(ref).stem}"><figcaption>{_inline(label)}</figcaption>'
                        f'{_table(table.splitlines())}</figure>')
        else:
            block = [line]
            while lines and lines[0].strip() and _block(lines[0].strip()) == kind:
                block.append(lines.popleft().strip())
            if kind == "|":
                html.append(_table(block))
            elif kind in ("ol", "ul"):
                prefix = _NUMBER if kind == "ol" else _BULLET
                items = "".join(f"<li>{_inline(prefix.sub('', item, count=1))}</li>" for item in block)
                html.append(f"<{kind}>{items}</{kind}>")
            elif kind == ">":
                body = _inline(" ".join(row[1:].strip() for row in block))
                html.append(f"<blockquote><p>{body}</p></blockquote>")
            else:
                html.append(f'<p>{_inline(" ".join(block))}</p>')
    html.append("</section>")
    article = "\n".join(html)
    # Two consecutive illustrations share one desktop row, in reading order.
    article = re.sub(r"(<figure><img [^\n]*?</figure>\n<figure><img [^\n]*?</figure>)",
                     r'<div class="figure-pair">\1</div>', article)
    return article, toc
