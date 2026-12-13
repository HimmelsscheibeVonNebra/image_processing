export const MAX_VIDEO_BYTES = 64 * 1024 * 1024;
export const LOCAL_VIDEO_NAME = "local-video";
const LOCAL_SCALE = "scale=w='min(1280,iw)':h='min(1280,ih)':force_original_aspect_ratio=decrease";

export function localVideoError(file) {
  if (!file) return "";
  if (!file.size) return "비어 있는 파일입니다. 다른 동영상을 선택하세요.";
  if (file.size > MAX_VIDEO_BYTES) return "64 MiB 이하의 동영상을 선택하세요.";
  return "";
}

export function frameArguments({ filename, start, fps, limit, local }) {
  const filters = [`fps=${fps}`];
  if (local) filters.push(LOCAL_SCALE);
  return [
    ...(start ? ["-ss", String(start)] : []),
    "-i", filename, "-map", "0:v:0", "-vf", filters.join(","),
    "-frames:v", String(limit), "-threads", "1", "frame-%02d.png",
  ];
}
