const LABELS = ("person,bicycle,car,motorcycle,airplane,bus,train,truck,boat,traffic light,fire hydrant,stop sign,parking meter,bench,bird,cat,dog,horse,sheep,cow,elephant,bear,zebra,giraffe,backpack,umbrella,handbag,tie,suitcase,frisbee,skis,snowboard,sports ball,kite,baseball bat,baseball glove,skateboard,surfboard,tennis racket,bottle,wine glass,cup,fork,knife,spoon,bowl,banana,apple,sandwich,orange,broccoli,carrot,hot dog,pizza,donut,cake,chair,couch,potted plant,bed,dining table,toilet,tv,laptop,mouse,remote,keyboard,cell phone,microwave,oven,toaster,sink,refrigerator,book,clock,vase,scissors,teddy bear,hair drier,toothbrush").split(",");

export function setupDetector(panel) {
  const frames = panel.querySelector("#detect-frame");
  const confidence = panel.querySelector("#detect-confidence");
  const submit = panel.querySelector("#detect-run");
  const status = panel.querySelector("#detect-status");
  const canvas = panel.querySelector("#detect-canvas");
  const results = panel.querySelector("#detect-results");
  let worker;
  let timer;
  let images = [];

  function clearOutput() {
    canvas.hidden = true;
    results.replaceChildren();
  }

  function finish() {
    clearTimeout(timer);
    submit.disabled = images.length === 0;
    frames.disabled = images.length === 0;
    confidence.disabled = false;
  }

  function fail(message) {
    worker?.terminate();
    worker = undefined;
    status.textContent = message;
    finish();
  }

  async function show(png, boxes, engine) {
    const image = await createImageBitmap(new Blob([png], { type: "image/png" }));
    try {
      if (engine !== worker) return;
      canvas.width = image.width;
      canvas.height = image.height;
      const ctx = canvas.getContext("2d");
      ctx.drawImage(image, 0, 0);
      ctx.lineWidth = Math.max(2, image.width / 240);
      ctx.font = `bold ${Math.max(14, Math.round(image.width / 29))}px system-ui`;
      ctx.textBaseline = "top";
      for (const box of boxes) {
        const label = `${LABELS[box.classId]} · ${(box.score * 100).toFixed(1)}%`;
        ctx.strokeStyle = "#54f5b9";
        ctx.strokeRect(box.x1, box.y1, box.x2 - box.x1, box.y2 - box.y1);
        const y = Math.max(0, box.y1 - 24);
        const x = Math.min(box.x1, Math.max(0, canvas.width - ctx.measureText(label).width - 8));
        ctx.fillStyle = "#103c30";
        ctx.fillRect(x, y, ctx.measureText(label).width + 8, 24);
        ctx.fillStyle = "#ffffff";
        ctx.fillText(label, x + 4, y + 3);
        const li = document.createElement("li");
        li.textContent = `${label} · 박스 (${[box.x1, box.y1, box.x2, box.y2].map(Math.round).join(", ")})`;
        results.append(li);
      }
      canvas.hidden = false;
      status.textContent = boxes.length
        ? `검출 완료 · 객체 ${boxes.length}개`
        : "설정한 신뢰도 기준을 넘은 객체가 없습니다.";
    } finally {
      image.close();
    }
  }

  submit.addEventListener("click", () => {
    const selected = images[Number(frames.value)];
    if (!selected) return;
    submit.disabled = frames.disabled = confidence.disabled = true;
    clearOutput();
    status.textContent = "검출 실행 준비 중…";
    try {
      worker ??= new Worker(new URL("yolo-worker.js", import.meta.url), { type: "module" });
      const engine = worker;
      engine.onerror = () => fail("YOLO 실행 환경을 열지 못했습니다. 다시 시도하세요.");
      engine.onmessage = async ({ data }) => {
        if (engine !== worker) return;
        if (data.status) status.textContent = data.status;
        if (data.error) fail(`검출 실패: ${data.error}`);
        if (data.detections) {
          try {
            await show(selected.bytes, data.detections, engine);
            if (engine === worker) finish();
          } catch (error) {
            fail(`프레임 표시 실패: ${error.message}`);
          }
        }
      };
      worker.postMessage({ png: selected.bytes, confidence: Number(confidence.value) });
      timer = setTimeout(() => fail("검출 시간이 초과됐습니다. 다시 시도하세요."), 120000);
    } catch (error) {
      fail(error.message);
    }
  });

  return function setFrames(next) {
    if (confidence.disabled) {
      worker?.terminate();
      worker = undefined;
    }
    images = next;
    frames.replaceChildren();
    for (const [index, image] of images.entries()) frames.add(new Option(image.name, index));
    clearOutput();
    status.textContent = images.length ? "검출할 프레임을 선택하세요." : "먼저 FFmpeg로 프레임을 추출하세요.";
    finish();
  };
}
