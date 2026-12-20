(function () {
  "use strict";

  var ICONS = {
    layers: '<path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
    terminal: '<path d="m5 8 4 4-4 4"/><path d="M12 16h7"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>',
    git: '<circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="8" r="2.5"/><path d="M6 8.5v7"/><path d="M18 10.5c0 4-6 3-11 6"/>',
    x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    copy: '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    moon: '<path d="M20 14.5A8 8 0 0 1 9.5 4 8 8 0 1 0 20 14.5Z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
    box: '<path d="M21 8 12 3 3 8v8l9 5 9-5V8Z"/><path d="m3 8 9 5 9-5"/><path d="M12 13v8"/>',
    badge: '<path d="M12 3 4 6v6c0 4.5 3.4 8.3 8 9 4.6-.7 8-4.5 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>',
    message: '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z"/>',
    users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7"/><path d="M18 14.5a6.5 6.5 0 0 1 3.5 5.5"/>',
    github: '<path d="M9 19c-4.3 1.4-4.3-2.5-6-3m12 5v-3.5c0-1 .1-1.4-.5-2 2.8-.3 5.5-1.4 5.5-6a4.6 4.6 0 0 0-1.3-3.2 4.2 4.2 0 0 0-.1-3.2s-1.1-.3-3.5 1.3a12.3 12.3 0 0 0-6.2 0C6.5 2.8 5.4 3.1 5.4 3.1a4.2 4.2 0 0 0-.1 3.2A4.6 4.6 0 0 0 4 9.5c0 4.6 2.7 5.7 5.5 6-.6.6-.6 1.2-.5 2V21"/>',
    external: '<path d="M14 4h6v6"/><path d="M10 14 20 4"/><path d="M19 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1h5"/>'
  };

  function svg(name) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (ICONS[name] || "") + "</svg>";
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
      if (c === null || c === undefined) return;
      node.append(c);
    });
    return node;
  }

  function fill(parent, nodes) {
    parent.replaceChildren.apply(parent, nodes);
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

  function attachCopy(block, value) {
    var btn = h("button", { class: "copy-btn", type: "button", title: "복사", "aria-label": "복사", html: svg("copy") });
    btn.addEventListener("click", function (e) { e.stopPropagation(); copyText(value, btn); });
    block.append(btn);
  }

  function codeBlock(value, prose) {
    var block = h("div", { class: prose ? "code prompt" : "code", text: value });
    attachCopy(block, value);
    return block;
  }

  var state = { data: null, category: "all", status: "all", query: "", open: null, tab: "overview" };
  var $ = function (id) { return document.getElementById(id); };

  function categoryName(id) {
    var c = state.data.categories.find(function (x) { return x.id === id; });
    return c ? c.name : id;
  }

  function statusLabel(s) { return s === "curated" ? "검토 완료" : "실험 중"; }

  function countBy(key) {
    var counts = {};
    state.data.skills.forEach(function (s) { counts[s[key]] = (counts[s[key]] || 0) + 1; });
    return counts;
  }

  /* overview */
  function renderStats() {
    var skills = state.data.skills;
    var curated = skills.filter(function (s) { return s.status === "curated"; }).length;
    var examples = skills.reduce(function (n, s) { return n + (s.examples || []).length; }, 0);
    var owners = Object.keys(countBy("owner")).length;
    var usedCats = Object.keys(countBy("category")).length;
    var items = [
      { icon: "box", label: "전체 스킬", value: skills.length, sub: "카테고리 " + usedCats + "곳에 등록" },
      { icon: "badge", label: "검토 완료", value: curated, sub: "실험 중 " + (skills.length - curated) + "개" },
      { icon: "message", label: "사용 예시", value: examples, sub: "복사해서 바로 쓰는 요청 문장" },
      { icon: "users", label: "담당자", value: owners, sub: "스킬을 관리하는 사람" }
    ];
    fill($("stats"), items.map(function (it) {
      return h("section", { class: "card stat" }, [
        h("header", { class: "widget-head" }, [h("span", { class: "tile", html: svg(it.icon) }), h("h3", { text: it.label })]),
        h("div", { class: "stat-value", text: String(it.value) }),
        h("div", { class: "stat-sub", text: it.sub })
      ]);
    }));
  }

  function renderCategoryList() {
    var counts = countBy("category");
    var max = Math.max.apply(null, [1].concat(Object.keys(counts).map(function (k) { return counts[k]; })));
    fill($("category-list"), state.data.categories.map(function (c) {
      var n = counts[c.id] || 0;
      return h("li", { class: n ? "" : "zero" }, [
        h("button", { type: "button", onclick: function () { state.category = c.id; renderSkills(); location.hash = "skills"; } }, [
          h("span", { class: "cat-name", text: c.name }),
          h("span", { class: "cat-desc", text: c.description }),
          h("span", { class: "bar" }, [h("span", { style: "width:" + Math.round((n / max) * 100) + "%" })]),
          h("span", { class: "cat-count", text: String(n) })
        ])
      ]);
    }));
  }

  /* skills table */
  function matches(s) {
    if (state.category !== "all" && s.category !== state.category) return false;
    if (state.status !== "all" && s.status !== state.status) return false;
    var q = state.query.trim().toLowerCase();
    if (!q) return true;
    var hay = [s.name, s.description, s.owner, categoryName(s.category)]
      .concat((s.examples || []).map(function (e) { return e.title + " " + e.prompt; }))
      .join(" ").toLowerCase();
    return hay.indexOf(q) !== -1;
  }

  function renderCategoryFilter() {
    var counts = countBy("category");
    var items = [{ id: "all", name: "전체", n: state.data.skills.length }].concat(
      state.data.categories.filter(function (c) { return counts[c.id]; }).map(function (c) { return { id: c.id, name: c.name, n: counts[c.id] }; })
    );
    fill($("category-filter"), items.map(function (c) {
      return h("button", {
        type: "button", class: state.category === c.id ? "active" : "",
        onclick: function () { state.category = c.id; renderSkills(); }
      }, [c.name, h("span", { class: "count", text: String(c.n) })]);
    }));
  }

  function renderSkills() {
    renderCategoryFilter();
    document.querySelectorAll("#status-filter button").forEach(function (b) {
      b.classList.toggle("active", b.dataset.status === state.status);
    });
    var list = state.data.skills.filter(matches);
    $("skill-count").textContent = list.length + " / " + state.data.skills.length;
    $("empty").hidden = list.length > 0;
    fill($("skill-rows"), list.map(function (s) {
      return h("div", {
        class: "tr row", role: "row", tabindex: "0",
        onclick: function () { openSkill(s.name); },
        onkeydown: function (e) { if (e.key === "Enter") openSkill(s.name); }
      }, [
        h("div", { class: "row-name", role: "cell" }, [h("b", { text: s.name }), h("p", { text: s.description })]),
        h("span", { class: "cell cat", role: "cell", text: categoryName(s.category) }),
        h("span", { role: "cell" }, [h("span", { class: "status " + s.status, text: statusLabel(s.status) })]),
        h("span", { class: "cell num", role: "cell", text: String((s.examples || []).length) }),
        h("span", { class: "cell owner", role: "cell", text: "@" + s.owner })
      ]);
    }));
  }

  /* drawer */
  function findSkill(name) {
    return state.data.skills.find(function (x) { return x.name === name; });
  }

  function openSkill(name, fromHash) {
    if (!findSkill(name)) return;
    if (state.open !== name) state.tab = "overview";
    state.open = name;
    if (!fromHash) history.replaceState(null, "", "#skill=" + encodeURIComponent(name));
    renderDrawer();
    $("drawer").classList.add("open");
    $("drawer").setAttribute("aria-hidden", "false");
    $("drawer-backdrop").hidden = false;
    document.body.style.overflow = "hidden";
    $("drawer-close").focus();
  }

  function closeSkill() {
    if (!state.open) return;
    state.open = null;
    $("drawer").classList.remove("open");
    $("drawer").setAttribute("aria-hidden", "true");
    $("drawer-backdrop").hidden = true;
    document.body.style.overflow = "";
    history.replaceState(null, "", "#skills");
  }

  function renderDrawer() {
    var s = findSkill(state.open);
    var base = "https://github.com/" + state.data.repo + "/blob/main/" + s.path + "/";
    var examples = s.examples || [];
    $("drawer-title").textContent = s.name;
    $("drawer-sub").textContent = [categoryName(s.category), statusLabel(s.status), s.version ? "v" + s.version : "", "@" + s.owner].filter(Boolean).join(" · ");

    var tabs = [["overview", "개요"], ["examples", "사용 예시 " + examples.length], ["files", "파일 " + s.files.length]];
    fill($("drawer-tabs"), tabs.map(function (t) {
      var active = state.tab === t[0];
      return h("button", {
        type: "button", role: "tab", class: active ? "active" : "", "aria-selected": active ? "true" : "false",
        onclick: function () { state.tab = t[0]; renderDrawer(); }
      }, [t[1]]);
    }));

    var body = [];
    if (state.tab === "overview") {
      body.push(h("div", { class: "field-label", text: "설명" }));
      body.push(h("p", { class: "desc-full", text: s.description }));
      if (examples.length) {
        body.push(h("div", { class: "field-label", text: "대표 예시" }));
        body.push(h("div", { class: "example" }, [
          h("h4", { text: examples[0].title }),
          codeBlock(examples[0].prompt, true),
          examples[0].result ? h("p", { class: "muted small", text: examples[0].result }) : null
        ]));
      }
      body.push(h("div", { class: "field-label", text: "설치" }));
      body.push(codeBlock("scripts/install.sh " + s.name));
      body.push(h("p", { class: "muted small", text: "Claude Code에 설치하려면 --agent claude를 붙입니다." }));
      body.push(h("div", { class: "field-label", text: "정보" }));
      var rows = [["카테고리", categoryName(s.category)], ["상태", statusLabel(s.status)], ["담당", "@" + s.owner]];
      if (s.version) rows.push(["버전", s.version]);
      if (s.compatibility) rows.push(["필요 환경", s.compatibility]);
      body.push(h("dl", { class: "kv" }, rows.reduce(function (acc, r) {
        return acc.concat([h("dt", { text: r[0] }), h("dd", { text: r[1] })]);
      }, [])));
      body.push(h("a", { class: "ext-link", href: base + "SKILL.md", target: "_blank", rel: "noopener", html: "SKILL.md 원문 보기" + svg("external") }));
    } else if (state.tab === "examples") {
      if (!examples.length) body.push(h("p", { class: "muted", text: "아직 등록된 예시가 없습니다." }));
      else body.push(h("p", { class: "muted small", text: "Codex는 $스킬이름, Claude Code는 /스킬이름으로 부릅니다." }));
      examples.forEach(function (e) {
        body.push(h("div", { class: "example" }, [
          h("h4", { text: e.title }),
          codeBlock(e.prompt, true),
          e.result ? h("p", { class: "muted small", text: e.result }) : null
        ]));
      });
    } else {
      body.push(h("ul", { class: "files" }, s.files.map(function (f) {
        return h("li", {}, [h("a", { href: base + f, target: "_blank", rel: "noopener", text: f })]);
      })));
    }
    fill($("drawer-body"), body);
    $("drawer-body").scrollTop = 0;
  }

  /* navigation and theme */
  function watchSections() {
    var sections = ["overview", "skills", "contribute"].map($);
    var update = function () {
      var y = window.scrollY + 120;
      var current = "overview";
      sections.forEach(function (sec) { if (sec.offsetTop <= y) current = sec.id; });
      if (window.innerHeight + window.scrollY >= document.body.scrollHeight - 4) current = "contribute";
      document.querySelectorAll(".nav a").forEach(function (a) { a.classList.toggle("active", a.dataset.section === current); });
    };
    window.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    update();
  }

  function applyTheme(dark) {
    document.documentElement.classList.toggle("dark", dark);
    $("theme-toggle").innerHTML = svg(dark ? "sun" : "moon");
  }

  function handleHash() {
    var hash = decodeURIComponent(location.hash.replace("#", ""));
    if (hash.indexOf("skill=") === 0) openSkill(hash.slice(6), true);
    else if (state.open) closeSkill();
  }

  function setupStatic() {
    document.querySelectorAll("[data-icon]").forEach(function (el) { el.innerHTML = svg(el.dataset.icon); });
    $("repo-link").innerHTML = svg("github");
    document.querySelectorAll(".code[data-copy]").forEach(function (el) { attachCopy(el, el.textContent); });
    applyTheme(document.documentElement.classList.contains("dark"));
    $("theme-toggle").addEventListener("click", function () {
      var dark = !document.documentElement.classList.contains("dark");
      try { localStorage.setItem("skillhub-theme", dark ? "dark" : "light"); } catch (e) {}
      applyTheme(dark);
    });
  }

  function init(data) {
    state.data = data;
    $("search").addEventListener("input", function (e) { state.query = e.target.value; renderSkills(); });
    document.querySelectorAll("#status-filter button").forEach(function (b) {
      b.addEventListener("click", function () { state.status = b.dataset.status; renderSkills(); });
    });
    $("drawer-close").addEventListener("click", closeSkill);
    $("drawer-backdrop").addEventListener("click", closeSkill);
    document.addEventListener("keydown", function (e) { if (e.key === "Escape") closeSkill(); });
    window.addEventListener("hashchange", handleHash);
    renderStats();
    renderCategoryList();
    renderSkills();
    watchSections();
    handleHash();
  }

  setupStatic();
  fetch("catalog.json")
    .then(function (r) { return r.json(); })
    .then(init)
    .catch(function () { $("skill-count").textContent = "목록을 불러오지 못했습니다."; });
})();
