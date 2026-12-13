import { detectionLabel, drawDetections } from "./yolo-overlay.js";

export function setupDetector(panel, encodeVideo) {
  const frames = panel.querySelector("#detect-frame");
  const confidence = panel.querySelector("#detect-confidence");
  const submit = panel.querySelector("#detect-run");
  const batch = panel.querySelector("#detect-all");
  const stop = panel.querySelector("#detect-stop");
  const status = panel.querySelector("#detect-status");
  const canvas = panel.querySelector("#detect-canvas");
  const results = panel.querySelector("#detect-results");
  const output = panel.querySelector("#detect-video-output");
  const video = output.querySelector("video");
  const download = output.querySelector("a");
  let worker;
  let job;
  let timer;
  let images = [];
  let source;
  let videoURL;

  function clearImage() {
    canvas.hidden = true;
    results.replaceChildren();
  }

  function clearVideo() {
    if (videoURL) {
      video.removeAttribute("src");
      video.load();
      download.removeAttribute("href");
      URL.revokeObjectURL(videoURL);
      videoURL = undefined;
    }
    output.hidden = true;
  }

  function updateControls() {
    submit.disabled = batch.disabled = frames.disabled = Boolean(job) || !images.length;
    confidence.disabled = Boolean(job);
    stop.disabled = !job;
  }

  function finish(message) {
    clearTimeout(timer);
    job = undefined;
    if (message) status.textContent = message;
    updateControls();
  }

  function cancel(message) {
    job?.abort();
    if (job) {
      worker?.terminate();
      worker = undefined;
    }
    finish(message);
  }

  async function show(png, boxes, current) {
    const image = await createImageBitmap(new Blob([png], { type: "image/png" }));
    try {
      if (current !== job) return;
      drawDetections(canvas, image, boxes);
      for (const box of boxes) {
        const li = document.createElement("li");
        const coordinates = [box.x1, box.y1, box.x2, box.y2].map(Math.round).join(", ");
        li.textContent = `${detectionLabel(box)} · 박스 (${coordinates})`;
        results.append(li);
      }
      canvas.hidden = false;
      finish(boxes.length ? `검출 완료 · 객체 ${boxes.length}개`
        : "설정한 신뢰도 기준을 넘은 객체가 없습니다.");
    } finally {
      image.close();
    }
  }

  async function showVideo(detections, framesWithDetections, current, input) {
    status.textContent = "검출 박스와 신뢰도를 영상에 합성하는 중…";
    const rendered = [];
    const frameCanvas = document.createElement("canvas");
    for (const [index, frame] of images.entries()) {
      const image = await createImageBitmap(new Blob([frame.bytes], { type: "image/png" }));
      try {
        if (current !== job) return;
        drawDetections(frameCanvas, image, detections[index]);
      } finally {
        image.close();
      }
      const width = Math.ceil(frameCanvas.width / 2) * 2;
      const height = Math.ceil(frameCanvas.height / 2) * 2;
      rendered.push(frameCanvas.getContext("2d").getImageData(0, 0, width, height).data.buffer);
      if (current !== job) return;
    }
    status.textContent = "FFmpeg로 결과 영상을 만드는 중…";
    const bytes = await encodeVideo(rendered, input, Math.ceil(frameCanvas.width / 2) * 2, Math.ceil(frameCanvas.height / 2) * 2, current.signal);
    if (current !== job) return;
    videoURL = URL.createObjectURL(new Blob([bytes], { type: "video/mp4" }));
    video.src = videoURL;
    download.href = videoURL;
    output.hidden = false;
    finish(`결과 영상 완료 · ${images.length}프레임 · 검출된 프레임 ${framesWithDetections}개`);
  }

  function run(all) {
    const selected = images[Number(frames.value)];
    if (job || !selected) return;
    job = new AbortController();
    const current = job;
    const inputSource = source;
    updateControls();
    clearImage();
    if (all) clearVideo();
    status.textContent = "검출 실행 준비 중…";
    try {
      worker ??= new Worker(new URL("yolo-worker.js?v=4", import.meta.url), { type: "module" });
      worker.onerror = () => {
        if (current === job) cancel("YOLO 실행 환경을 열지 못했습니다. 다시 시도하세요.");
      };
      worker.onmessage = async ({ data }) => {
        if (current !== job) return;
        try {
          if (data.status) status.textContent = data.status;
          if (data.error) cancel(`검출 실패: ${data.error}`);
          if (data.detections) await show(selected.bytes, data.detections, current);
          if (data.batch) await showVideo(data.batch, data.framesWithDetections, current, inputSource);
        } catch (error) {
          if (current === job) cancel(`결과를 만드는 데 실패했습니다: ${error.message}`);
        }
      };
      const input = all ? { frames: images.map(image => image.bytes) } : { png: selected.bytes };
      worker.postMessage({ ...input, confidence: Number(confidence.value) });
      timer = setTimeout(() => cancel("실행 시간이 초과됐습니다. 다시 시도하세요."), 180000);
    } catch (error) {
      cancel(error.message);
    }
  }

  submit.addEventListener("click", () => run(false));
  batch.addEventListener("click", () => run(true));
  stop.addEventListener("click", () => cancel("검출을 중지했습니다."));

  return function setFrames(next, input) {
    cancel();
    images = next;
    source = input;
    frames.replaceChildren();
    for (const [index, image] of images.entries()) frames.add(new Option(image.name, index));
    clearImage();
    clearVideo();
    status.textContent = images.length
      ? "한 프레임을 골라 검출하거나 전체 프레임으로 결과 영상을 만드세요."
      : "먼저 FFmpeg로 프레임을 추출하세요.";
    updateControls();
  };
}
