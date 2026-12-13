import { setupDetector } from "./yolo-ui.js";

const panel = document.querySelector("[data-lab]");
const kind = panel.dataset.lab;
const editor = panel.querySelector("textarea");
const fps = panel.querySelector("#lab-fps");
const sample = panel.querySelector("#lab-sample");
const video = panel.querySelector("video");
const detector = panel.querySelector("#yolo-lab");
const setFrames = detector ? setupDetector(detector) : null;
const limit = panel.querySelector("#lab-limit");
const command = panel.querySelector("#lab-command");
const run = panel.querySelector("#lab-run");
const stop = panel.querySelector("#lab-stop");
const reset = panel.querySelector("#lab-reset");
const status = panel.querySelector("#lab-status");
const log = panel.querySelector("#lab-log");
const gallery = panel.querySelector("#lab-gallery");
const workerURL = new URL("worker.js?v=2", import.meta.url);
let worker;
let timer;
let imageURLs = [];

function clearResults() {
  for (const url of imageURLs) URL.revokeObjectURL(url);
  imageURLs = [];
  gallery.replaceChildren();
  setFrames?.([]);
  log.textContent = "";
}

function setRunning(running) {
  run.disabled = running;
  stop.disabled = !running;
  if (sample) sample.disabled = running;
  if (reset) reset.disabled = running;
}

function finish(text, terminate = false) {
  clearTimeout(timer);
  if (terminate) {
    worker?.terminate();
    worker = undefined;
  }
  status.textContent = text;
  setRunning(false);
}

function showImages(images) {
  for (const { name, bytes } of images) {
    const url = URL.createObjectURL(new Blob([bytes], { type: "image/png" }));
    imageURLs.push(url);
    const figure = document.createElement("figure");
    const image = document.createElement("img");
    image.src = url;
    image.alt = name;
    const caption = document.createElement("figcaption");
    const download = document.createElement("a");
    download.href = url;
    download.download = name;
    download.textContent = name;
    caption.append(download);
    figure.append(image, caption);
    gallery.append(figure);
  }
}

function startWorker() {
  const engine = new Worker(workerURL);
  engine.onmessage = ({ data: { type, value } }) => {
    if (engine !== worker) return;
    if (type === "status") status.textContent = value;
    if (type === "log") log.textContent = (log.textContent + value + "\n").slice(-18000);
    if (type === "error") {
      log.textContent += "\n" + value;
      finish("실행에 실패했습니다. 아래 로그를 확인한 뒤 다시 시도하세요.", true);
    }
    if (type === "done") {
      showImages(value);
      setFrames?.(value);
      finish(`완료 · PNG ${value.length}개`);
    }
  };
  engine.onerror = () => finish("실행 환경을 열지 못했습니다. HTTP로 페이지를 열고 다시 시도하세요.", true);
  return engine;
}

function updateCommand() {
  command.textContent = `ffmpeg -i ${sample.value} -vf "fps=${fps.value}" -frames:v ${limit.value} frame-%02d.png`;
}

if (fps) {
  if (new URLSearchParams(location.search).get("sample") === "objects") sample.value = "objects.webm";
  function updateSample() {
    video.src = new URL(sample.value, workerURL);
    clearResults();
    status.textContent = "실행을 누르면 결과가 표시됩니다.";
    updateCommand();
  }
  sample.addEventListener("change", updateSample);
  updateSample();
  fps.addEventListener("change", updateCommand);
  limit.addEventListener("change", updateCommand);
  updateCommand();
}

reset?.addEventListener("click", () => {
  editor.value = editor.defaultValue;
  editor.focus();
});

stop.addEventListener("click", () => finish("실행을 중지했습니다.", true));
run.addEventListener("click", () => {
  setRunning(true);
  clearResults();
  status.textContent = "실행 준비 중…";
  try {
    worker ??= startWorker();
    const input = editor
      ? { kind, code: editor.value }
      : { kind, fps: Number(fps.value), limit: Number(limit.value), sample: sample.value };
    worker.postMessage(input);
    timer = setTimeout(() => finish("실행 시간이 초과됐습니다. 다시 시도하세요.", true), 120000);
  } catch (error) {
    log.textContent = String(error);
    finish("실행 환경을 열지 못했습니다.", true);
  }
});
