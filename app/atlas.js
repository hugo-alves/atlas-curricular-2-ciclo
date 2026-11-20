(() => {
  "use strict";
  const catalog = JSON.parse(document.getElementById("dataset").textContent);
  const entries = catalog.entradas,
    sources = catalog.fontes;
  const byId = new Map(entries.map((e) => [e.id, e]));
  const subjects = {
    pt: ["Aa", "Português"],
    mat: ["∑", "Matemática"],
    ing: ["En", "Inglês"],
    hgp: ["N", "História e Geografia de Portugal"],
    cn: ["Cn", "Ciências Naturais"],
  };
  const notes = {
    pt: [
      "Da escuta e da leitura à escrita, à interpretação literária e ao conhecimento da língua.",
      "Leitura de textos de maior complexidade, argumentação, escrita e análise da frase.",
    ],
    mat: [
      "Dos números naturais às frações, das sequências à representação de dados e à geometria.",
      "Fatorização, proporcionalidade, estatística, volumes e transformações geométricas.",
    ],
    ing: [
      "Gostos, rotinas e situações familiares. Referência do QECR indicada na introdução da DGE · A1.1/A1.2.",
      "Serviços, viagens, escola e acontecimentos. Referência do QECR indicada na introdução da DGE · A2.",
    ],
    hgp: [
      "Do quadro natural da Península Ibérica à formação do reino e à Restauração.",
      "Do Portugal do século XVIII à democracia, à população e às atividades económicas atuais.",
    ],
    cn: [
      "Materiais terrestres, diversidade dos seres vivos, relações com o meio e células.",
      "Processos vitais dos animais e das plantas, reprodução, microrganismos e saúde.",
    ],
  };
  const main = document.getElementById("main"),
    query = document.getElementById("query");
  const nav = document.getElementById("subjects"),
    sourceButton = document.getElementById("sourceButton");
  function el(tag, cls, text) {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function button(text, fn, active) {
    const b = el("button", "", text);
    b.type = "button";
    b.addEventListener("click", fn);
    if (active !== undefined) b.setAttribute("aria-pressed", String(active));
    return b;
  }
  function link(label, url, cls) {
    const a = el("a", cls, label);
    a.href = url;
    a.target = "_blank";
    a.rel = "noopener";
    return a;
  }
  function groups(list, key) {
    const m = new Map();
    for (const e of list) {
      const k = e[key];
      if (!m.has(k)) m.set(k, []);
      m.get(k).push(e);
    }
    return m;
  }
  function norm(s) {
    return s
      .toLocaleLowerCase("pt")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
  }
  function page(e) {
    const label =
      e.pagina === e.paginaFinal
        ? "p. " + e.pagina
        : "pp. " + e.pagina + "–" + e.paginaFinal;
    const a = link(label, sources[e.fonte].url + "#page=" + e.pagina, "page");
    a.setAttribute("aria-label", sources[e.fonte].titulo + ", " + label);
    return a;
  }
  function update(params, replace = false) {
    const p = new URLSearchParams(params);
    history[replace ? "replaceState" : "pushState"](null, "", "#" + p);
    render();
  }
  function displaySubject(s, view, domain, id) {
    const p = { d: s, v: view };
    if (domain) p.dom = domain;
    if (id) p.id = id;
    update(p);
  }
  function openEntry(e) {
    displaySubject(e.fonte.slice(0, -1), e.fonte.slice(-1), e.dominio, e.id);
  }
  function top(title, desc, eyebrow) {
    main.append(
      el("p", "caps", eyebrow),
      el("h1", "", title),
      el("p", "lede", desc),
    );
  }
  function entry(e) {
    const li = el("li", "entry");
    li.id = e.id;
    const wrap = el("div");
    if (!e.tipo.startsWith("aprendizagem"))
      wrap.append(el("span", "kind", e.tipo));
    wrap.append(document.createTextNode(e.texto));
    li.append(wrap, page(e));
    return li;
  }
  function sheet(rows, domain) {
    const area = el("section", "sheet");
    const h = el("div", "sheethead");
    h.append(
      el("h2", "", domain),
      el(
        "span",
        "count",
        rows.length + (rows.length === 1 ? " entrada" : " entradas"),
      ),
    );
    area.append(h);
    for (const [theme, subset] of groups(rows, "tema")) {
      const section = el("div", "section");
      if (theme) section.append(el("h3", "", theme));
      for (const [leaf, list] of groups(subset, "subtema")) {
        if (leaf) section.append(el("h4", "", leaf));
        const ul = el("ul");
        list.forEach((e) => ul.append(entry(e)));
        section.append(ul);
      }
      area.append(section);
    }
    main.append(area);
  }
  function renderPairs(s) {
    main.append(
      el(
        "p",
        "notice",
        "Ligações editoriais entre aprendizagens dos dois anos. Cada ligação remete para os dois descritores que a sustentam.",
      ),
    );
    for (const r of catalog.progressoes.filter(
      (r) => byId.get(r.origem).fonte === s + "5",
    )) {
      const box = el("section", "pair");
      box.append(el("h3", "", r.titulo), el("p", "", r.nota));
      const grid = el("div", "pairgrid");
      for (const id of [r.origem, r.destino]) {
        const e = byId.get(id);
        const col = el("div");
        col.append(
          el("div", "caps", sources[e.fonte].ano + ".º ano"),
          el("p", "", e.texto),
        );
        const b = button("Ver no currículo", () => openEntry(e));
        b.className = "buttonlink";
        col.append(b);
        grid.append(col);
      }
      box.append(grid);
      main.append(box);
    }
  }
  function renderSources() {
    top("Fontes e critérios", catalog.ambito, "Ano letivo de 2026/27");
    const context = el("section", "sourcecard");
    context.append(
      el("h2", "", "Versões de referência"),
      el(
        "p",
        "",
        "Em 2026/27, Português, Inglês, HGP e Ciências Naturais seguem as Aprendizagens Essenciais homologadas em 2018. Matemática segue a revisão homologada em 2021. O Ministério prevê a aplicação da revisão em discussão a partir de 2027/28.",
      ),
    );
    for (const ref of catalog.enquadramento)
      context.append(link(ref.titulo, ref.url));
    main.append(context);
    main.append(
      el("p", "notice", catalog.criterio),
      link("Índice oficial da Direção-Geral da Educação ↗", catalog.indiceDGE),
    );
    const grid = el("div", "sourceslist");
    for (const [s, [, name]] of Object.entries(subjects)) {
      const box = el("section", "sourcecard");
      box.append(el("h3", "", name), el("p", "tiny", sources[s + "5"].edicao));
      for (const y of [5, 6])
        box.append(link(y + ".º ano · PDF ↗", sources[s + y].url));
      grid.append(box);
    }
    main.append(grid);
  }
  function renderSearch(q) {
    const tokens = norm(q.trim()).split(/\s+/);
    const found = entries.filter((e) => {
      const f = sources[e.fonte];
      const words = norm(
        [
          f.disciplina,
          e.fonte.slice(0, -1),
          f.ano + ".º ano",
          e.dominio,
          e.tema,
          e.subtema,
          e.texto,
        ].join(" "),
      );
      return tokens.every((t) => words.includes(t));
    });
    top(
      "Pesquisa curricular",
      found.length +
        (found.length === 1
          ? " entrada encontrada."
          : " entradas encontradas."),
      "5.º e 6.º anos",
    );
    if (!found.length) {
      main.append(
        el(
          "p",
          "notice",
          "Experimenta um termo mais geral, como «frações», «mapas» ou «leitura».",
        ),
      );
      return;
    }
    let count = 0;
    const more = button("Mostrar mais resultados", draw);
    more.className = "next";
    function draw() {
      more.remove();
      for (const e of found.slice(count, count + 25)) {
        const f = sources[e.fonte];
        const card = el("article", "result");
        card.append(
          el("span", "caps", f.disciplina + " · " + f.ano + ".º ano"),
          el("h3", "", e.subtema || e.tema || e.dominio),
          el("p", "", e.texto),
        );
        const actions = el("div", "resultlinks");
        const b = button("Ver no domínio", () => openEntry(e));
        b.className = "buttonlink";
        actions.append(b, page(e));
        card.append(actions);
        main.append(card);
      }
      count += 25;
      if (count < found.length) main.append(more);
    }
    draw();
  }
  function render() {
    const p = new URLSearchParams(location.hash.slice(1));
    const s = Object.hasOwn(subjects, p.get("d")) ? p.get("d") : "pt";
    const v = ["5", "6", "progressao"].includes(p.get("v")) ? p.get("v") : "5";
    const q = p.get("q") || "";
    const showSources = p.has("fontes");
    query.value = q;
    nav.replaceChildren();
    main.replaceChildren();
    for (const [id, [mark, name]] of Object.entries(subjects)) {
      const b = button(
        "",
        () => displaySubject(id, v),
        !q && !showSources && s === id,
      );
      const icon = el("span", "monogram", mark);
      icon.setAttribute("aria-hidden", "true");
      b.append(icon, document.createTextNode(name));
      nav.append(b);
    }
    sourceButton.setAttribute("aria-pressed", String(showSources));
    if (q.trim()) {
      renderSearch(q);
      return;
    }
    if (showSources) {
      renderSources();
      return;
    }
    const rows = entries.filter((e) => e.fonte === s + v);
    top(
      subjects[s][1],
      v === "progressao"
        ? "Do 5.º para o 6.º ano, com exemplos de continuidade e aprofundamento."
        : notes[s][Number(v) - 5],
      "Aprendizagens Essenciais",
    );
    const tabs = el("div", "tabs");
    for (const [value, label] of [
      ["5", "5.º ano"],
      ["6", "6.º ano"],
      ["progressao", "Progressão entre anos"],
    ])
      tabs.append(button(label, () => displaySubject(s, value), v === value));
    main.append(tabs);
    if (v === "progressao") {
      renderPairs(s);
      return;
    }
    const byDomain = groups(rows, "dominio"),
      domain = byDomain.has(p.get("dom"))
        ? p.get("dom")
        : byDomain.keys().next().value;
    main.append(el("p", "caps", "Domínios"));
    const choices = el("div", "domains");
    for (const key of byDomain.keys())
      choices.append(
        button(key, () => displaySubject(s, v, key), key === domain),
      );
    main.append(choices);
    sheet(byDomain.get(domain), domain);
    const foot = el("p", "sourcefoot");
    foot.append(
      link(
        "Aprendizagens Essenciais de " +
          subjects[s][1] +
          " · " +
          v +
          ".º ano ↗",
        sources[s + v].url,
      ),
    );
    main.append(foot);
    const target = document.getElementById(p.get("id") || "__none");
    if (target && target.classList.contains("entry")) {
      target.classList.add("target");
      target.tabIndex = -1;
      target.focus({ preventScroll: true });
      target.scrollIntoView({ block: "center" });
    }
  }
  sourceButton.onclick = () => update({ fontes: "1" });
  query.addEventListener("input", () => {
    const p = new URLSearchParams(location.hash.slice(1));
    if (query.value.trim()) p.set("q", query.value);
    else p.delete("q");
    update(p, true);
  });
  document.querySelector(".skip").onclick = (event) => {
    event.preventDefault();
    main.focus();
  };
  window.addEventListener("hashchange", render);
  render();
})();
