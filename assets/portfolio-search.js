(() => {
  "use strict";
  const form = document.getElementById("portfolio-search-form");
  const input = document.getElementById("portfolio-query");
  const status = document.getElementById("portfolio-search-status");
  const results = document.getElementById("portfolio-search-results");
  const limit = 30;
  const types = new Set(["Paper", "Software", "Demo", "Talk", "Project", "Media", "Page", "Artifact"]);
  const hrefPattern = /^\/[a-z][a-z-]*\.html(?:#[A-Za-z0-9_%.-]+)?$/;
  const normal = (value) => value.normalize("NFKD").replace(/\p{M}/gu, "")
    .toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
  const compact = (value) => value.replace(/ /g, "");
  let index = [];
  let ready = false;
  let timeout;

  function matches(query) {
    const tokens = [...new Set(query.split(" "))];
    const unspaced = compact(query);
    return index.flatMap((entry) => {
      const inTitle = entry.titleSearch.includes(query)
        || (unspaced.length >= 3 && entry.titleCompact.includes(unspaced));
      const inText = tokens.every((word) => entry.search.includes(word))
        || (unspaced.length >= 3 && entry.searchCompact.includes(unspaced));
      if (!inTitle && !inText) return [];
      let score = 0;
      if (inTitle) score += 35;
      if (entry.titleSearch === query || entry.titleCompact === unspaced) score += 60;
      if (entry.titleSearch.startsWith(query)) score += 20;
      for (const token of tokens) {
        if (entry.titleWords.includes(token)) score += 12;
        else if (entry.titleSearch.includes(token)) score += 5;
      }
      if (entry.type === "Page") score -= 3;
      return [{entry, score}];
    }).sort((a, b) => (b.score - a.score)
      || a.entry.title.localeCompare(b.entry.title) || a.entry.url.localeCompare(b.entry.url));
  }

  function render() {
    if (!ready) return;
    results.replaceChildren();
    const query = normal(input.value.slice(0, 120));
    if (compact(query).length < 2) {
      status.textContent = "Enter at least two letters or numbers to search.";
      return;
    }
    const found = matches(query);
    if (!found.length) {
      status.textContent = "No results. Try a project name, conference, or a shorter phrase.";
      return;
    }
    const shown = found.slice(0, limit);
    status.textContent = found.length > limit
      ? `Showing the first ${limit} of ${found.length} results. Add a term to narrow your search.`
      : `${found.length} ${found.length === 1 ? "result" : "results"}.`;
    const fragment = document.createDocumentFragment();
    for (const {entry} of shown) {
      const item = document.createElement("li");
      const label = document.createElement("p");
      label.className = "eyebrow";
      label.textContent = entry.type;
      const link = document.createElement("a");
      link.href = entry.url;
      link.textContent = entry.title;
      item.append(label, link);
      if (entry.snippet) {
        const detail = document.createElement("p");
        detail.textContent = entry.snippet;
        item.append(detail);
      }
      fragment.append(item);
    }
    results.append(fragment);
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    clearTimeout(timeout);
    render();
  });
  input.addEventListener("input", () => {
    clearTimeout(timeout);
    timeout = setTimeout(render, 120);
  });

  status.textContent = "Loading search…";
  fetch("/assets/search-index.json", {credentials: "same-origin"})
    .then((response) => {
      if (!response.ok) throw new Error("Search index unavailable");
      return response.json();
    })
    .then((entries) => {
      index = entries.filter((e) => types.has(e.type) && hrefPattern.test(e.url)
        && ["title", "url", "snippet", "keywords"].every((key) => typeof e[key] === "string"))
        .map((entry) => {
          const titleSearch = normal(entry.title);
          const search = normal([entry.title, entry.type, entry.snippet, entry.keywords].join(" "));
          return {...entry, titleSearch, titleWords: titleSearch.split(" "),
            titleCompact: compact(titleSearch), search, searchCompact: compact(search)};
        });
      if (!index.length) throw new Error("Empty search index");
      ready = true;
      form.hidden = false;
      render();
    })
    .catch(() => {
      status.textContent = "Search is unavailable right now. Browse the portfolio sections below.";
    });
})();
