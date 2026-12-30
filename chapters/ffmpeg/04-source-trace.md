# FFmpeg 소스 추적 · 바이트에서 픽셀까지

![컨테이너 I/O, 디먹서, 디코더, 픽셀 프레임의 관계](../../web/figures/04-source-trace.png)

## 1. 어디서 바이트를 읽는가

이 장의 소스 읽기 기준은 FFmpeg `n6.1.1`입니다. `avformat_open_input` 호출부터 시작해 `libavformat/demux.c`에서 컨텍스트, 입력 형식 결정, 헤더 읽기를 구분합니다. `AVIOContext`는 파일이나 프로토콜에서 바이트를 읽는 계층입니다. 그 위의 디먹서는 컨테이너 헤더와 스트림 구조를 해석합니다. MP4/MOV라면 `libavformat/mov.c`의 `mov_read_header`, `mov_read_packet`을 따라갑니다.

![AVIOContext, AVFormatContext와 AVStream, AVPacket, AVCodecContext가 각각 맡는 상태와 그 사이를 잇는 함수](../../web/figures/04-source-trace-3.png)

| 읽을 지점 | 관찰할 상태 |
|---|---|
| `avformat_open_input` 전후 | 어떤 입력 형식이 선택됐는지, 스트림이 몇 개 발견됐는지 |
| `avformat_find_stream_info` 전후 | 헤더 외에 패킷을 분석해 어떤 스트림 정보를 채웠는지 |
| `av_read_frame` 반환 | `stream_index`, `size`, `pts`, `dts` |
| `avcodec_parameters_to_context` | 스트림의 `codecpar`가 선택한 디코더의 설정으로 복사되는 지점 |

[디먹싱 소스](https://github.com/FFmpeg/FFmpeg/blob/n6.1.1/libavformat/demux.c) · [MP4/MOV 디먹서](https://github.com/FFmpeg/FFmpeg/blob/n6.1.1/libavformat/mov.c) · [AVIO 인터페이스](https://github.com/FFmpeg/FFmpeg/blob/n6.1.1/libavformat/avio.h)

## 2. 패킷 한 개와 프레임 한 개의 차이

`libavcodec/decode.c`에서 `avcodec_send_packet`이 내부 패킷에 참조를 붙이는 부분과 `ff_decode_receive_frame`이 이미 준비된 프레임 또는 디코더에서 새로 받은 프레임을 반환하는 부분을 찾습니다. 첫 호출에서 프레임이 나오지 않아도 입력이 더 있으면 계속 보냅니다. 디먹서가 EOF를 반환한 뒤에는 NULL 패킷을 보내 지연된 출력을 비웁니다.

| 반환값 | 다음 동작 |
|---|---|
| 수신 성공 | 프레임 소비 후 `av_frame_unref`, 수신을 다시 시도 |
| 수신 `EAGAIN` | 다음 압축 패킷 공급 |
| 전송 `EAGAIN` | 출력을 먼저 읽은 후 같은 입력 패킷 재시도 |
| 수신 `AVERROR_EOF` | 드레인 완료 |
| 그 밖의 음수 | 오류를 기록하고 참조 해제 |

[디코딩 소스](https://github.com/FFmpeg/FFmpeg/blob/n6.1.1/libavcodec/decode.c)

## 3. 프레임 메모리 읽기

`AVFrame.data[]`는 플레인별 시작 주소이고 `linesize[]`는 다음 행으로 이동하는 바이트 간격입니다. 정렬 때문에 픽셀 너비보다 길 수 있고, 뒤집힌 레이아웃에서는 음수일 수 있습니다. 예를 들어 8비트 `yuv420p`의 Y 플레인은 각 픽셀의 밝기 성분을 갖지만, U·V 플레인은 가로·세로 해상도가 더 낮습니다. RGB 그림을 출력하려면 색 변환도 필요합니다.

![160×120 yuv420p 프레임의 Y 플레인과 가로·세로가 절반인 U·V 플레인, 그리고 너비와 linesize의 차이인 정렬 여백](../../web/figures/04-source-trace-2.png)

[프레임 API](https://github.com/FFmpeg/FFmpeg/blob/n6.1.1/libavutil/frame.h) · [픽셀 변환 라이브러리](https://github.com/FFmpeg/FFmpeg/tree/n6.1.1/libswscale)

## 코드 작성 과제

[프레임 디코더 예제](../../examples/decode_frames.c)에 패킷을 읽은 횟수, 수신한 프레임 수, EOF 이후 받은 프레임 수를 각각 출력하도록 추가합니다. [타임스탬프 실습](05-timestamps.md)의 B 프레임 영상과 기존 FFV1 영상을 비교해 어느 입력에서 드레인이 필요한지 설명합니다. 첫 영상 프레임의 `format`, `linesize[0]`, `width`도 출력해 서로 다른 값이 나오는 이유를 적습니다.
