const PYODIDE = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/";
const FFMPEG = "https://cdn.jsdelivr.net/npm/@ffmpeg/core@0.12.10/dist/umd/";
const output = "/lesson-output";
let python;
let ffmpeg;
let videoSettings;
const loadedVideos = new Set();

const message = (type, value) => self.postMessage({ type, value });

async function runPython(code) {
  if (!python) {
    message("status", "Python과 영상처리 패키지를 불러오는 중…");
    importScripts(PYODIDE + "pyodide.js");
    const runtime = await loadPyodide({ indexURL: PYODIDE });
    await runtime.loadPackage(["numpy", "pillow"]);
    runtime.FS.mkdir(output);
    python = runtime;
  }
  python.setStdout({ batched: line => message("log", line) });
  python.setStderr({ batched: line => message("log", line) });
  for (const name of python.FS.readdir(output)) {
    if (/\.png$/i.test(name)) python.FS.unlink(output + "/" + name);
  }
  message("status", "Python 실행 중…");
  const globals = python.toPy({});
  try {
    python.runPython(code, { globals, filename: "exercise.py" });
    return python.FS.readdir(output).filter(name => /\.png$/i.test(name)).sort()
      .map(name => ({ name, bytes: python.FS.readFile(output + "/" + name) }));
  } finally {
    globals.destroy();
  }
}

async function loadFFmpeg() {
  if (ffmpeg) return;
  message("status", "FFmpeg 엔진을 불러오는 중…");
  const script = FFMPEG + "ffmpeg-core.js";
  importScripts(script);
  const runtime = await createFFmpegCore({
    mainScriptUrlOrBlob: script + "#" + btoa(JSON.stringify({ wasmURL: FFMPEG + "ffmpeg-core.wasm" })),
  });
  runtime.setLogger(({ message: line }) => message("log", line));
  ffmpeg = runtime;
}

async function openSource({ file, sample }) {
  videoSettings ??= await import("./video-input.js");
  const { localVideoError, LOCAL_VIDEO_NAME } = videoSettings;
  const fileError = localVideoError(file);
  if (fileError) throw new Error(fileError);
  await loadFFmpeg();

  const filename = file ? LOCAL_VIDEO_NAME : sample === "objects.webm" ? "objects.webm" : "sample.webm";
  if (file) {
    ffmpeg.FS.writeFile(filename, new Uint8Array(await file.arrayBuffer()));
  } else if (!loadedVideos.has(filename)) {
    const response = await fetch(filename);
    if (!response.ok) throw new Error("예제 영상을 불러오지 못했습니다.");
    ffmpeg.FS.writeFile(filename, new Uint8Array(await response.arrayBuffer()));
    loadedVideos.add(filename);
  }
  return filename;
}

async function extractFrames(source) {
  const { fps, limit, file, start } = source;
  if (!Number.isFinite(start) || start < 0 || ![1, 2, 5, 10].includes(fps) || ![1, 4, 8, 12].includes(limit)) {
    throw new Error("추출 설정이 올바르지 않습니다.");
  }
  const filename = await openSource(source);
  const { frameArguments } = videoSettings;
  message("status", "프레임 추출 중…");
  try {
    ffmpeg.exec("-hide_banner", ...frameArguments({ filename, start, fps, limit, local: Boolean(file) }));
    if (ffmpeg.ret !== 0) throw new Error(`FFmpeg 종료 코드: ${ffmpeg.ret}`);
    return ffmpeg.FS.readdir("/").filter(name => /^frame-\d+\.png$/.test(name)).sort()
      .map(name => ({ name, bytes: ffmpeg.FS.readFile("/" + name) }));
  } finally {
    ffmpeg.reset();
    if (file) ffmpeg.FS.unlink(filename);
    for (const name of ffmpeg.FS.readdir("/")) {
      if (/^frame-\d+\.png$/.test(name)) ffmpeg.FS.unlink("/" + name);
    }
  }
}

async function encodeVideo({ frames, source, width, height }) {
  const { fps, start, file } = source;
  if (!frames.length || frames.length > 12 || ![1, 2, 5, 10].includes(fps)
      || !Number.isFinite(start) || start < 0
      || !Number.isInteger(width) || width < 2 || width > 1280 || width % 2
      || !Number.isInteger(height) || height < 2 || height > 1280 || height % 2) {
    throw new Error("결과 영상의 프레임 설정이 올바르지 않습니다.");
  }
  const sourceName = await openSource(source);
  const filename = "yolo-result.mp4";
  const input = "annotated.rgba";
  const frameSize = width * height * 4;
  let stream;
  try {
    stream = ffmpeg.FS.open(input, "w+");
    for (const [index, frame] of frames.entries()) {
      const bytes = new Uint8Array(frame);
      if (bytes.length !== frameSize) throw new Error("결과 프레임 크기가 서로 다릅니다.");
      ffmpeg.FS.write(stream, bytes, 0, bytes.length, index * frameSize);
    }
    ffmpeg.exec("-hide_banner", "-f", "rawvideo", "-pixel_format", "rgba",
      "-video_size", `${width}x${height}`, "-framerate", String(fps),
      "-i", input, "-ss", String(start), "-i", sourceName, "-map", "0:v:0", "-map", "1:a:0?",
      "-t", String(frames.length / fps), "-pix_fmt", "yuv420p", "-c:a", "aac",
      "-c:v", "libx264", "-preset", "ultrafast", "-movflags", "+faststart", "-threads", "1", filename);
    if (ffmpeg.ret !== 0) throw new Error(`결과 영상 인코딩 실패 (종료 코드: ${ffmpeg.ret})`);
    const bytes = ffmpeg.FS.readFile(filename);
    self.postMessage({ type: "video", value: bytes }, [bytes.buffer]);
  } finally {
    ffmpeg.reset();
    if (stream) {
      ffmpeg.FS.close(stream);
      ffmpeg.FS.unlink(input);
    }
    if (file) ffmpeg.FS.unlink(sourceName);
    if (ffmpeg.FS.analyzePath(filename).exists) ffmpeg.FS.unlink(filename);
  }
}

self.onmessage = async ({ data }) => {
  try {
    if (data.kind === "encode") {
      await encodeVideo(data);
      return;
    }
    const images = data.kind === "python" ? await runPython(data.code) : await extractFrames(data);
    self.postMessage({ type: "done", value: images }, images.map(({ bytes }) => bytes.buffer));
  } catch (error) {
    message("error", String(error));
  }
};
