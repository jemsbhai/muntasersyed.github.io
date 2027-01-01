# muntasersyed.com

Personal research portfolio for Muntaser Syed, published with GitHub Pages.

The site includes publications, major open-source software
families, research repositories, both Devpost portfolios, a dated speaking
archive, professional service, selected awards, press, and public profiles.

## Pages

- `index.html`: overview and featured work
- `research.html`: deduplicated papers, preprints, and research artifacts
- `software.html`: major software families and language ports
- `hashrope.html`: focused Hashrope guide, packages, research, and demonstrations
- `pollard.html`: focused Pollard guide, language runtimes, research, and materials
- `projects.html`: research repositories, software, Devpost portfolios, and selected awards
- `speaking.html`: presentation videos, talks, workshops, lectures, podcasts, and teaching materials
- `media.html`: dated media coverage, interviews, university news, organizer or sponsor reports, and selected writing
- `about.html`: biography, roles, education, professional service, press, milestones, and profile links

## Current catalog - December 29, 2026

The research catalog contains 50 distinct scholarly outputs: 34 published
works and 14 accepted works. Six works also have preprints; these categories
overlap. Beyond FLOPs is published in the ACM AI Leadership Summit proceedings,
with DOI 10.1145/3806096.3844801. CryptEpi was presented at TML4DM on November 12; Veracity-Aware Machine Learning Data Exchange was presented at IEEE CIC on November 5.
KVRM was accepted and presented at IEEE COMNETSAT 2026. The transformer inference energy-modeling
and SQT-IoT papers are published in IEEE UEMCON 2026 proceedings, with IEEE
Xplore and DOI links. TOML Signals is published in IEEE MLSP 2026,
with publication date November 18, 2026 and DOI 10.1109/MLSP68619.2026.11772572.
Beyond Proportional Allocation is published in the IEEE CloudCom 2026
proceedings, October 2026, pp. 589–596, DOI 10.1109/CloudCom71355.2026.00083.
Both IEEE GHTC 2026 papers were added to IEEE Xplore on November 27, 2026,
with publisher and DOI links in the Research catalog. All four ICTAI 2026
papers are published in IEEE Xplore, with links in the Research catalog.
All four IEEE WF-IoT 2026 papers are published in IEEE Xplore; their
verified publisher links appear in the Research catalog.

The site includes 36 selected project artifacts, 61 speaking engagements and
presentation entries, seven selected recordings, and 48 media coverage entries.
Media also includes a separate Selected writing section.
New project entries include qfourierrope and Quantum Optimisation Circuit
Builder, with links to the circuit builder’s interactive demo. The recordings
include qhashrope, ReleaseProof, and swarm-forest demonstrations
alongside Hashrope at DevFest Florida, AASN, CloudCom, and CorpusKit.

The software catalog covers 27 top-level works and 38 package distributions:
25 PyPI packages, six npm packages, six Rust crates, and one Maven artifact.
Selected registry versions were rechecked on December 25: Pollard Python 1.7.1, Corpusgen 0.1.8, CBOR-LD Ex Python 0.4.0 and Rust 0.3.0. Other featured versions include Epicormic 0.2.0,
Hashrope Bio 0.3.4, and Hashrope's Python, JavaScript, Rust, and Java 0.3.4
releases. Hashrope links to its interactive demo and related projects.

The IEEE Smart City USA talk was presented on November 21; its slides are on
Speaking. The DevFest Tampa Pollard workshop was presented on November 14,
with materials linked from Speaking. December 2026 speaking highlights include COMNETSAT, DevFest Miami and ComComAp. The current calendar includes Orlando Code Camp on April 17, 2027 and the FLAIRS-40 call for papers. About includes AAAI-27 AISI program-committee service and
ICML AI4GOOD and ICMLA reviewer service.

The November 5 refresh added 19 presentation decks across Speaking, Research,
Software, and Projects. Conference groups expose individual paper anchors
alongside papers, code, packages, and recordings. SQT-IoT links to its slides.

See `CONTENT_AUDIT.md` for refresh history and source references. `AGENTS.md`
records the standing preference to present the work confidently as papers,
presentations, and talks.

## Structured data

Each HTML page includes a Schema.org JSON-LD graph with stable identifiers for
the site, author, page, and page-specific research or software entities. The
search-engine-facing graphs intentionally use only standard Schema.org terms.

`structured-data/jsonld-ex.jsonld` is a linked JSON-LD Ex representation that
provides extension annotations for compatible research tooling.

Each page also links a standard Schema.org download in `structured-data/`
and a Markdown companion containing its main content. `llms.txt` maps these
resources to the portfolio’s topics. The HTML remains the canonical source.
The sitemap lists only the canonical HTML pages.

## Publishing and maintenance

GitHub Pages builds `main` with Jekyll. `_config.yml` excludes `AGENTS.md`,
`CONTENT_AUDIT.md`, `README.md`, `scripts`, and `tmp` from the published artifact while
keeping maintenance records in this repository.

After editing HTML, regenerate the discovery files and validate before pushing:

```sh
python scripts/build_discovery.py
python scripts/build_discovery.py --check
python scripts/validate_site.py
node --check assets/site.js
```

The validation workflow runs these checks for pushes and pull requests. The
Jekyll configuration disables optional front matter conversion so generated
Markdown files are copied as static companions and cannot replace HTML pages.

The November 10 discovery update gives all 47 research cards stable anchors
and completes catalog entity identifiers and citation references. Preserve
existing anchors and graph identities when updating or moving content.

Keep the Hashrope and Pollard guides consistent with `software.html` when
updating package versions, capabilities, or research status. Their visible
package dates record the registry check; per-language versions stay independent.
Update page metadata and the sitemap together. Verify the Jekyll output,
internal links, structured data, and mobile behavior with and without
JavaScript before publishing shared navigation changes.

## Portfolio search

The header Search link opens a separate, client-side search page. Its first-party index is generated from public HTML by `python scripts/build_discovery.py`, and the normal CI freshness check covers it. Papers, software, demos, projects, talks, and media link to existing item anchors where available, or the appropriate section. No query is submitted and the bibliography filter is separate.
