const state = { category: "all", query: "", curatedOnly: false, data: null };

const el = (tag, attrs = {}, ...children) => {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") node.className = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v);
  }
  for (const c of children) node.append(c);
  return node;
};

function renderCategories() {
  const nav = document.getElementById("categories");
  nav.replaceChildren();
  const counts = {};
  for (const s of state.data.skills) counts[s.category] = (counts[s.category] || 0) + 1;
  const items = [{ id: "all", name: "전체" }, ...state.data.categories];
  for (const c of items) {
    const n = c.id === "all" ? state.data.skills.length : counts[c.id] || 0;
    if (c.id !== "all" && n === 0) continue;
    nav.append(el("button", {
      class: state.category === c.id ? "chip active" : "chip",
      title: c.description || "",
      onclick: () => { state.category = c.id; render(); },
    }, c.name + " " + n));
  }
}

function card(skill) {
  const repo = state.data.repo;
  const installCmd = "scripts/install.sh " + skill.name;
  const category = state.data.categories.find(c => c.id === skill.category);
  const categoryName = category ? category.name : skill.category;
  const copyBtn = el("button", { class: "copy" }, "복사");
  copyBtn.addEventListener("click", async () => {
    await navigator.clipboard.writeText(installCmd);
    copyBtn.textContent = "복사됨";
    setTimeout(() => (copyBtn.textContent = "복사"), 1200);
  });
  const metaParts = [categoryName, "@" + skill.owner];
  if (skill.version) metaParts.push("v" + skill.version);
  metaParts.push("파일 " + skill.files.length + "개");
  return el("article", { class: "card" },
    el("div", { class: "card-head" },
      el("a", { href: "https://github.com/" + repo + "/tree/main/" + skill.path, class: "name" }, skill.name),
      el("span", { class: "badge " + skill.status }, skill.status === "curated" ? "검토 완료" : "실험 중"),
    ),
    el("p", { class: "desc", title: skill.description }, skill.description),
    el("p", { class: "meta" }, metaParts.join(" · ")),
    el("div", { class: "install" }, el("code", {}, installCmd), copyBtn),
  );
}

function render() {
  renderCategories();
  const q = state.query.trim().toLowerCase();
  const list = state.data.skills.filter(s =>
    (state.category === "all" || s.category === state.category) &&
    (!state.curatedOnly || s.status === "curated") &&
    (!q || (s.name + " " + s.description + " " + s.owner).toLowerCase().includes(q))
  );
  document.getElementById("count").textContent = "스킬 " + list.length + "개";
  document.getElementById("cards").replaceChildren(...list.map(card));
}

fetch("catalog.json")
  .then(r => r.json())
  .then(data => {
    state.data = data;
    document.getElementById("search").addEventListener("input", e => { state.query = e.target.value; render(); });
    document.getElementById("curated-only").addEventListener("change", e => { state.curatedOnly = e.target.checked; render(); });
    render();
  })
  .catch(() => { document.getElementById("count").textContent = "catalog.json을 불러오지 못했습니다."; });
