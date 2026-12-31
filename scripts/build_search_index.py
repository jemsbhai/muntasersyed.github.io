#!/usr/bin/env python3
"""Generate a first-party search index from canonical public HTML."""
import json
from pathlib import Path
import re
from urllib.parse import quote

from validate_site import Document, Element

ROOT = Path(__file__).resolve().parents[1]
PAGES = {
    "research": "Paper", "software": "Software", "projects": "Project",
    "speaking": "Talk", "media": "Media", "about": "Page",
    "hashrope": "Software", "pollard": "Software", "artifacts": "Artifact",
}
ENTRY_CLASSES = {"catalog-item", "artifact-card", "module", "timeline-item",
                 "record-card", "software-feature"}
HEADINGS = {"h1", "h2", "h3", "h4", "h5"}
WRAPPERS = {"module-head", "catalog-item-head", "section-head"}


def children(node):
    return (x for x in node.content if isinstance(x, Element))


def first_heading(node):
    for child in children(node):
        if child.tag in HEADINGS:
            return child
        if WRAPPERS.intersection(child.attrs.get("class", "").split()) or (
            node.has_class("timeline-item") and child.tag == "div"
        ):
            found = next((e for e in walk(child) if e.tag in HEADINGS), None)
            if found is not None:
                return found
    return None


def walk(node):
    yield node
    for child in children(node):
        yield from walk(child)


def clean(value):
    return " ".join(value.split())


def extract(root):
    rows = {}
    for page, kind in PAGES.items():
        doc = Document((root / f"{page}.html").read_text(encoding="utf-8"))
        main, = doc.find("main")
        anchors = {e.attrs["id"] for e in doc.elements if e.attrs.get("id")}

        def record(title, path, category, snippet, keywords):
            if title:
                rows.setdefault((title.casefold(), path, category), {
                    "title": title, "url": path, "type": category,
                    "snippet": snippet, "keywords": keywords,
                })

        def visit(node, anchor=""):
            if "hidden" in node.attrs or node.tag in {"script", "nav", "noscript", "template"}:
                return
            classes = set(node.attrs.get("class", "").split())
            anchor = node.attrs.get("id") or anchor
            label = node.attrs.get("aria-labelledby", "")
            if not node.attrs.get("id") and label in anchors:
                anchor = label
            heading = first_heading(node)
            if heading is not None and (
                classes.intersection(ENTRY_CLASSES) or node.tag in {"article", "section"}
            ):
                target = node.attrs.get("id") or heading.attrs.get("id") or anchor
                path = f"/{page}.html" + (f"#{quote(target, safe='-_.')}" if target else "")
                category = kind
                if page == "software" and "artifact-card" in classes:
                    category = "Demo"
                if page == "research" and "catalog-item" not in classes:
                    category = "Page"
                if page == "speaking" and heading.tag == "h2":
                    category = "Page"
                paras = [clean(e.text()) for e in children(node) if e.tag == "p"]
                context = [clean(e.text()) for e in children(node)
                           if e.tag == "time" or e.has_class("record-index")]
                # Timeline cards wrap their title, date details and summaries once.
                if "timeline-item" in classes:
                    for wrapper in children(node):
                        if wrapper.tag == "div":
                            paras.extend(clean(e.text()) for e in children(wrapper) if e.tag == "p")
                text = clean(" ".join(paras))
                snippet = text[:210].rsplit(" ", 1)[0] + "…" if len(text) > 210 else text
                title = clean(heading.text())
                if target == "ignite-the-holidays-2026":
                    context.append("Ignite the Holidays ComboQR MultiSpecQR StegaQR")
                record(title, path, category, snippet, clean(" ".join(context + paras))[:950])
                if page == "software" and target in {"multispecqr", "stegaqr"}:
                    studio = {"multispecqr": "MultiSpecQR Studio", "stegaqr": "StegaQR Studio"}[target]
                    if any(e.tag == "a" and clean(e.text()) == "Open Studio" for e in walk(node)):
                        record(studio, path, "Demo", "Open the browser studio from the software entry.", "")
            for child in children(node):
                visit(child, anchor)

        meta = doc.find("meta", name="description")[0].attrs["content"]
        heading = clean(doc.find("h1")[0].text())
        record(heading, f"/{page}.html", "Page", meta, page)
        visit(main)
    return list(rows.values())


def generated_search_index(root):
    rows = extract(root)
    return root / "assets/search-index.json", json.dumps(
        rows, ensure_ascii=False, separators=(",", ":")
    ) + "\n"
