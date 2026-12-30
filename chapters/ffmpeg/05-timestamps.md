# FFmpeg 시간축 분석 · PTS, DTS와 오디오 싱크

![원본 시간 구간을 결과 영상 0초부터 재배치하는 흐름](../../web/figures/05-timestamps.png)

## 표시 시각과 디코딩 시각

B 프레임은 표시 순서에서 뒤에 있는 프레임을 참조할 수 있습니다. 그래서 압축 패킷을 읽는 순서에서 PTS가 앞뒤로 움직여도 DTS 순서는 유지될 수 있습니다. 디코딩된 프레임의 표시 순서는 패킷을 읽은 순서와 다를 수 있습니다.

![예제 영상의 패킷 순서 I P B B P B B와 표시 순서 I B B P B B P를 PTS·DTS 값과 함께 이은 그림](../../web/figures/05-timestamps-2.png)

타임스탬프는 단위와 함께 읽습니다. PTS가 9000이고 time base가 `1/90000`이면 0.1초입니다. 같은 시각을 `1/1000` 단위로 표현하면 100입니다. 실제 소스에서는 `av_rescale_q`로 정수 타임스탬프를 두 유리수 단위 사이에서 바꿉니다. 누락된 값인 `AV_NOPTS_VALUE`는 0초로 처리하지 않습니다.

![0.1초가 time base 1/90000에서는 9000, 1/1000에서는 100으로 표현되는 두 눈금자](../../web/figures/05-timestamps-3.png)

[타임스탬프 수학 함수](https://github.com/FFmpeg/FFmpeg/blob/n6.1.1/libavutil/mathematics.h)

## 프레임률 필터의 결정 지점

`libavfilter/vf_fps.c`의 `read_frame`에서 입력 PTS가 출력 time base로 변환되는 지점을 찾습니다. `write_frame`은 버퍼에 든 두 번째 프레임의 PTS가 다음 출력 위치에 도달했는지 확인합니다. 도달했다면 오래된 프레임을 버릴 수 있고, 도달하지 않았다면 첫 프레임의 복제본을 다음 출력 시각에 보냅니다. `next_pts`, 버퍼 점유, EOF 시각을 기록하면 어느 프레임이 생략되거나 반복되는지 설명할 수 있습니다.

[FPS 필터 소스](https://github.com/FFmpeg/FFmpeg/blob/n6.1.1/libavfilter/vf_fps.c) · [FFmpeg 필터 문서](https://ffmpeg.org/ffmpeg-filters.html#fps)

## YOLO 결과 영상의 오디오 기준

원본에서 시작 시간 `S`부터 초당 `F`프레임을 추출해 실제 `N`장을 얻었다면, 결과 클립은 0초부터 `N/F`초까지 재생됩니다. 예를 들어 0.5초에서 2fps로 추출한 3프레임이면, 원본 오디오의 0.5초부터 2.0초까지를 결과 영상의 0초부터 1.5초까지에 놓습니다. 원본의 첫 번째 오디오 트랙을 AAC로 저장하며, 원본에 오디오가 없으면 비디오만 들어갑니다.

[브라우저 실습 구현](../../web/labs/worker.js)에서 다음 세 지점을 읽습니다.

1. `-ss S -i 원본`은 원본의 오디오를 읽는 입력에 시작 시간을 적용합니다.
2. `-map 0:v:0 -map 1:a:0?`는 주석이 그려진 첫 입력의 영상과 두 번째 입력의 첫 오디오를 고릅니다. `?`는 오디오가 없는 경우도 허용합니다.
3. `-t N/F`는 결과의 구간 길이를 제한합니다. 입력 길이보다 짧은 오디오 트랙은 먼저 끝날 수 있습니다.

[FFmpeg 옵션과 스트림 선택 문서](https://ffmpeg.org/ffmpeg.html)

## 실행 실습

저장소 루트에서 [타임스탬프 예제](../../examples/ffmpeg_timing_lab.sh)를 실행합니다. H.264 인코더 `libx264`가 들어 있는 FFmpeg가 필요합니다.

```sh
sh examples/ffmpeg_timing_lab.sh
```

- `out/ffmpeg-timing/packets.csv`의 PTS·DTS를 비교하고 순서가 갈리는 줄을 표시합니다.
- `frames.csv`에서 표시 시각이 증가하는 순서와 B 프레임을 찾습니다.
- `clip.mp4`의 영상·오디오 길이를 `streams.json`에서 확인합니다. 스크립트의 시작점을 바꾸고 원본의 다른 구간이 들어가는지 비교합니다.
