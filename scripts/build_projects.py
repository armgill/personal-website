#!/usr/bin/env python3
"""Build static project rows: python3 scripts/build_projects.py [--check].

Edit data/projects.json, add any proposed images, and rerun this command.
Only the marked project sections in projects.html and index.html are updated.
No packages or browser JavaScript are required.
"""
import argparse
import json
from html import escape
from pathlib import Path
import re
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def image_markup(path, title):
    image = (ROOT / path).resolve()
    if ROOT.resolve() not in image.parents:
        raise ValueError("Images must be inside the website directory")
    if image.is_file():
        return (
            '<img class="portfolio-image" src="' + escape(path, quote=True)
            + '" alt="' + escape(title, quote=True)
            + '" width="180" height="180" loading="lazy" decoding="async">'
        )
    return (
        '<div class="portfolio-image portfolio-image-placeholder" role="img" aria-label="'
        + escape(title + ' — image coming soon', quote=True)
        + '"><span>Image coming soon</span></div>'
    )


def link_markup(url, label):
    if not url:
        return ""
    parsed = urlsplit(url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
        raise ValueError("Project links must be valid HTTPS URLs")
    return '<a href="' + escape(url, quote=True) + '">' + label + '</a>'


def render_project(project, compact=False):
    """One reusable template for both project lists."""
    e = escape
    slug = project["id"]
    heading_id = ("featured-title-" if compact else "project-") + slug
    title = e(project["title"])
    heading = (
        '<a href="projects.html#' + e(slug, quote=True) + '">' + title + '</a>'
        if compact else title
    )
    tags = "".join("<li>" + e(tag) + "</li>" for tag in project["technologies"])
    sections = ""
    for section in project.get("sections", []):
        extra_image = (
            image_markup(section["image"], section["title"])
            if section.get("image") else ""
        )
        sections += (
            '<section class="portfolio-subsection"><h3>' + e(section["title"])
            + '</h3><p>' + e(section["description"]) + '</p>' + extra_image + '</section>'
        )
    if project.get("note"):
        sections += '<p class="portfolio-note">' + e(project["note"]) + '</p>'
    links = "".join([
        link_markup(project.get("github"), "GitHub"),
        link_markup(project.get("demo"), "Live demo"),
    ])
    details = ""
    if not compact:
        details = (
            '<details class="portfolio-more"><summary>Contribution and highlights'
            '<span class="visually-hidden"> for ' + title + '</span></summary>'
            '<div class="portfolio-more-content"><h3>My contribution</h3><p>'
            + e(project["contribution"]) + '</p><h3>Highlight</h3><p>'
            + e(project["highlight"]) + '</p></div></details>'
        )
    return (
        '<article class="portfolio-project" id="' + e(("featured-" if compact else "") + slug, quote=True)
        + '" aria-labelledby="' + e(heading_id, quote=True) + '">'
        + image_markup(project["image"], project["title"])
        + '<div class="portfolio-copy"><h2 id="' + e(heading_id, quote=True) + '">'
        + heading + '</h2><p class="portfolio-year">' + e(project["year"])
        + '</p><p class="portfolio-description">' + e(project["description"])
        + '</p>' + (sections if not compact else "")
        + '<ul class="portfolio-tags" aria-label="Technologies">' + tags + '</ul>'
        + ('<div class="portfolio-links">' + links + '</div>' if links else "")
        + details + '</div></article>'
    )


def replace_section(source, section_pattern, content):
    start = "<!-- PROJECTS:START -->"
    end = "<!-- PROJECTS:END -->"
    block = start + "\n" + content + "\n    " + end
    if start in source and end in source:
        return re.sub(re.escape(start) + r".*?" + re.escape(end),
                      lambda match: block, source, count=1, flags=re.S)
    section = re.search(section_pattern, source, re.S)
    if not section:
        raise ValueError("Could not find the existing project section")
    return source[:section.start()] + block + source[section.end():]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if generated rows are out of date")
    args = parser.parse_args()
    projects = json.loads((ROOT / "data/projects.json").read_text())
    ids = [p["id"] for p in projects]
    if len(ids) != len(set(ids)) or not all(re.fullmatch(r"[a-z0-9-]+", slug) for slug in ids):
        raise ValueError("Project IDs must be unique lowercase slugs")
    pages = [
        ("projects.html", r'<section class="projects-list"[^>]*>.*?</section>',
         '<section class="projects-list" aria-label="Selected projects">\n'
         + "\n".join(render_project(p) for p in projects) + "\n</section>"),
        ("index.html", r'<section id="work"[^>]*>.*?</section>',
         '<section id="work" class="work" aria-label="Selected projects">\n'
         + "\n".join(render_project(p, compact=True) for p in projects[:3])
         + '\n<p class="all-projects-link"><a href="projects.html">View all projects</a></p>\n</section>'),
    ]
    stale = []
    for filename, pattern, content in pages:
        page = ROOT / filename
        source = page.read_text()
        result = replace_section(source, pattern, content)
        if result != source:
            if args.check:
                stale.append(filename)
            else:
                page.write_text(result)
    if stale:
        parser.exit(1, "Rebuild project rows: " + ", ".join(stale) + "\n")
    print(("Checked" if args.check else "Built") + f" {len(projects)} projects and 3 homepage previews.")


if __name__ == "__main__":
    main()
