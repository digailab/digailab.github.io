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
  const year = $(".year select");
  const search = $('input[type="search"]');
  const chinese = document.documentElement.lang === "zh-Hans";
  const normalize = text => text.normalize("NFKC").toLowerCase().replace(/[\s–—-]/g, "");
  const index = cards.map(card => normalize(card.dataset.search));
  let topic = "";

  function readTopic() {
    const selected = new URLSearchParams(location.search).get("topic");
    topic = buttons.some(b => b.dataset.topic === selected) ? selected : "";
    filter();
  }

  function selectTopic(next, jump) {
    topic = next;
    const url = new URL(location.href);
    if (topic) url.searchParams.set("topic", topic);
    else url.searchParams.delete("topic");
    if (jump) {
      year.value = search.value = "";
      url.hash = "projects";
      history.pushState(null, "", url);
    } else {
      history.replaceState(null, "", url);
    }
    filter();
    if (jump) {
      $("#projects").focus({preventScroll: true});
      $("#projects").scrollIntoView();
    }
  }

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
    $("#projects .total").textContent = count;
    $("#count").textContent = chinese ? count + " 个项目" : count + (count === 1 ? " project" : " projects");
  }

  for (const button of buttons) {
    button.addEventListener("click", () => {
      selectTopic(button.dataset.topic, false);
    });
  }
  for (const link of document.querySelectorAll("[data-area], [data-show-all]")) {
    link.addEventListener("click", event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      selectTopic(link.dataset.area || "", true);
    });
  }
  year.addEventListener("change", filter);
  search.addEventListener("input", filter);
  $("#empty button").addEventListener("click", () => {
    year.value = search.value = "";
    selectTopic("", false);
    search.focus();
  });
  window.addEventListener("popstate", readTopic);
  window.addEventListener("pageshow", readTopic);
  tools.hidden = $(".controls").hidden = false;
  readTopic();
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
  const topic = new URLSearchParams(location.search).get("topic");
  if (tools && topic) destination.searchParams.set("topic", topic);
  destination.hash = location.hash;
  event.currentTarget.href = destination;
});
