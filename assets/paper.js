"use strict";

const zh = document.documentElement.lang.startsWith("zh");

function element(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// Each navigation link and section share an ID across the two translations.
const links = Array.from(document.querySelectorAll(".anchors a"));
const sections = links.map(a => document.getElementById(a.hash.substring(1)));
const picker = element("label", "section-picker", zh ? "目录" : "On this page");
const menuSelect = element("select");
links.forEach(a => menuSelect.add(new Option(a.textContent, a.hash)));
picker.append(menuSelect);
document.querySelector(".index-inner").prepend(picker);
menuSelect.addEventListener("change", () => { location.hash = menuSelect.value; });
let active;
function updateIndex() {
  const bottom = window.scrollY + innerHeight >= document.documentElement.scrollHeight - 2;
  const i = bottom ? links.length - 1 : sections.findLastIndex(s => s.getBoundingClientRect().top <= 115);
  const next = links[Math.max(0, i)];
  if (active === next) return;
  active?.removeAttribute("aria-current");
  next.setAttribute("aria-current", "location");
  active = next;
  menuSelect.value = next.hash;
  const strip = next.parentElement;
  if (strip.scrollWidth > strip.clientWidth) {
    strip.scrollLeft += next.getBoundingClientRect().left - strip.getBoundingClientRect().left
      - (strip.clientWidth - next.offsetWidth) / 2;
  }
}
addEventListener("scroll", updateIndex, {passive: true});
addEventListener("resize", updateIndex);
addEventListener("load", updateIndex);
updateIndex();

function enlargeFigures() {
  const dialog = element("dialog", "lightbox");
  const close = element("button", "", "×");
  const full = element("img");
  close.setAttribute("aria-label", zh ? "关闭" : "Close");
  const viewport = element("div", "image-viewport");
  viewport.tabIndex = 0;
  viewport.append(full);
  dialog.append(close, viewport);
  document.body.append(dialog);
  dialog.addEventListener("click", e => {
    if (e.target !== full) dialog.close();
  });
  for (const image of document.querySelectorAll(".manuscript figure img")) {
    const button = element("button", "diagram");
    button.setAttribute("aria-label", (zh ? "放大查看 " : "Enlarge ") + image.alt);
    image.replaceWith(button);
    button.append(image);
    button.addEventListener("click", () => {
      full.src = image.src;
      full.alt = image.alt;
      dialog.setAttribute("aria-label", image.alt);
      dialog.showModal();
      viewport.scrollLeft = 0;
    });
  }
}

// The Markdown table stays readable without JS and is the sole source of chart data.
function compare(figure) {
  const table = figure.querySelector("table");
  const values = row => Array.from(row.cells, cell => cell.textContent.trim());
  const fields = values(table.tHead.rows[0]);
  const rows = Array.from(table.tBodies[0].rows, values);
  if (fields.slice(0, 3).join("|") !== "Model|Method|Params (%)" || fields.length < 4 ||
      rows.length % 2 || rows.some(row => row.slice(2).some(s =>
        !s || !Number.isFinite(+s) || +s < 0 || +s > 100))) return;
  const pairs = [];
  for (let j = 0; j < rows.length; j += 2) {
    const a = rows[j], b = rows[j + 1];
    if (a[0] !== b[0] || a[1] === b[1]) return;
    pairs.push([a,b]);
  }
  const controls = element("div", "plot-controls");
  const select = element("select");
  select.setAttribute("aria-label", zh ? "选择基础模型" : "Select base model");
  pairs.forEach(([a], i) => select.add(new Option(a[0], i)));
  select.selectedIndex = pairs.length - 1;
  const key = element("div", "series-key");
  const plot = element("div", "scores");
  const unit = element("div", "plot-unit",
    zh ? "得分（%） · 右列为相对基线的百分点差" : "Score (%) · Change from baseline in percentage points");
  plot.setAttribute("aria-live", "polite");
  controls.append(select, key);
  const details = element("details");
  details.append(element("summary", "", zh ? "展开或收起完整数据表" : "Full results table"), table.parentElement);
  table.classList.add("paired");
  figure.append(controls, unit, plot, details);

  function show() {
    const pair = pairs[select.selectedIndex];
    key.replaceChildren(...pair.map(r => element("span", "", r[1])));
    plot.replaceChildren();
    for (let i = 3; i < fields.length; i++) {
      const group = element("div", "benchmark");
      group.append(element("b", "", fields[i]));
      for (const row of pair) {
        const score = element("div", "score");
        const bar = element("span", "score-bar");
        const mark = element("i");
        mark.style.width = row[i] + "%";
        bar.append(mark);
        score.append(element("span", "sr", row[1] + " "), bar, element("span", "", row[i]));
        group.append(score);
      }
      const precision = Math.max(1, ...pair.map(row => row[i].split(".")[1]?.length || 0));
      const diff = Number((pair[1][i] - pair[0][i]).toFixed(precision));
      const sign = diff > 0 ? "+" : "";
      const delta = element("span", "change" + (diff < 0 ? " negative" : ""), sign + diff.toFixed(precision));
      delta.title = zh ? "准确率之差（百分点）" : "Difference in percentage points";
      group.append(delta);
      plot.append(group);
    }
  }
  select.addEventListener("change", show);
  show();
}

for (const figure of document.querySelectorAll(".results-table")) compare(figure);
enlargeFigures();
