# 영상처리와 FFmpeg 실습

두 트랙을 한 저장소에서 운영합니다. 정지 영상과 객체 검출부터 배우거나, FFmpeg에서 동영상이 처리되는 경로부터 읽어도 됩니다.

[웹 목차 열기](index.html) · [종합 과제](project.md)

| 트랙 | 시작점 | 선수 지식 |
|---|---|---|
| [영상처리·YOLO](chapters/foundations/README.md) | [픽셀, 색 공간과 표본화](chapters/foundations/01-pixels.md)에서 합성 영상을 읽습니다. 필터, 기하 변환, 주파수 영역, IoU·NMS를 익힌 뒤 [YOLO 버전별 분석](chapters/yolo/README.md)으로 넘어갑니다. | Python 변수·함수·반복문, 리스트 인덱싱, 터미널에서 스크립트 실행 |
| [FFmpeg 소스 분석](chapters/ffmpeg/README.md) | [컨테이너, 코덱과 시간](chapters/ffmpeg/01-container.md)에서 `ffprobe`로 패킷을 확인한 뒤 디코딩 C 예제와 필터·출력 경로를 따라갑니다. | 셸 명령과 파일 경로. 소스 분석과 C 예제에는 포인터·구조체, 컴파일·링크 기초 |

## 영상처리·YOLO 첫 실습

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python examples/image_lab.py
python examples/detection_lab.py
```

기본 실습은 CPU에서 합성 입력을 사용합니다. 실제 YOLO 추론에는 선택한 공식 구현과 가중치가 필요합니다.

## FFmpeg 첫 실습

```sh
ffmpeg -version
ffprobe -version
sh examples/ffmpeg_lab.sh
```

C 실습의 개발 헤더와 빌드 명령은 [디코딩 챕터](chapters/ffmpeg/02-decode.md)에 있습니다. 두 트랙의 실습 결과는 `out/`에 저장됩니다.

## 웹 목차 미리보기

```sh
python -m http.server 8000
```

브라우저에서 [로컬 목차](http://localhost:8000/)를 엽니다. 챕터 Markdown을 수정한 뒤에는 `python -m pip install -r requirements-web.txt`와 `python scripts/build_site.py`로 웹페이지를 다시 생성합니다.
