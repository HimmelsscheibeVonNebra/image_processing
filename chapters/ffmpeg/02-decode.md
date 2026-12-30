# 패킷을 프레임으로 디코딩하기

![압축 AVPacket이 디코더 버퍼를 거쳐 AVFrame으로 나오는 과정](../../web/figures/02-decode.png)

## 핵심 이론

`avcodec_receive_frame`에 나타나는 `EAGAIN`은 입력을 더 공급해야 한다는 신호입니다. 입력이 끝나면 NULL 패킷으로 남은 출력을 비우고 EOF까지 읽습니다. 픽셀 행을 복사할 때는 너비 대신 `linesize`가 알려 주는 실제 행 간격을 확인합니다.

![av_read_frame, avcodec_send_packet, avcodec_receive_frame 호출이 EAGAIN과 EOF 반환값에 따라 이어지는 예제의 디코딩 루프](../../web/figures/02-decode-2.png)

`AVPacket`에는 압축된 데이터가, `AVFrame`에는 디코딩된 픽셀과 레이아웃 정보가 들어갑니다. 지연 디코딩이 있으면 패킷 한 개마다 프레임 한 개를 얻는다는 가정이 성립하지 않습니다. 예제는 패킷을 보낸 뒤 더 꺼낼 프레임이 없을 때까지 수신하고, 입력 EOF에서는 NULL 패킷으로 디코더를 비웁니다.

![프레임 두 장을 붙잡아 두는 디코더에 패킷 여섯 개를 보냈을 때 처음 두 번은 프레임이 없고 NULL 패킷 뒤에 남은 두 장이 나오는 예](../../web/figures/02-decode-3.png)

## 소스 읽기

`libavcodec/decode.c`에서 `avcodec_send_packet`과 `avcodec_receive_frame`을 찾고, `libavutil/frame.h`에서 `data[]`, `linesize[]`와 픽셀 포맷 필드를 읽습니다. 강의에서 읽는 소스는 설치된 `ffmpeg -version`과 맞는 릴리스 태그를 사용합니다.

## 예제 작성

C 컴파일러, `pkg-config`, libavformat·libavcodec·libavutil 개발 헤더가 필요합니다. Ubuntu 예시는 `libavformat-dev libavcodec-dev libavutil-dev` 패키지입니다.

```sh
sh examples/ffmpeg_lab.sh
cc -std=c11 -Wall -Wextra -Werror examples/decode_frames.c \
  $(pkg-config --cflags --libs libavformat libavcodec libavutil) \
  -o out/decode_frames
./out/decode_frames out/ffmpeg/input.mkv
```

기본 입력은 2초, 10fps의 영상이므로 20프레임입니다. 학생은 C 코드에 `best_effort_timestamp`의 초 단위 출력과 프레임 번호 선택을 추가합니다. 이후 B 프레임을 사용하는 영상에서 EOF 처리 전후의 프레임 수를 비교합니다.

[FFmpeg 디먹싱·디코딩 공식 예제](https://ffmpeg.org/doxygen/trunk/demux_decode_8c-example.html)

[C 예제 소스](../../examples/decode_frames.c)
