#!/usr/bin/env python3
"""
build.py
========
Builds index.html from the content files and the page template:

    data/content/*.yaml, *.md      the text of the page (edit these)
    src/index.html                 the page structure (layout)
    src/page-style.css             the look of the page
    src/news-archive-toggle.js     opening and closing the news archive

Publications and presentations come from the BibTeX files via build_publications.py.
If those files cannot be read (for example because OneDrive is not available), the
lists from the previous build in generated/ are used instead.

Usage (from the site folder):
    python src/build.py
"""

import datetime
import pathlib
import re

import jinja2
import markdown
import yaml
from markupsafe import Markup

SRC = pathlib.Path(__file__).resolve().parent
ROOT = SRC.parent  # the site folder
CONTENT = ROOT / "data" / "content"
GENERATED = ROOT / "generated"
OUTPUT = ROOT / "index.html"


def load_yaml(name: str):
    return yaml.safe_load((CONTENT / name).read_text(encoding="utf-8"))


def md(text: str) -> Markup:
    """Markdown block (paragraphs, lists) -> HTML."""
    return Markup(markdown.markdown(text or ""))


def md_inline(text: str) -> Markup:
    """Markdown for a single line of text -> HTML without the surrounding <p>."""
    html = markdown.markdown(str(text or ""))
    match = re.fullmatch(r"<p>(.*)</p>", html, flags=re.S)
    return Markup(match.group(1) if match else html)


# Files in data/ that were moved or renamed. The BibTeX files may still use the old
# address; links to them are corrected here. Once the BibTeX url fields use the new
# paths, entries can be deleted from this table.
MOVED_FILES = {
    "data/2013-06-25_Ehrhardt_AIP2013.pdf": "data/posters/201306_AIP_Ehrhardt.pdf",
    "data/2016-03-04_Ehrhardt.pdf": "data/posters/201603_Cambridge_Ehrhardt.pdf",
    "data/20170830_Ehrhardt.pdf": "data/posters/201708_Cambridge_Ehrhardt.pdf",
    "data/201902_Ehrhardt.pdf": "data/posters/201902_RUH_Ehrhardt.pdf",
    "data/posters/202301_Ehrhardt_ICMS.pdf": "data/posters/202301_ICMS_Ehrhardt.pdf",
    "data/2014_05_Abstract_IPMS2014_Ehrhardt.pdf": None,  # None = file deleted; its [link] is dropped
    "data/slides/202606_SciCADE_Edinburgh.pdf": "data/slides/202606_SciCADE_Ehrhardt.pdf",
}
SITE_URL = "https://mehrhardt.github.io/"
_reported = set()


def fix_site_links(html: str) -> str:
    """Make links to this site's own files relative and apply MOVED_FILES."""
    def replace(match):
        path = match.group(2)
        if path in MOVED_FILES:
            if path not in _reported:
                _reported.add(path)
                print(f"  BibTeX still links to {path}; using {MOVED_FILES[path]}")
            path = MOVED_FILES[path]
        return f'{match.group(1)}"{path}"'
    site = r'(?:' + re.escape(SITE_URL) + r'|http://mehrhardt\.github\.io/)?'
    for path in [p for p, new in MOVED_FILES.items() if new is None]:
        html, n = re.subn(r'\s*\[<a href="' + site + re.escape(path) + r'">[^<]*</a>\]', "", html)
        if n and path not in _reported:
            _reported.add(path)
            print(f"  BibTeX still links to deleted file {path}; link left out")
    return re.sub(r'(href=)"(?:' + re.escape(SITE_URL) + r'|http://mehrhardt\.github\.io/)(data/[^"]+)"', replace, html)


def publication_lists() -> tuple[str, str]:
    """Rebuild the publication/presentation lists, or fall back to the previous build."""
    try:
        import build_publications
    except (OSError, FileNotFoundError) as error:
        print(f"Note: could not read the BibTeX/CV sources ({error}).")
        print(f"      Using the publication lists from the previous build in {GENERATED.relative_to(ROOT)}/.")
    else:
        build_publications.main()
    return (
        fix_site_links((GENERATED / "publications.html").read_text(encoding="utf-8")),
        fix_site_links((GENERATED / "presentations.html").read_text(encoding="utf-8")),
    )


def news_context(news: dict) -> dict:
    cutoff = news["archive_before"]
    year = lambda item: int(str(item["date"])[-4:])
    recent = [item for item in news["items"] if year(item) >= cutoff]
    archive = [item for item in news["items"] if year(item) < cutoff]
    return {"recent": recent, "archive": archive}


def main() -> None:
    publications, presentations = publication_lists()

    env = jinja2.Environment(
        loader=jinja2.FileSystemLoader(SRC),
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["md"] = md
    env.filters["md_inline"] = md_inline

    page = env.get_template("index.html").render(
        profile=load_yaml("profile.yaml"),
        news=news_context(load_yaml("news.yaml")),
        group=load_yaml("group.yaml"),
        joining=(CONTENT / "joining.md").read_text(encoding="utf-8"),
        cv=load_yaml("cv.yaml"),
        teaching=load_yaml("teaching.yaml"),
        links=load_yaml("links.yaml"),
        publications=publications,
        presentations=presentations,
        year=datetime.date.today().year,
    )
    OUTPUT.write_text(page, encoding="utf-8")
    print(f"Written: {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
