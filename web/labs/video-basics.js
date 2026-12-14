const lab = document.querySelector("#video-basics-lab");
const canvas = lab.querySelector("canvas");
const painter = canvas.getContext("2d");
const duration = 2;
const fpsInput = lab.querySelector("#basics-fps");
const sampleInput = lab.querySelector("#basics-sample");
const track = lab.querySelector("#basics-track");
const seek = lab.querySelector("#basics-seek");
const status = lab.querySelector("#basics-status");
const summary = lab.querySelector("#basics-summary");
const play = lab.querySelector("#basics-play");
const previous = lab.querySelector("#basics-prev");
const next = lab.querySelector("#basics-next");
let frame = 0;
let timer;

const fps = () => Number(fpsInput.value);
const count = () => duration * fps();
const step = () => fps() / Number(sampleInput.value);

function render() {
  const seconds = frame / fps();
  const selected = frame % step() === 0;
  painter.fillStyle = "#e5eef8";
  painter.fillRect(0, 0, canvas.width, canvas.height);
  painter.fillStyle = "#a7b9cf";
  painter.fillRect(0, 130, canvas.width, 4);
  painter.fillStyle = "#0b6457";
  painter.fillRect(22 + seconds / duration * 245, 86, 44, 44);
  status.textContent = `프레임 ${frame + 1}/${count()} · ${seconds.toFixed(3)}초 · ${selected ? "추출 대상" : "건너뜀"}`;
  seek.value = frame;
  seek.setAttribute("aria-valuetext", status.textContent);
  previous.disabled = frame === 0;
  next.disabled = frame === count() - 1;
  for (const button of track.children) {
    button.setAttribute("aria-pressed", String(Number(button.dataset.frame) === frame));
  }
}

function pause() {
  clearInterval(timer);
  timer = undefined;
  play.textContent = "재생";
}

function go(index) {
  pause();
  frame = Math.max(0, Math.min(count() - 1, index));
  render();
}

function resetTimeline() {
  pause();
  frame = 0;
  seek.max = count() - 1;
  track.replaceChildren();
  for (let index = 0; index < count(); index++) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.frame = index;
    if (index % step() === 0) button.classList.add("is-sampled");
    button.textContent = index + 1;
    button.setAttribute("aria-label", `프레임 ${index + 1}${index % step() ? "" : ", 추출 대상"}`);
    button.addEventListener("click", () => go(index));
    track.append(button);
  }
  const kept = duration * Number(sampleInput.value);
  summary.textContent = `320×180 · ${duration}초 · 원본 ${count()}장 중 ${kept}장 추출`;
  render();
}

play.addEventListener("click", () => {
  if (timer !== undefined) {
    pause();
    return;
  }
  if (frame === count() - 1) frame = 0;
  render();
  play.textContent = "일시 정지";
  timer = setInterval(() => {
    if (frame === count() - 1) pause();
    else {
      frame++;
      render();
    }
  }, 1000 / fps());
});
previous.addEventListener("click", () => go(frame - 1));
next.addEventListener("click", () => go(frame + 1));
seek.addEventListener("input", () => go(Number(seek.value)));
fpsInput.addEventListener("change", resetTimeline);
sampleInput.addEventListener("change", resetTimeline);
resetTimeline();
