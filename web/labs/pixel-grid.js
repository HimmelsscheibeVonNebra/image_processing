const panel = document.querySelector("#pixel-playground");
const grid = panel.querySelector(".pixel-grid");
const brightness = panel.querySelector("#pixel-brightness");
const level = panel.querySelector("#pixel-level");
const gray = panel.querySelector("#pixel-gray");
const readout = panel.querySelector("#pixel-readout");
const colors = {
  ".": [48, 65, 89],
  r: [220, 72, 55],
  y: [237, 191, 65],
  g: [55, 170, 110],
  b: [60, 118, 223],
};
const pixels = [
  "........",
  ".rr.yyy.",
  ".rr.yyy.",
  "...b....",
  ".ggbbb..",
  ".gg.....",
].flatMap(row => [...row]);
const columns = 8;
let selected = 9;

const buttons = pixels.map((color, index) => {
  const button = document.createElement("button");
  button.type = "button";
  button.title = `(${index % columns}, ${Math.floor(index / columns)})`;
  button.setAttribute("aria-label", `픽셀 ${button.title}`);
  button.addEventListener("click", () => select(index));
  grid.append(button);
  return button;
});

function rgbAt(index) {
  const offset = Number(brightness.value);
  const rgb = colors[pixels[index]].map(channel => Math.min(255, Math.max(0, channel + offset)));
  if (gray.checked) {
    const [r, g, b] = rgb;
    return Array(3).fill(Math.round(0.299 * r + 0.587 * g + 0.114 * b));
  }
  return rgb;
}

function select(index) {
  buttons[selected].tabIndex = -1;
  buttons[selected].setAttribute("aria-pressed", "false");
  selected = index;
  buttons[selected].tabIndex = 0;
  buttons[selected].setAttribute("aria-pressed", "true");
  readout.textContent = `좌표 ${buttons[selected].title} · RGB (${rgbAt(selected).join(", ")})`;
}

function paint() {
  level.textContent = brightness.value;
  for (const [index, button] of buttons.entries()) {
    button.style.backgroundColor = `rgb(${rgbAt(index).join(",")})`;
  }
  select(selected);
}

grid.addEventListener("keydown", event => {
  const delta = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -columns, ArrowDown: columns }[event.key];
  if (!delta) return;
  event.preventDefault();
  const next = selected + delta;
  if (next < 0 || next >= buttons.length || (Math.abs(delta) === 1 && Math.floor(next / columns) !== Math.floor(selected / columns))) return;
  select(next);
  buttons[next].focus();
});
brightness.addEventListener("input", paint);
gray.addEventListener("change", paint);
panel.querySelector("#pixel-reset").addEventListener("click", () => {
  brightness.value = "0";
  gray.checked = false;
  paint();
});
for (const button of buttons) {
  button.tabIndex = -1;
  button.setAttribute("aria-pressed", "false");
}
paint();
