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

// Keep one tab stop per group, whether the content is filtered or switched.
document.addEventListener("keydown", event => {
  if (event.altKey || event.ctrlKey || event.metaKey) return;
  const tab = event.target.closest('[role="tab"]');
  if (!tab) return;
  const tabs = Array.from(tab.closest('[role="tablist"]').querySelectorAll('[role="tab"]'));
  const i = tabs.indexOf(tab);
  const targets = {ArrowRight: (i + 1) % tabs.length, ArrowLeft: (i + tabs.length - 1) % tabs.length,
    Home: 0, End: tabs.length - 1};
  const next = tabs[targets[event.key]];
  if (!next) return;
  event.preventDefault();
  next.focus({preventScroll: true});
  next.click();
  next.scrollIntoView({block: "nearest", inline: "nearest"});
});

function tooltips() {
  const tip = document.createElement("div");
  tip.id = "control-hint";
  tip.setAttribute("role", "tooltip");
  tip.hidden = true;
  document.body.append(tip);
  let owner;

  function hide() {
    if (owner) owner.removeAttribute("aria-describedby");
    owner = null;
    tip.hidden = true;
  }

  function show(target) {
    if (!target || target === owner || target.disabled) return;
    hide();
    owner = target;
    tip.textContent = target.dataset.tip;
    tip.hidden = false;
    owner.setAttribute("aria-describedby", tip.id);
    const box = owner.getBoundingClientRect();
    const left = box.left + (box.width - tip.offsetWidth) / 2;
    tip.style.left = Math.max(8, Math.min(left, innerWidth - tip.offsetWidth - 8)) + "px";
    const top = box.top - tip.offsetHeight - 9;
    tip.style.top = Math.min(top > 6 ? top : box.bottom + 9, innerHeight - tip.offsetHeight - 8) + "px";
  }
  document.addEventListener("pointerover", e => {
    if (e.pointerType !== "touch") show(e.target.closest("[data-tip]"));
  });
  document.addEventListener("focusin", e => {
    if (e.target.matches(":focus-visible")) show(e.target.closest("[data-tip]"));
  });
  document.addEventListener("pointerout", e => {
    if (owner?.contains(e.target) && !owner.contains(e.relatedTarget)) hide();
  });
  document.addEventListener("focusout", e => { if (owner === e.target) hide(); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") hide(); });
  document.addEventListener("click", e => { if (e.detail) hide(); }, true);
  window.addEventListener("scroll", hide, {passive: true, capture: true});
  window.addEventListener("resize", hide);
}
tooltips();

// Fast and cached images never show placeholders. A stalled request leaves
// the text usable, with an indeterminate progress bar in the image slot.
function watchImage(frame) {
  const image = frame.querySelector("img");
  if (image.complete || frame.hasAttribute("aria-busy")) return;
  frame.setAttribute("aria-busy", "true");
  const delay = setTimeout(() => frame.classList.add("pending"), 140);
  const slow = setTimeout(() => {
    frame.classList.remove("pending");
    const progress = document.createElement("progress");
    progress.setAttribute("aria-label", document.documentElement.lang.startsWith("zh")
      ? "图片加载中" : "Loading image");
    frame.append(progress);
  }, 10000);
  function finish() {
    clearTimeout(delay);
    clearTimeout(slow);
    frame.classList.remove("pending");
    frame.removeAttribute("aria-busy");
    frame.querySelector("progress")?.remove();
    image.removeEventListener("load", finish);
    image.removeEventListener("error", finish);
  }
  image.addEventListener("load", finish);
  image.addEventListener("error", finish);
}

function setupCarousel(hero) {
  const slides = Array.from(hero.querySelectorAll(".slide"));
  let current = 0;
  watchImage(slides[0]);
  if (slides.length < 2) return;
  const controls = hero.querySelector(".carousel-controls");
  controls.hidden = false;
  function step(direction) {
    const old = slides[current];
    const moveFocus = old.contains(document.activeElement);
    current = (current + direction + slides.length) % slides.length;
    old.hidden = true;
    const slide = slides[current];
    slide.hidden = false;
    watchImage(slide);
    controls.querySelector(".current").textContent = current + 1;
    controls.querySelector(".slide-title").textContent = slide.querySelector("h1,h2").innerText + " ";
    if (moveFocus) slide.querySelector("a").focus({preventScroll: true});
  }
  hero.querySelector(".slide-prev").onclick = () => step(-1);
  hero.querySelector(".slide-next").onclick = () => step(1);
  hero.addEventListener("keydown", event => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.key !== "ArrowRight" && event.key !== "ArrowLeft") return;
    event.preventDefault();
    step(event.key === "ArrowRight" ? 1 : -1);
  });

  // A vertical gesture belongs to page scrolling. A tap still follows the CTA.
  let start;
  hero.addEventListener("pointerdown", e => {
    if (!e.isPrimary || e.button !== 0 || e.target.closest("button")) {
      start = null;
      return;
    }
    start = e;
  });
  hero.addEventListener("pointercancel", () => { start = null; });
  hero.addEventListener("pointerup", e => {
    if (!start || start.pointerId !== e.pointerId) return;
    const dx = e.clientX - start.clientX, dy = e.clientY - start.clientY;
    start = null;
    if (Math.abs(dx) < 45 || Math.abs(dx) < Math.abs(dy) * 1.35) return;
    step(dx < 0 ? 1 : -1);
  });
}

function setupResearch() {
  const choice = $("#multiple-areas");
  const areas = Array.from(document.querySelectorAll("details.area"));
  let latest = areas.find(a => a.open);
  function group() {
    for (const area of areas) {
      if (choice.checked) area.removeAttribute("name");
      else {
        if (area !== latest) area.open = false;
        area.setAttribute("name", "research-areas");
      }
    }
  }
  for (const area of areas) {
    area.addEventListener("toggle", () => {
      if (!area.open) return;
      latest = area;
      if (!choice.checked) group();
    });
  }
  choice.onchange = () => {
    if (!latest?.open) latest = areas.find(a => a.open);
    group();
  };
  choice.closest("label").hidden = false;
  group();
}

if ($(".paper-heading")) watchImage($(".paper-heading"));
if ($(".hero")) {
  setupCarousel($(".hero"));
  setupResearch();
}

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
  const panel = $("#project-results");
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
        if (text === "←" || text === "→") a.dataset.tip = label;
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
      const selected = topic === button.dataset.topic;
      button.setAttribute("aria-selected", String(selected));
      button.tabIndex = selected ? 0 : -1;
      if (selected) {
        panel.setAttribute("aria-labelledby", button.id);
        const strip = button.parentElement;
        const pos = button.getBoundingClientRect().left - strip.getBoundingClientRect().left;
        if (pos < 0 || pos + button.offsetWidth > strip.clientWidth) {
          strip.scrollLeft += pos - (strip.clientWidth - button.offsetWidth) / 2;
        }
      }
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
