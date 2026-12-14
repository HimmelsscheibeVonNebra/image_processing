# FFmpeg 소스 분석 트랙

동영상이 처음이라면 [처음 배우는 동영상 처리](00-video-basics.md)에서 프레임, FPS, 해상도부터 실습합니다. 입문은 설치나 코딩 없이 진행할 수 있습니다.

소스 분석의 **선수 지식**은 셸 명령과 파일 경로, C의 포인터·구조체, 컴파일과 링크의 기초입니다. 첫 CLI 실습은 C 개발 환경 없이 시작할 수 있습니다. C 예제를 빌드할 때는 컴파일러, `pkg-config`, libavformat·libavcodec·libavutil 개발 헤더가 필요합니다.

1. [컨테이너, 코덱과 시간](01-container.md)에서 `ffprobe`로 스트림과 패킷을 확인합니다.
2. [패킷을 프레임으로 디코딩하기](02-decode.md)에서 `AVPacket`과 `AVFrame`을 읽고 C 예제를 빌드합니다.
3. [필터 그래프와 다시 쓰기](03-filters.md)에서 프레임이 필터, 인코더, 먹서를 통과하는 경로를 추적합니다.
4. [FFmpeg 소스 추적](04-source-trace.md)에서 MP4/MOV 디먹서와 디코더의 호출 경로, 버퍼 소유권, 픽셀 플레인을 살펴봅니다.
5. [시간축과 오디오 싱크](05-timestamps.md)에서 B 프레임, FPS 필터와 영상·오디오의 구간을 검증합니다.

첫 실습은 저장소 루트에서 `sh examples/ffmpeg_lab.sh`를 실행합니다. 필터에 입력되는 픽셀과 박스 좌표가 궁금하면 [영상처리 기초](../foundations/README.md)를 함께 참고합니다.

[FFmpeg CLI 예제](../../examples/ffmpeg_lab.sh)
