const CDN = "https://cdn.jsdelivr.net/npm/onnxruntime-web@1.22.0/dist/";
const MODEL = "https://huggingface.co/webml/yolov8n/resolve/85bc8d7ab30d4065a41909d756c42819b67b4388/onnx/yolov8n.onnx";
const SIZE = 640;
const NMS_IOU = 0.45;
let runtime;
let session;

async function ready() {
  if (session) return;
  self.postMessage({ status: "YOLOv8n 모델을 불러오는 중…" });
  runtime = await import(CDN + "ort.wasm.min.mjs");
  runtime.env.wasm.wasmPaths = CDN;
  runtime.env.wasm.numThreads = 1;
  session = await runtime.InferenceSession.create(MODEL, { executionProviders: ["wasm"] });
}

function preprocess(image) {
  const scale = Math.min(SIZE / image.width, SIZE / image.height);
  const width = Math.round(image.width * scale);
  const height = Math.round(image.height * scale);
  const left = Math.floor((SIZE - width) / 2);
  const top = Math.floor((SIZE - height) / 2);
  const canvas = new OffscreenCanvas(SIZE, SIZE);
  const context = canvas.getContext("2d", { willReadFrequently: true });
  context.fillStyle = "#727272";
  context.fillRect(0, 0, SIZE, SIZE);
  context.drawImage(image, left, top, width, height);
  const rgba = context.getImageData(0, 0, SIZE, SIZE).data;
  const stride = SIZE * SIZE;
  const chw = new Float32Array(stride * 3);
  for (let i = 0; i < stride; i++) {
    chw[i] = rgba[4 * i] / 255;
    chw[stride + i] = rgba[4 * i + 1] / 255;
    chw[2 * stride + i] = rgba[4 * i + 2] / 255;
  }
  return { chw, left, top, scaleX: width / image.width, scaleY: height / image.height };
}

function iou(a, b) {
  const overlap = Math.max(0, Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1))
    * Math.max(0, Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1));
  const area = box => (box.x2 - box.x1) * (box.y2 - box.y1);
  return overlap / (area(a) + area(b) - overlap);
}

function decode(output, geometry, image, confidence) {
  const [batch, channels, count] = output.dims;
  if (batch !== 1 || channels !== 84 || !count) {
    throw new Error(`예상한 YOLOv8 검출 출력이 아닙니다: ${output.dims.join("×")}`);
  }
  const data = output.data;
  const originalX = x => Math.min(image.width, Math.max(0, (x - geometry.left) / geometry.scaleX));
  const originalY = y => Math.min(image.height, Math.max(0, (y - geometry.top) / geometry.scaleY));
  const candidates = [];
  for (let i = 0; i < count; i++) {
    let score = confidence;
    let classId = -1;
    for (let c = 0; c < 80; c++) {
      const candidate = data[(c + 4) * count + i];
      if (candidate >= score) {
        score = candidate;
        classId = c;
      }
    }
    if (classId < 0) continue;
    const x = data[i], y = data[count + i];
    const halfW = data[2 * count + i] / 2, halfH = data[3 * count + i] / 2;
    const box = { classId, score, x1: originalX(x - halfW), y1: originalY(y - halfH),
      x2: originalX(x + halfW), y2: originalY(y + halfH) };
    if (box.x2 > box.x1 && box.y2 > box.y1) candidates.push(box);
  }
  candidates.sort((a, b) => b.score - a.score);
  const kept = [];
  for (const candidate of candidates) {
    if (kept.some(box => box.classId === candidate.classId && iou(box, candidate) > NMS_IOU)) continue;
    kept.push(candidate);
    if (kept.length === 50) break;
  }
  return kept;
}

async function detect(image, confidence) {
  const geometry = preprocess(image);
  const tensor = new runtime.Tensor("float32", geometry.chw, [1, 3, SIZE, SIZE]);
  let outputs;
  try {
    outputs = await session.run({ [session.inputNames[0]]: tensor });
    return decode(outputs[session.outputNames[0]], geometry, image, confidence);
  } finally {
    if (outputs) for (const output of Object.values(outputs)) output.dispose();
    tensor.dispose();
  }
}

function imageFrom(png) {
  return createImageBitmap(new Blob([png], { type: "image/png" }));
}

async function renderBatch(frames, confidence) {
  const detections = [];
  let framesWithDetections = 0;
  for (const [index, png] of frames.entries()) {
    self.postMessage({ status: `전체 프레임 검출 중 · ${index + 1}/${frames.length}` });
    const image = await imageFrom(png);
    try {
      const boxes = await detect(image, confidence);
      if (boxes.length) framesWithDetections++;
      detections.push(boxes);
    } finally {
      image.close();
    }
  }
  self.postMessage({ batch: detections, framesWithDetections });
}

self.onmessage = async ({ data: { png, frames, confidence } }) => {
  try {
    await ready();
    if (frames) {
      await renderBatch(frames, confidence);
      return;
    }
    self.postMessage({ status: "선택한 프레임에서 객체를 검출하는 중…" });
    const image = await imageFrom(png);
    try {
      self.postMessage({ detections: await detect(image, confidence) });
    } finally {
      image.close();
    }
  } catch (error) {
    self.postMessage({ error: String(error) });
  }
};
