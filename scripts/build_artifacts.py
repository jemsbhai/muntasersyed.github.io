#!/usr/bin/env python3
"""Render the public artifact catalogue from its reviewed, public-only JSON ledger."""
from pathlib import Path
from html import escape as e
from urllib.parse import urlsplit
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://muntasersyed.com"
URL = BASE + "/artifacts.html"
FILE = ROOT / "artifacts.html"
MANIFEST = ROOT / "artifacts/catalogue.json"
BEGIN = "<!-- ARTIFACTS:BEGIN -->"
END = "<!-- ARTIFACTS:END -->"


def read_manifest():
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    assert data["schema_version"] == 1
    groups = {g["id"] for g in data["groups"]}
    assert len(groups) == len(data["groups"])
    seen = set(groups)
    for a in data["entries"]:
        assert re.fullmatch("[a-z0-9-]+", a["id"]) and a["id"] not in seen, a["id"]
        seen.add(a["id"])
        assert a["group"] in groups and a["links"], a["id"]
        assert all(urlsplit(link["url"]).scheme == "https" for link in a["links"]), a["id"]
        if a.get("hosted"):
            u = urlsplit(a["links"][0]["url"])
            assert u.netloc == "muntasersyed.com" and u.path.startswith("/artifacts/")
            assert hashlib.sha256((ROOT / u.path.lstrip("/")).read_bytes()).hexdigest() == a["sha256"], a["id"]
    return data


def card(a):
    badge = " · ".join([x for x in (a.get("date"), a.get("version"), a["kind"]) if x])
    links = []
    for i, link in enumerate(a["links"]):
        download = " download" if i == 0 and a.get("hosted") else ""
        links.append(f'<a class="micro-link" href="{e(link["url"],quote=True)}"{download}>{e(link["label"])} →</a>')
    credit = f'<p><strong>Contributor:</strong> {e(a["contributor"])}.</p>' if a.get("contributor") else ""
    digest = f'<p><strong>SHA-256</strong> <code style="overflow-wrap:anywhere">{e(a["sha256"])}</code></p>' if a.get("sha256") else ""
    return f'''          <article class="artifact-card" id="{e(a["id"])}">
            <span class="record-index">{e(badge.upper())}</span>
            <h3>{e(a["title"])}</h3>
            <p>{e(a["description"])}</p>
            {credit}
            <div class="item-links">{"".join(links)}</div>
            {digest}
          </article>'''


def render_sections(data):
    parts = [BEGIN, '    <section class="section compact" aria-label="Catalogue categories">', '      <div class="shell">', '        <p class="eyebrow">Browse the catalogue</p>', '        <div class="item-links">']
    for g in data["groups"]:
        n = sum(a["group"] == g["id"] for a in data["entries"])
        parts.append(f'          <a class="micro-link" href="#{e(g["id"])}">{e(g["title"])} ({n})</a>')
    parts.extend(['          <a class="micro-link" href="/artifacts/catalogue.json">Machine-readable catalogue (JSON) →</a>', '        </div>', '      </div>', '    </section>'])
    for g in data["groups"]:
        items = [a for a in data["entries"] if a["group"] == g["id"]]
        parts.extend([f'    <section class="section" aria-labelledby="{e(g["id"])}">', '      <div class="shell">', '        <div class="section-head">', '          <p class="eyebrow">Public artifacts</p>', f'          <div><h2 id="{e(g["id"])}">{e(g["title"])}.</h2><p>{e(g["description"])}</p></div>', '        </div>', '        <div class="artifact-grid">'])
        parts.extend(card(a) for a in items)
        parts.extend(['        </div>', '      </div>', '    </section>'])
    parts.append(END)
    return "\n".join(parts)


def graph(data):
    desc = "Versioned public research and standards artifacts, including data-only test vectors and reproducibility materials by Muntaser Syed."
    nodes = []
    for i, a in enumerate(data["entries"], 1):
        item = {"@type": "Dataset" if a.get("hosted") else "CreativeWork", "@id": URL + "#" + a["id"], "name": a["title"], "description": a["description"], "genre": a["kind"], "url": a["links"][0]["url"]}
        if a.get("date"):
            item["datePublished"] = a["date"]
        if a.get("version"):
            item["version"] = a["version"]
        if a.get("hosted"):
            item["creator"] = {"@id": BASE + "/#person"}
            item["distribution"] = {"@type": "DataDownload", "contentUrl": a["links"][0]["url"], "encodingFormat": "application/json"}
        nodes.append({"@type":"ListItem","position":i,"item":item})
    return {"@context":"https://schema.org","@graph":[{"@type":"CollectionPage","@id":URL+"#webpage","url":URL,"name":"Public Artifacts | Muntaser Syed","description":desc,"dateModified":data["last_updated"],"isPartOf":{"@id":BASE+"/#website"},"author":{"@id":BASE+"/#person"},"mainEntity":{"@id":URL+"#catalogue"},"inLanguage":"en-US"},{"@type":"ItemList","@id":URL+"#catalogue","name":"Public artifacts catalogue","numberOfItems":len(nodes),"itemListElement":nodes}]}


def render(source,data):
    assert source.count(BEGIN) == source.count(END) == 1
    section = re.compile(re.escape(BEGIN) + r".*?" + re.escape(END),re.S)
    source = section.sub(lambda _: render_sections(data), source)
    pattern = re.compile(r'(<script type="application/ld\+json">).*?(</script>)', re.S)
    assert len(pattern.findall(source)) == 1
    source = pattern.sub(lambda m: m[1]+"\n"+json.dumps(graph(data),ensure_ascii=False,indent=2)+"\n  "+m[2],source)
    return source


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    old = FILE.read_text(encoding="utf-8")
    data = read_manifest()
    new = render(old,data)
    if args.check:
        if old != new:
            raise SystemExit("artifacts.html is stale; run scripts/build_artifacts.py")
    else:
        FILE.write_text(new,encoding="utf-8")
    print(f"{'Checked' if args.check else 'Rendered'} {len(data['entries'])} public artifact records")


if __name__ == "__main__":
    main()
