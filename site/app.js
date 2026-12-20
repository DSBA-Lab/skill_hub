(function () {
  "use strict";

  var ICONS = {
    search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    copy: '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    moon: '<path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5Z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    github: '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
    external: '<path d="M14 4h6v6"/><path d="M10 14 20 4"/><path d="M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5"/>',
    chevron: '<path d="m9 6 6 6-6 6"/>',
    grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    research: '<path d="M4 19.5V5a2 2 0 0 1 2-2h12v15H6a2 2 0 0 0-2 2Zm0 0A2 2 0 0 0 6 22h12"/><path d="M9 7h6"/><path d="M9 11h4"/>',
    experiment: '<path d="M9 3h6"/><path d="M10 3v6.5L4.5 19a1.5 1.5 0 0 0 1.3 2h12.4a1.5 1.5 0 0 0 1.3-2L14 9.5V3"/><path d="M7.5 15h9"/>',
    writing: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    presentation: '<rect x="2" y="3" width="20" height="13" rx="2"/><path d="M12 16v5"/><path d="M8 21h8"/><path d="m7 12 3-3 3 2 4-4"/>',
    dev: '<path d="m16 18 6-6-6-6"/><path d="m8 6-6 6 6 6"/>',
    "lab-ops": '<path d="M3 21h18"/><path d="M5 21V8l7-5 7 5v13"/><path d="M9 21v-6h6v6"/>',
    puzzle: '<path d="M14 4a2 2 0 1 1 4 0v2h2a2 2 0 0 1 2 2v3h-2a2 2 0 1 0 0 4h2v3a2 2 0 0 1-2 2h-3v-2a2 2 0 1 0-4 0v2H7a2 2 0 0 1-2-2v-3H3a2 2 0 1 1 0-4h2V8a2 2 0 0 1 2-2h7Z"/>',
    message: '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z"/>',
    badge: '<path d="M12 3 4 6v6c0 4.5 3.4 8.3 8 9 4.6-.7 8-4.5 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>',
    flask: '<path d="M9 3h6"/><path d="M10 3v6.5L4.5 19a1.5 1.5 0 0 0 1.3 2h12.4a1.5 1.5 0 0 0 1.3-2L14 9.5V3"/>',
    file: '<path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9Z"/><path d="M14 3v6h6"/>',
    arrow: '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>'
  };

  function svg(name) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (ICONS[name] || ICONS.puzzle) + "</svg>";
  }

  function h(tag, attrs, children) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        var v = attrs[k];
        if (v === null || v === undefined || v === false) return;
        if (k === "class") node.className = v;
        else if (k === "text") node.textContent = v;
        else if (k === "html") node.innerHTML = v;
        else if (k.indexOf("on") === 0) node.addEventListener(k.slice(2), v);
        else node.setAttribute(k, v === true ? "" : v);
      });
    }
    (children || []).forEach(function (c) {
      if (c === null || c === undefined || c === false) return;
      node.append(c);
    });
    return node;
  }

  function copyText(value, btn) {
    var done = function () {
      btn.classList.add("done");
      btn.innerHTML = svg("check");
      setTimeout(function () { btn.classList.remove("done"); btn.innerHTML = svg("copy"); }, 1200);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(value).then(done);
    } else {
      var ta = h("textarea", { style: "position:fixed;opacity:0" });
      ta.value = value;
      document.body.append(ta);
      ta.select();
      document.execCommand("copy");
      ta.remove();
      done();
    }
  }

  function codeBlock(value, prose) {
    var block = h("div", { class: prose ? "code prompt" : "code", text: value });
    var btn = h("button", { class: "copy-btn", type: "button", title: "복사", "aria-label": "복사", html: svg("copy") });
    btn.addEventListener("click", function (e) { e.preventDefault(); e.stopPropagation(); copyText(value, btn); });
    block.append(btn);
    return block;
  }

  var state = { data: null, q: "", category: "all", status: "all", sort: "recommended", installTab: "codex" };
  var app = document.getElementById("app");
  var topSearch = document.getElementById("top-search");
  var readmeCache = {};

  /* helpers */
  function category(id) {
    return state.data.categories.find(function (c) { return c.id === id; }) || { id: id, name: id, description: "" };
  }
  function skillByName(name) {
    return state.data.skills.find(function (s) { return s.name === name; });
  }
  function countBy(key) {
    var counts = {};
    state.data.skills.forEach(function (s) { counts[s[key]] = (counts[s[key]] || 0) + 1; });
    return counts;
  }
  function iconTile(catId) { return h("span", { class: "icon-tile", html: svg(catId) }); }
  function statusBadge(status) {
    return status === "curated"
      ? h("span", { class: "badge curated", html: svg("badge") + "검토 완료" })
      : h("span", { class: "badge experimental", text: "실험 중" });
  }
  function avatar(owner) {
    var img = h("img", { class: "avatar", alt: "", loading: "lazy", src: "https://github.com/" + encodeURIComponent(owner) + ".png?size=40" });
    img.addEventListener("error", function () { img.removeAttribute("src"); });
    return img;
  }
  function examplesCount(s) { return (s.examples || []).length; }
  function shortDesc(text) {
    var t = (text || "").trim();
    var m = /[.。](?=\s|$)|\s—\s/.exec(t);
    if (!m || m.index < 20 || m.index > 160) return t;
    return m[0].trim() === "—" ? t.slice(0, m.index) : t.slice(0, m.index + 1);
  }
  function repoBase(s, kind) {
    return "https://github.com/" + state.data.repo + "/" + kind + "/main/" + s.path + "/";
  }
  function go(hash) { if (location.hash !== hash) location.hash = hash; else route(); }

  /* filtering */
  function matches(s) {
    if (state.category !== "all" && s.category !== state.category) return false;
    if (state.status !== "all" && s.status !== state.status) return false;
    var q = state.q.trim().toLowerCase();
    if (!q) return true;
    var hay = [s.name, s.description, s.owner, category(s.category).name]
      .concat((s.examples || []).map(function (e) { return e.title + " " + e.prompt; }))
      .join(" ").toLowerCase();
    return q.split(/\s+/).every(function (w) { return hay.indexOf(w) !== -1; });
  }
  function sorted(list) {
    var arr = list.slice();
    if (state.sort === "name") arr.sort(function (a, b) { return a.name.localeCompare(b.name); });
    else if (state.sort === "examples") arr.sort(function (a, b) { return examplesCount(b) - examplesCount(a) || a.name.localeCompare(b.name); });
    else arr.sort(function (a, b) {
      return (a.status === "curated" ? 0 : 1) - (b.status === "curated" ? 0 : 1) || examplesCount(b) - examplesCount(a) || a.name.localeCompare(b.name);
    });
    return arr;
  }

  /* cards */
  function skillCard(s) {
    return h("a", { class: "card skill-card", href: "#/skills/" + encodeURIComponent(s.name) }, [
      h("div", { class: "card-top" }, [iconTile(s.category), statusBadge(s.status)]),
      h("h3", { text: s.name }),
      h("p", { class: "desc", text: shortDesc(s.description) }),
      h("div", { class: "card-foot" }, [
        avatar(s.owner),
        h("span", { text: s.owner }),
        h("span", { class: "sep meta-item", html: svg("message") + examplesCount(s) }),
        h("span", { class: "tag", text: category(s.category).name })
      ])
    ]);
  }

  function featureCard(s) {
    return h("a", { class: "card feature-card", href: "#/skills/" + encodeURIComponent(s.name) }, [
      iconTile(s.category),
      h("div", { style: "min-width:0;flex:1" }, [
        h("div", { class: "detail-title" }, [h("h3", { text: s.name }), statusBadge(s.status)]),
        h("p", { text: shortDesc(s.description) }),
        h("div", { class: "card-foot", style: "border:0;padding:0" }, [
          avatar(s.owner), h("span", { text: s.owner }),
          h("span", { class: "meta-item", html: svg("message") + "예시 " + examplesCount(s) + "개" }),
          h("span", { class: "tag", style: "margin-left:auto", text: category(s.category).name })
        ])
      ])
    ]);
  }

  /* home */
  var homeRefs = null;

  function renderHome() {
    var skills = state.data.skills;
    var exampleTotal = skills.reduce(function (n, s) { return n + examplesCount(s); }, 0);
    var heroInput = h("input", { type: "search", placeholder: "무엇을 하고 싶나요? 예: 발표자료, 논문 리뷰, 실험 비교", autocomplete: "off", "aria-label": "스킬 검색" });
    heroInput.value = state.q;
    heroInput.addEventListener("input", function () { state.q = heroInput.value; topSearch.value = state.q; updateResults(); });

    var hero = h("section", { class: "hero" }, [
      h("h1", { text: "DSBA Skill Hub" }),
      h("p", { text: "연구실에서 쓰는 Codex · Claude Code 스킬을 찾고, 예시를 보고, 바로 설치하세요." }),
      h("label", { class: "search hero-search" }, [h("span", { html: svg("search") }), heroInput, h("kbd", { text: "/" })]),
      h("div", { class: "hero-meta" }, [
        h("span", {}, [h("b", { text: String(skills.length) }), "스킬"]),
        h("span", {}, [h("b", { text: String(exampleTotal) }), "사용 예시"]),
        h("span", {}, [h("b", { text: String(Object.keys(countBy("owner")).length) }), "기여자"])
      ])
    ]);

    var featured = h("section", { class: "featured" });
    var sidebar = h("aside", { class: "sidebar" });
    var resultsHead = h("div", { class: "results-head" });
    var grid = h("div", { class: "grid" });
    var empty = h("div", { class: "card empty", hidden: true });

    homeRefs = { heroInput: heroInput, featured: featured, sidebar: sidebar, resultsHead: resultsHead, grid: grid, empty: empty };
    app.replaceChildren(hero, featured, h("section", { class: "browse", id: "browse" }, [sidebar, h("div", {}, [resultsHead, grid, empty])]));
    updateResults();
  }

  function updateResults() {
    if (!homeRefs) return;
    var r = homeRefs;
    var counts = countBy("category");
    var filtered = sorted(state.data.skills.filter(matches));
    var browsingDefault = !state.q && state.category === "all" && state.status === "all";

    var curated = sorted(state.data.skills.filter(function (s) { return s.status === "curated"; }));
    r.featured.hidden = !browsingDefault || !curated.length;
    r.featured.replaceChildren(
      h("div", { class: "section-head" }, [h("h2", { text: "추천 스킬" }), h("span", { class: "faint", text: "연구실에서 써 보고 검토를 마친 스킬" })]),
      h("div", { class: "featured-grid" }, curated.slice(0, 4).map(featureCard))
    );

    var catItems = [{ id: "all", name: "전체", icon: "grid", n: state.data.skills.length }].concat(
      state.data.categories.map(function (c) { return { id: c.id, name: c.name, icon: c.id, n: counts[c.id] || 0, desc: c.description }; })
    );
    var statusItems = [["all", "전체"], ["curated", "검토 완료"], ["experimental", "실험 중"]];
    r.sidebar.replaceChildren(
      h("div", { class: "side-group" }, [
        h("h4", { text: "카테고리" }),
        h("ul", { class: "side-list" }, catItems.map(function (c) {
          return h("li", {}, [h("button", {
            type: "button", class: state.category === c.id ? "active" : "", title: c.desc || "", disabled: c.n === 0 && c.id !== "all",
            onclick: function () { state.category = c.id; updateResults(); }
          }, [h("span", { html: svg(c.icon) }), c.name, h("span", { class: "count", text: String(c.n) })])]);
        }))
      ]),
      h("div", { class: "side-group status" }, [
        h("h4", { text: "상태" }),
        h("ul", { class: "side-list" }, statusItems.map(function (it) {
          return h("li", {}, [h("button", {
            type: "button", class: state.status === it[0] ? "active" : "",
            onclick: function () { state.status = it[0]; updateResults(); }
          }, [h("span", { html: svg(it[0] === "curated" ? "badge" : it[0] === "experimental" ? "flask" : "grid") }), it[1]])]);
        }))
      ])
    );

    var title = state.category === "all" ? "모든 스킬" : category(state.category).name;
    var sortSel = h("select", { class: "select", "aria-label": "정렬" }, [
      h("option", { value: "recommended", text: "추천순" }),
      h("option", { value: "examples", text: "예시 많은 순" }),
      h("option", { value: "name", text: "이름순" })
    ]);
    sortSel.value = state.sort;
    sortSel.addEventListener("change", function () { state.sort = sortSel.value; updateResults(); });
    var clear = (state.q || state.category !== "all" || state.status !== "all")
      ? h("button", { class: "chip-clear", type: "button", html: "필터 지우기" + svg("x"), onclick: resetFilters })
      : null;
    r.resultsHead.replaceChildren(
      h("h2", { text: title }),
      h("span", { class: "faint", text: filtered.length + "개" + (state.q ? " · '" + state.q + "' 검색 결과" : "") }),
      h("div", { class: "right" }, [clear, sortSel])
    );

    r.grid.replaceChildren.apply(r.grid, filtered.map(skillCard));
    r.empty.hidden = filtered.length > 0;
    r.empty.replaceChildren(
      h("h3", { text: "찾는 스킬이 없습니다" }),
      h("p", { class: "muted" }, ["다른 검색어를 써 보거나 ", h("button", { class: "link-btn", type: "button", text: "필터를 지우세요", onclick: resetFilters }), ". 필요한 스킬이 있다면 ", h("a", { href: "#/contribute", class: "link-btn", text: "직접 올릴 수 있습니다" }), "."])
    );
  }

  function resetFilters() {
    state.q = ""; state.category = "all"; state.status = "all";
    topSearch.value = "";
    if (homeRefs) homeRefs.heroInput.value = "";
    updateResults();
  }

  /* detail */
  function renderDetail(name, tab) {
    var s = skillByName(name);
    if (!s) { renderNotFound(name); return; }
    var examples = s.examples || [];
    if (!tab) tab = examples.length ? "examples" : "readme";
    var cat = category(s.category);
    var base = "#/skills/" + encodeURIComponent(s.name);

    var crumbs = h("nav", { class: "crumbs", "aria-label": "위치" }, [
      h("a", { href: "#/", text: "둘러보기" }), h("span", { html: svg("chevron") }),
      h("a", { href: "#/category/" + cat.id, text: cat.name }), h("span", { html: svg("chevron") }),
      h("span", { text: s.name })
    ]);

    var head = h("section", { class: "card detail-head" }, [
      iconTile(s.category),
      h("div", { style: "min-width:0;flex:1" }, [
        h("div", { class: "detail-title" }, [h("h1", { text: s.name }), statusBadge(s.status)]),
        h("div", { class: "detail-meta" }, [
          h("span", { class: "meta-item" }, [avatar(s.owner), h("span", { text: s.owner })]),
          h("a", { class: "tag", href: "#/category/" + cat.id, text: cat.name }),
          s.version ? h("span", { text: "v" + s.version }) : null,
          h("span", { class: "meta-item", html: svg("message") + "예시 " + examples.length + "개" }),
          h("span", { class: "meta-item", html: svg("file") + "파일 " + s.files.length + "개" })
        ]),
        h("p", { class: "detail-desc", text: s.description })
      ])
    ]);

    var tabs = [["examples", "사용 예시", examples.length], ["readme", "SKILL.md", null], ["files", "파일", s.files.length]];
    var tabBar = h("nav", { class: "tabs", role: "tablist" }, tabs.map(function (t) {
      return h("a", { href: base + "/" + t[0], class: tab === t[0] ? "active" : "", role: "tab", "aria-selected": tab === t[0] ? "true" : "false" },
        [t[1], t[2] !== null ? h("span", { class: "count", text: String(t[2]) }) : null]);
    }));
    var panel = h("div", { class: "tab-panel", role: "tabpanel" });
    if (tab === "examples") fillExamples(panel, s);
    else if (tab === "files") fillFiles(panel, s);
    else fillReadme(panel, s);

    var main = h("section", { class: "card" }, [tabBar, panel]);
    var aside = h("aside", { class: "aside" }, [installCard(s), infoCard(s), relatedCard(s)]);
    app.replaceChildren(crumbs, head, h("div", { class: "detail-body" }, [main, aside]));
  }

  function fillExamples(panel, s) {
    var examples = s.examples || [];
    if (!examples.length) {
      panel.append(h("div", { class: "empty" }, [h("h3", { text: "아직 등록된 예시가 없습니다" }), h("p", { class: "muted", text: "SKILL.md 탭에서 사용 방법을 확인하세요." })]));
      return;
    }
    panel.append(h("p", { class: "invoke-note", text: "요청 문장을 복사해 에이전트에 붙여 넣으세요. Codex는 $" + s.name + ", Claude Code는 /" + s.name + " 형태로 스킬을 부릅니다." }));
    var list = h("div", {});
    examples.forEach(function (e, i) {
      list.append(h("article", { class: "example" }, [
        h("div", { class: "example-head" }, [h("span", { class: "num", text: String(i + 1) }), h("h4", { text: e.title })]),
        codeBlock(e.prompt, true),
        e.result ? h("p", { class: "example-result", html: svg("arrow") }, [h("span", { text: e.result })]) : null
      ]));
    });
    panel.append(list);
  }

  function fillFiles(panel, s) {
    var base = repoBase(s, "blob");
    panel.append(h("ul", { class: "files" }, s.files.map(function (f) {
      return h("li", {}, [h("a", { href: base + f, target: "_blank", rel: "noopener", html: svg("file") }, [h("span", { text: f })])]);
    })));
  }

  function fillReadme(panel, s) {
    var box = h("div", { class: "md" }, [h("p", { class: "muted", text: "SKILL.md를 불러오는 중…" })]);
    panel.append(box);
    var url = repoBase(s, "raw").replace("https://github.com/", "https://raw.githubusercontent.com/").replace("/raw/main/", "/main/") + "SKILL.md";
    var render = function (text) {
      var body = text.replace(/^---\n[\s\S]*?\n---\n/, "");
      if (window.marked && window.DOMPurify) {
        box.innerHTML = window.DOMPurify.sanitize(window.marked.parse(body));
        box.querySelectorAll("a[href]").forEach(function (a) {
          var href = a.getAttribute("href");
          if (!/^([a-z]+:|#|\/)/i.test(href)) a.href = repoBase(s, "blob") + href;
          a.target = "_blank"; a.rel = "noopener";
        });
        box.querySelectorAll("img[src]").forEach(function (img) {
          var src = img.getAttribute("src");
          if (!/^([a-z]+:|\/)/i.test(src)) img.src = repoBase(s, "raw") + src;
        });
      } else {
        box.replaceChildren(h("pre", { text: body }));
      }
    };
    if (readmeCache[s.name]) { render(readmeCache[s.name]); return; }
    fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); }).then(function (t) {
      readmeCache[s.name] = t;
      if (box.isConnected) render(t);
    }).catch(function () {
      box.replaceChildren(h("p", { class: "muted" }, ["SKILL.md를 불러오지 못했습니다. ", h("a", { href: repoBase(s, "blob") + "SKILL.md", target: "_blank", rel: "noopener", text: "GitHub에서 보기" })]));
    });
  }

  function installCard(s) {
    var options = {
      codex: { label: "Codex", cmd: "scripts/install.sh " + s.name, note: "~/.codex/skills에 링크로 설치합니다. git pull 하면 함께 갱신됩니다." },
      claude: { label: "Claude Code", cmd: "scripts/install.sh --agent claude " + s.name, note: "~/.claude/skills에 링크로 설치합니다." },
      plugin: { label: "플러그인", cmd: "/plugin marketplace add " + state.data.repo + "\n/plugin install dsba-" + s.category + "@dsba-skill-hub", note: "Claude Code 안에서 실행합니다. " + category(s.category).name + " 카테고리 스킬이 함께 설치됩니다." }
    };
    var body = h("div", {});
    var seg = h("div", { class: "segmented", role: "tablist" });
    var draw = function () {
      var o = options[state.installTab];
      seg.replaceChildren.apply(seg, Object.keys(options).map(function (k) {
        return h("button", { type: "button", class: state.installTab === k ? "active" : "", onclick: function () { state.installTab = k; draw(); } }, [options[k].label]);
      }));
      body.replaceChildren(codeBlock(o.cmd), h("p", { class: "install-note small muted", text: o.note }));
    };
    draw();
    var first = h("details", { class: "first-time" }, [
      h("summary", { text: "처음 설치한다면" }),
      h("p", { class: "small muted", style: "margin:8px 0 0", text: "저장소를 한 번 받아 두고 그 폴더에서 위 명령을 실행합니다." }),
      codeBlock("git clone https://github.com/" + state.data.repo + ".git\ncd skill_hub")
    ]);
    return h("section", { class: "card" }, [h("h3", { text: "설치" }), seg, body, first]);
  }

  function infoCard(s) {
    var rows = [
      ["카테고리", h("a", { class: "tag", href: "#/category/" + s.category, text: category(s.category).name })],
      ["상태", statusBadge(s.status)],
      ["담당", h("span", { class: "meta-item" }, [avatar(s.owner), h("a", { href: "https://github.com/" + encodeURIComponent(s.owner), target: "_blank", rel: "noopener", text: "@" + s.owner })])]
    ];
    if (s.version) rows.push(["버전", h("span", { text: s.version })]);
    if (s.compatibility) rows.push(["필요 환경", h("span", { text: s.compatibility })]);
    return h("section", { class: "card" }, [
      h("h3", { text: "정보" }),
      h("dl", { class: "kv" }, rows.reduce(function (acc, r) { return acc.concat([h("dt", { text: r[0] }), h("dd", {}, [r[1]])]); }, [])),
      h("a", { class: "side-link", href: repoBase(s, "tree"), target: "_blank", rel: "noopener", html: svg("github") + "GitHub에서 보기" })
    ]);
  }

  function relatedCard(s) {
    var same = state.data.skills.filter(function (x) { return x.name !== s.name && x.category === s.category; });
    var others = state.data.skills.filter(function (x) { return x.name !== s.name && x.category !== s.category && x.status === "curated"; });
    var list = same.concat(others).slice(0, 4);
    if (!list.length) return null;
    return h("section", { class: "card" }, [
      h("h3", { text: same.length ? "같은 카테고리 스킬" : "다른 추천 스킬" }),
      h("ul", { class: "related" }, list.map(function (x) {
        return h("li", {}, [h("a", { href: "#/skills/" + encodeURIComponent(x.name) }, [
          iconTile(x.category), h("div", { class: "txt" }, [h("b", { text: x.name }), h("span", { text: shortDesc(x.description) })])
        ])]);
      }))
    ]);
  }

  function renderNotFound(name) {
    app.replaceChildren(h("div", { class: "card empty", style: "margin-top:24px" }, [
      h("h3", { text: "'" + name + "' 스킬을 찾을 수 없습니다" }),
      h("p", { class: "muted" }, [h("a", { href: "#/", class: "link-btn", text: "스킬 둘러보기로 돌아가기" })])
    ]));
  }

  /* contribute */
  function renderContribute() {
    var repo = "https://github.com/" + state.data.repo;
    var steps = [
      ["템플릿 복사", "폴더 이름이 곧 스킬 이름입니다. 소문자, 숫자, 하이픈만 씁니다.", "cp -R templates/skill-template skills/my-skill"],
      ["SKILL.md 작성", "description에 스킬이 하는 일과 쓰는 상황을 적습니다. 에이전트는 이 문장을 보고 스킬을 고릅니다. metadata에 카테고리, 담당자, 상태를 적습니다.", null],
      ["사용 예시 추가", "examples.yaml에 실제로 입력하는 요청 문장을 2~3개 적습니다. 이 페이지의 사용 예시 탭에 그대로 보입니다.", "- title: 대표 사용 상황\n  prompt: |\n    $my-skill 실제 요청 문장\n  result: 스킬이 돌려주는 결과"],
      ["검사 후 PR", "카탈로그를 다시 만들고 PR을 올립니다. 새 스킬은 실험 중으로 시작하고, 다른 사람이 써 본 뒤 검토 완료로 바꿉니다.", "python scripts/build_catalog.py"]
    ];
    app.replaceChildren(
      h("div", { class: "page-title" }, [h("h1", { text: "스킬 올리기" }), h("p", { text: "자주 쓰는 작업 방식을 스킬로 만들어 연구실과 나눠 주세요." })]),
      h("ol", { class: "steps" }, steps.map(function (st) {
        return h("li", { class: "card" }, [h("h3", { text: st[0] }), h("p", { text: st[1] }), st[2] ? codeBlock(st[2]) : null]);
      })),
      h("div", { class: "info-grid" }, [
        h("section", { class: "card" }, [
          h("h3", { text: "PR 전에 확인할 것" }),
          h("ul", { class: "check-list" }, [
            h("li", { text: "개인 절대 경로, API 키, 비공개 데이터가 없는가" }),
            h("li", { text: "Codex나 Claude Code에서 직접 불러 동작을 확인했는가" }),
            h("li", { text: "description만 읽어도 언제 쓰는지 알 수 있는가" }),
            h("li", { text: "예시 문장이 실제로 입력하는 문장과 같은가" })
          ]),
          h("a", { class: "side-link", href: repo + "/blob/main/CONTRIBUTING.md", target: "_blank", rel: "noopener", html: svg("github") + "CONTRIBUTING.md 전체 보기" })
        ]),
        h("section", { class: "card" }, [
          h("h3", { text: "카테고리" }),
          h("table", { class: "cat-table" }, [h("tbody", {}, state.data.categories.map(function (c) {
            return h("tr", {}, [h("td", { text: c.id }), h("td", {}, [h("b", { text: c.name }), h("span", { class: "muted", text: " · " + c.description })])]);
          }))]),
          h("a", { class: "side-link", href: repo + "/blob/main/categories.json", target: "_blank", rel: "noopener", html: svg("github") + "새 카테고리는 categories.json에 추가" })
        ])
      ])
    );
  }

  /* routing */
  function route() {
    var hash = decodeURIComponent(location.hash || "");
    if (hash.indexOf("#skill=") === 0) { location.replace("#/skills/" + encodeURIComponent(hash.slice(7))); return; }
    var parts = hash.replace(/^#\/?/, "").split("/").filter(Boolean);
    var name = "home";
    homeRefs = null;
    if (parts[0] === "skills" && parts[1]) {
      name = "detail";
      renderDetail(parts[1], parts[2]);
    } else if (parts[0] === "contribute") {
      name = "contribute";
      renderContribute();
    } else {
      if (parts[0] === "category" && parts[1]) state.category = parts[1];
      renderHome();
      if (parts[0] === "category") {
        var b = document.getElementById("browse");
        if (b) window.scrollTo({ top: b.offsetTop - 90 });
      }
    }
    document.querySelectorAll(".nav a").forEach(function (a) { a.classList.toggle("active", a.dataset.route === (name === "detail" ? "home" : name)); });
    document.getElementById("top-search-wrap").hidden = name === "home";
    if (!(parts[0] === "category")) window.scrollTo({ top: 0 });
    var s = name === "detail" ? skillByName(parts[1]) : null;
    document.title = s ? s.name + " · DSBA Skill Hub" : name === "contribute" ? "스킬 올리기 · DSBA Skill Hub" : "DSBA Skill Hub";
  }

  /* chrome */
  function applyTheme(dark) {
    document.documentElement.classList.toggle("dark", dark);
    document.getElementById("theme-toggle").innerHTML = svg(dark ? "sun" : "moon");
  }

  function setupChrome() {
    document.querySelectorAll("[data-icon]").forEach(function (el) { el.innerHTML = svg(el.dataset.icon); });
    applyTheme(document.documentElement.classList.contains("dark"));
    document.getElementById("theme-toggle").addEventListener("click", function () {
      var dark = !document.documentElement.classList.contains("dark");
      try { localStorage.setItem("skillhub-theme", dark ? "dark" : "light"); } catch (e) {}
      applyTheme(dark);
    });
    topSearch.addEventListener("keydown", function (e) {
      if (e.key === "Enter") { state.q = topSearch.value; state.category = "all"; state.status = "all"; go("#/"); }
    });
    document.addEventListener("keydown", function (e) {
      var tag = (e.target.tagName || "").toLowerCase();
      if (e.key === "/" && tag !== "input" && tag !== "textarea") {
        e.preventDefault();
        var target = homeRefs ? homeRefs.heroInput : topSearch;
        target.focus();
      }
    });
    window.addEventListener("hashchange", route);
  }

  setupChrome();
  function start(data) { state.data = data; route(); }
  if (window.SKILL_CATALOG) {
    start(window.SKILL_CATALOG);
  } else {
    var buildMatch = /[?&]v=([^&]+)/.exec((document.getElementById("app-script") || {}).src || "");
    fetch("catalog.json" + (buildMatch ? "?v=" + buildMatch[1] : ""), { cache: "no-cache" })
      .then(function (r) { return r.json(); })
      .then(start)
      .catch(function () { app.replaceChildren(h("div", { class: "card empty", style: "margin-top:24px" }, [h("h3", { text: "스킬 목록을 불러오지 못했습니다" }), h("p", { class: "muted", text: "잠시 뒤 새로고침해 주세요." })])); });
  }
})();
