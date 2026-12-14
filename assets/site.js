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
  const buttons = Array.from(document.querySelectorAll("[data-topic]"));
  const cards = Array.from(document.querySelectorAll(".card"));
  const year = $("select");
  const search = $('input[type="search"]');
  const chinese = document.documentElement.lang === "zh-Hans";
  const normalize = text => text.normalize("NFKC").toLowerCase().replace(/[\s–—-]/g, "");
  const index = cards.map(card => normalize(card.dataset.search));
  let topic = "";

  function filter() {
    const query = normalize(search.value);
    let count = 0;
    for (const button of buttons) {
      button.setAttribute("aria-pressed", String(topic === button.dataset.topic));
    }
    cards.forEach((card, i) => {
      const fields = card.dataset;
      card.hidden = Boolean((topic && !fields.topics.split(" ").includes(topic)) ||
        (year.value && year.value !== fields.year) || !index[i].includes(query));
      if (!card.hidden) count++;
    });
    $("#empty").hidden = count !== 0;
    $("#count").textContent = chinese ? count + " 个项目" : count + (count === 1 ? " project" : " projects");
  }

  for (const button of buttons) {
    button.addEventListener("click", () => {
      topic = button.dataset.topic;
      filter();
    });
  }
  year.addEventListener("change", filter);
  search.addEventListener("input", filter);
  $("#empty button").addEventListener("click", () => {
    topic = year.value = search.value = "";
    filter();
    search.focus();
  });
  window.addEventListener("pageshow", filter);
  tools.hidden = false;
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
  event.currentTarget.hash = location.hash;
});
