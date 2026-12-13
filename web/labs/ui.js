import { setupDetector } from "./yolo-ui.js?v=4";
import { frameArguments, localVideoError, LOCAL_VIDEO_NAME } from "./video-input.js";

const panel = document.querySelector("[data-lab]");
const kind = panel.dataset.lab;
const editor = panel.querySelector("textarea");
const fps = panel.querySelector("#lab-fps");
const sample = panel.querySelector("#lab-sample");
const video = panel.querySelector("video");
const upload = panel.querySelector("#lab-video-file");
const useExample = panel.querySelector("#lab-use-example");
const start = panel.querySelector("#lab-start");
const previewStatus = panel.querySelector("#lab-preview-status");
const detector = panel.querySelector("#yolo-lab");
const setFrames = detector ? setupDetector(detector, encodeVideo) : null;
const limit = panel.querySelector("#lab-limit");
const command = panel.querySelector("#lab-command");
const run = panel.querySelector("#lab-run");
const stop = panel.querySelector("#lab-stop");
const reset = panel.querySelector("#lab-reset");
const status = panel.querySelector("#lab-status");
const log = panel.querySelector("#lab-log");
const gallery = panel.querySelector("#lab-gallery");
const workerURL = new URL("worker.js?v=4", import.meta.url);
let worker;
let timer;
let imageURLs = [];
let previewURL;
let extractionFPS;
let videoRequest;

function clearResults() {
  for (const url of imageURLs) URL.revokeObjectURL(url);
  imageURLs = [];
  gallery.replaceChildren();
  setFrames?.([]);
  log.textContent = "";
}

function setRunning(running) {
  run.disabled = running || Boolean(localVideoError(upload?.files[0]));
  stop.disabled = !running;
  if (sample) {
    sample.disabled = running;
    upload.disabled = running;
    start.disabled = running;
    fps.disabled = running;
    limit.disabled = running;
    useExample.disabled = running || !upload.files.length;
  }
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

function encodeVideo(frames, rate, width, height, signal) {
  return new Promise((resolve, reject) => {
    const abort = () => {
      worker?.terminate();
      worker = undefined;
      videoRequest = undefined;
      reject(signal.reason);
    };
    const settle = (callback, value) => {
      signal.removeEventListener("abort", abort);
      videoRequest = undefined;
      callback(value);
    };
    if (signal.aborted) {
      reject(signal.reason);
      return;
    }
    worker ??= startWorker();
    videoRequest = { resolve: bytes => settle(resolve, bytes), reject: error => settle(reject, error) };
    signal.addEventListener("abort", abort, { once: true });
    try {
      worker.postMessage({ kind: "encode", frames, fps: rate, width, height }, frames);
    } catch (error) {
      videoRequest.reject(error);
    }
  });
}

function startWorker() {
  const engine = new Worker(workerURL);
  engine.onmessage = ({ data: { type, value } }) => {
    if (engine !== worker) return;
    if (type === "video") {
      videoRequest?.resolve(value);
      return;
    }
    if (videoRequest) {
      if (type === "log") log.textContent = (log.textContent + value + "\n").slice(-18000);
      if (type === "error") videoRequest.reject(new Error(value));
      return;
    }
    if (type === "status") status.textContent = value;
    if (type === "log") log.textContent = (log.textContent + value + "\n").slice(-18000);
    if (type === "error") {
      log.textContent += "\n" + value;
      finish("실행에 실패했습니다. 아래 로그를 확인한 뒤 다시 시도하세요.", true);
    }
    if (type === "done") {
      showImages(value);
      setFrames?.(value, extractionFPS);
      finish(value.length ? `완료 · PNG ${value.length}개`
        : "추출된 프레임이 없습니다. 시작 시간을 앞당기거나 초당 추출 수를 바꿔 보세요.");
    }
  };
  engine.onerror = () => {
    if (engine !== worker) return;
    const text = "실행 환경을 열지 못했습니다. HTTP로 페이지를 열고 다시 시도하세요.";
    if (videoRequest) videoRequest.reject(new Error(text));
    else finish(text, true);
  };
  return engine;
}

function settings() {
  return { kind, fps: Number(fps.value), limit: Number(limit.value),
    sample: sample.value, file: upload.files[0], start: Number(start.value) };
}

function updateCommand() {
  const input = settings();
  const args = frameArguments({
    ...input, filename: input.file ? LOCAL_VIDEO_NAME : input.sample, local: Boolean(input.file),
  });
  command.textContent = "ffmpeg " + args.map(arg => arg.includes("'") ? `"${arg}"` : arg).join(" ");
}

if (fps) {
  if (new URLSearchParams(location.search).get("sample") === "objects") sample.value = "objects.webm";
  function updateSource() {
    clearResults();
    const file = upload.files[0];
    const error = localVideoError(file);
    const previousURL = previewURL;
    previewURL = file && !error ? URL.createObjectURL(file) : undefined;
    previewStatus.textContent = "";
    if (error) {
      video.removeAttribute("src");
      video.load();
    } else {
      video.src = previewURL || new URL(sample.value, workerURL);
    }
    if (previousURL) URL.revokeObjectURL(previousURL);
    start.value = "0";
    updateCommand();
    status.textContent = error || "실행을 누르면 결과가 표시됩니다.";
    setRunning(false);
  }
  video.addEventListener("error", () => {
    if (previewURL) previewStatus.textContent = "브라우저에서 미리보기를 열 수 없습니다. FFmpeg 프레임 추출을 시도할 수 있습니다.";
  });
  sample.addEventListener("change", () => {
    upload.value = "";
    updateSource();
  });
  useExample.addEventListener("click", () => {
    upload.value = "";
    updateSource();
  });
  upload.addEventListener("change", updateSource);
  for (const field of [fps, limit, start]) field.addEventListener("input", updateCommand);
  updateSource();
}

reset?.addEventListener("click", () => {
  editor.value = editor.defaultValue;
  editor.focus();
});

stop.addEventListener("click", () => finish("실행을 중지했습니다.", true));
run.addEventListener("click", () => {
  if (start && !start.reportValidity()) return;
  setRunning(true);
  clearResults();
  status.textContent = "실행 준비 중…";
  try {
    worker ??= startWorker();
    const input = editor
      ? { kind, code: editor.value }
      : settings();
    extractionFPS = input.fps;
    worker.postMessage(input);
    timer = setTimeout(() => finish("실행 시간이 초과됐습니다. 다시 시도하세요.", true), 120000);
  } catch (error) {
    log.textContent = String(error);
    finish("실행 환경을 열지 못했습니다.", true);
  }
});
