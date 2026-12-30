# 컨테이너, 코덱과 시간

![컨테이너에서 스트림별 압축 패킷을 꺼내는 디먹싱 과정](../../web/figures/01-container.png)

## 핵심 이론

`time_base = 1/1000`인 스트림에서 `PTS = 750`은 0.75초입니다. 같은 컨테이너 안에서도 오디오와 영상 스트림의 time base는 다를 수 있으므로 서로 다른 스트림의 정수 PTS를 그대로 비교하면 안 됩니다.

![time base가 1/1000인 영상 스트림의 PTS 750과 1/48000인 오디오 스트림의 PTS 36000이 같은 0.75초를 가리키는 시간축](../../web/figures/01-container-2.png)

컨테이너는 서로 다른 스트림과 메타데이터를 담습니다. 디먹서는 스트림별 압축 패킷을 꺼내고, 디코더는 패킷으로 영상 프레임을 복원합니다. PTS는 표시 시각을, DTS는 디코딩 시각을 나타냅니다. 각각의 정수 값에 스트림의 time base를 곱하면 초 단위 시각을 구할 수 있습니다. PTS와 DTS는 프레임 순서 재배열이 있을 때 달라질 수 있습니다.

## 소스 읽기

FFmpeg 소스에서 `libavformat/demux.c`의 `avformat_open_input`, `avformat_find_stream_info`, `av_read_frame` 선언과 정의를 찾습니다. Matroska 입력은 `libavformat/matroskadec.c`에서 읽는 경로를 따라갑니다. `libavformat/avformat.h`의 `AVStream`에서 `time_base`와 `codecpar`를 확인합니다.

## 실습

```sh
sh examples/ffmpeg_lab.sh
ffprobe -v error -select_streams v:0 -show_packets \
  -show_entries packet=pts,dts,pts_time,dts_time,size out/ffmpeg/input.mkv
```

출력에서 패킷 세 개를 골라 시각을 직접 환산합니다. 이어서 `ffmpeg -i out/ffmpeg/input.mkv -c copy out/ffmpeg/copy.mkv`를 실행하고 재인코딩 없이 패킷을 새 파일에 쓰는 경로를 그립니다.

![input.mkv의 패킷 20개 가운데 PTS 300, 700, 1900에 time base 1/1000을 곱해 0.3초, 0.7초, 1.9초를 구하는 예](../../web/figures/01-container-3.png)

[FFmpeg 소스](https://github.com/FFmpeg/FFmpeg) · [ffprobe 문서](https://ffmpeg.org/ffprobe.html)

## FFmpeg에서 YOLO로 연결하기

아래 실습에서 **내 동영상 파일**을 선택하거나 **NASA 우주비행사** 예제를 고른 다음 프레임을 추출합니다. 원하는 구간은 시작 시간(초)으로 지정합니다. PNG 하나를 선택해 YOLOv8n으로 검출하거나 **전체 프레임 검출 · 영상 만들기**를 눌러 결과를 재생하고 내려받을 수 있습니다. 결과 MP4는 추출 순서와 FPS를 유지합니다. 원본의 첫 번째 오디오 트랙을 같은 시작점부터 `프레임 수 ÷ FPS`초만큼 넣습니다. 원본에 오디오가 없으면 영상만 저장됩니다. 예제 영상은 NASA의 Eileen Collins 공개 사진을 2초 동영상으로 만든 것입니다. [사진 출처와 공개 이용 정보](https://scikit-image.org/docs/stable/api/skimage.data.html#skimage.data.astronaut)

모델은 [YOLOv8n ONNX](https://huggingface.co/webml/yolov8n)에서 불러오며, 영상과 모델의 계산은 브라우저에서 수행됩니다. [ONNX Runtime Web](https://onnxruntime.ai/docs/get-started/with-javascript/web.html)
