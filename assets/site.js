"use strict";

const $ = (query) => document.querySelector(query);
const menu = $(".menu");
const nav = $("#nav");
menu.hidden = false;

function toggleMenu(open) {
  menu.setAttribute("aria-expanded", String(open));
  nav.classList.toggle("open", open);
}

menu.addEventListener("click", () => toggleMenu(!nav.classList.contains("open")));
document.addEventListener("click", event => {
  if (!menu.contains(event.target)) toggleMenu(false);
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && nav.classList.contains("open")) {
    toggleMenu(false);
    menu.focus();
  }
});

const tools = $(".tools");
if (tools) {
  const section = $("#projects");
  const buttons = Array.from(tools.querySelectorAll("[data-topic]"));
  const cards = Array.from(section.querySelectorAll(".card"));
  const groups = section.querySelectorAll(".group-title");
  const pagers = section.querySelectorAll(".pager");
  const year = $(".year select");
  const search = $('input[type="search"]');
  const chinese = document.documentElement.lang === "zh-Hans";
  const normalize = text => text.normalize("NFKC").toLowerCase().replace(/[\s–—-]/g, "");
  const index = cards.map(card => normalize(card.dataset.search));
  const pageSize = 9;
  const featured = section.querySelectorAll(".pinned").length;
  let topic = "";

  function pageURL(page) {
    const url = new URL(location.href);
    const state = {topic, year: year.value, q: search.value.trim(), page: page > 1 ? page : ""};
    for (const [key, value] of Object.entries(state)) {
      if (value) url.searchParams.set(key, value);
      else url.searchParams.delete(key);
    }
    return url;
  }

  function pagination(current, total) {
    for (const pager of pagers) {
      pager.replaceChildren();
      pager.hidden = total <= 1;
      if (pager.hidden) continue;
      const add = (page, text, label) => {
        const a = document.createElement("a");
        const url = pageURL(page);
        url.hash = "projects";
        a.href = url.href;
        a.textContent = text;
        a.setAttribute("aria-label", label);
        if (page === current) a.setAttribute("aria-current", "page");
        pager.append(a);
      };
      if (current > 1) add(current - 1, "←", chinese ? "上一页" : "Previous page");
      for (let i = 1; i <= total; i++) {
        add(i, i, chinese ? "第 " + i + " 页" : "Page " + i);
      }
      if (current < total) add(current + 1, "→", chinese ? "下一页" : "Next page");
    }
  }

  function render(requested = 1) {
    const query = normalize(search.value);
    const filtered = topic || year.value || query;
    const matches = cards.filter((card, i) =>
      (!topic || card.dataset.topics.split(" ").includes(topic)) &&
      (!year.value || year.value === card.dataset.year) && index[i].includes(query));
    const count = matches.length;
    const first = !filtered && featured ? featured : pageSize;
    const pages = 1 + Math.ceil(Math.max(0, count - first) / pageSize);
    const page = Number.isInteger(requested) ? Math.max(1, Math.min(requested, pages)) : 1;
    const start = page === 1 ? 0 : first + (page - 2) * pageSize;
    const visible = new Set(matches.slice(start, start + (page === 1 ? first : pageSize)));
    for (const card of cards) card.hidden = !visible.has(card);
    for (const label of groups) label.hidden = Boolean(filtered || page !== 1);
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(topic === button.dataset.topic));
    }
    $("#empty").hidden = count !== 0;
    $("#projects .total").textContent = count;
    $("#count").textContent = chinese
      ? count + " 个项目，第 " + page + " 页，共 " + pages + " 页"
      : count + " projects, page " + page + " of " + pages;
    pagination(page, pages);
  }

  function restore() {
    const params = new URLSearchParams(location.search);
    const selected = params.get("topic");
    topic = buttons.some(b => b.dataset.topic === selected) ? selected : "";
    year.value = params.get("year") || "";
    if (year.selectedIndex < 0) year.value = "";
    search.value = params.get("q") || "";
    render(Number(params.get("page")));
  }

  function filter() {
    render();
    history.replaceState(null, "", pageURL(1));
  }

  function reset() {
    topic = year.value = search.value = "";
    filter();
    search.focus();
  }

  for (const button of buttons) {
    button.addEventListener("click", () => {
      topic = button.dataset.topic;
      filter();
    });
  }
  document.addEventListener("click", event => {
    const link = event.target.closest("[data-area], [data-show-all], .pager a");
    if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
    event.preventDefault();
    if (link.hasAttribute("aria-current")) return;
    history.pushState(null, "", link.href);
    restore();
    section.focus({preventScroll: true});
    section.scrollIntoView();
  });
  year.addEventListener("change", filter);
  search.addEventListener("input", filter);
  $("#empty button").addEventListener("click", reset);
  window.addEventListener("popstate", restore);
  window.addEventListener("pageshow", restore);
  tools.hidden = $(".controls").hidden = false;
  restore();
}

const copy = $("#copy");
if (copy) {
  const text = $("#copy span");
  const initial = text.textContent;
  let timer;
  copy.hidden = false;
  copy.addEventListener("click", async () => {
    const code = $("#citation pre code");
    try {
      await navigator.clipboard.writeText(code.textContent);
      text.textContent = copy.dataset.ok;
    } catch {
      window.getSelection().selectAllChildren(code);
      text.textContent = copy.dataset.manual;
    }
    clearTimeout(timer);
    timer = setTimeout(() => { text.textContent = initial; }, 2500);
  });
}

$(".language").addEventListener("click", event => {
  const destination = new URL(event.currentTarget.href);
  if (tools) {
    const params = new URLSearchParams(location.search);
    for (const key of ["topic", "year", "q", "page"]) {
      if (params.has(key)) destination.searchParams.set(key, params.get(key));
      else destination.searchParams.delete(key);
    }
  }
  destination.hash = location.hash;
  event.currentTarget.href = destination;
});
