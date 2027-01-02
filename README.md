# Image Processing — 영상처리와 FFmpeg 실습

이미지 처리 기초와 동영상 처리 기초는 각각 독립적으로 시작할 수 있습니다. 연습을 마친 뒤 YOLO 객체 검출이나 FFmpeg 소스 분석으로 넘어갑니다.

[웹 목차 열기](index.html) · [이미지 처리 입문](chapters/foundations/00-start.md) · [동영상 처리 기초](chapters/video/README.md) · [종합 과제](project.md)

웹에서 [픽셀과 색](https://himmelsscheibevonnebra.github.io/image-processing/chapters/foundations/01-pixels.html#browser-lab), [필터](https://himmelsscheibevonnebra.github.io/image-processing/chapters/foundations/02-filtering.html#browser-lab), [주파수](https://himmelsscheibevonnebra.github.io/image-processing/chapters/foundations/05-frequency.html#browser-lab), [FFmpeg 프레임 추출](https://himmelsscheibevonnebra.github.io/image-processing/chapters/ffmpeg/01-container.html#browser-lab)을 실행할 수 있습니다. 첫 실행에는 Pyodide 또는 FFmpeg WebAssembly를 CDN에서 내려받으며, 입력과 계산은 브라우저 안에서 처리됩니다.

| 섹션 | 시작점 | 선수 지식 |
|---|---|---|
| [이미지 처리 기초](chapters/foundations/README.md) | [픽셀과 밝기](chapters/foundations/00-start.md)에서 모눈을 조작한 뒤 색 공간, 필터, 기하 변환, 주파수를 실습합니다. | 입문은 선수 지식 없음. 이후 실습은 Python 기초 |
| [동영상 처리 기초](chapters/video/README.md) | 프레임을 한 장씩 넘기고 FPS, 해상도, 구간 추출, 오디오의 관계를 확인합니다. | 선수 지식 없음 |
| [YOLO 객체 검출](chapters/yolo/README.md) | [객체 검출 평가](chapters/foundations/04-detection.md)와 버전별 분석을 읽고 검출을 실행합니다. | 이미지 좌표와 배열 기초 |
| [FFmpeg 소스 분석](chapters/ffmpeg/README.md) | [컨테이너, 코덱과 시간](chapters/ffmpeg/01-container.md)을 읽고 디코딩과 타임스탬프를 추적합니다. | 셸과 파일 경로. C 예제에는 포인터, 구조체, 컴파일·링크 기초 |

브라우저에서 [FFmpeg 프레임 → YOLO 객체 검출](https://himmelsscheibevonnebra.github.io/image-processing/chapters/ffmpeg/01-container.html?sample=objects#browser-lab)도 실습할 수 있습니다. 예제나 내 동영상(최대 64 MiB)을 선택하고 시작 시간을 지정합니다. 추출 프레임을 고른 뒤 신뢰도 기준에 따라 달라지는 박스와 클래스 점수를 비교합니다. **전체 프레임 검출 · 영상 만들기**를 누르면 박스와 신뢰도를 합성하고 같은 구간의 원본 소리를 담은 MP4를 재생하거나 내려받을 수 있습니다.

## 이미지 처리 첫 Python 실습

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

챕터의 개념 그림은 `python scripts/build_figures.py`로 다시 생성합니다. 그림 생성에는 NumPy, Pillow와 DejaVu Sans 글꼴이 필요합니다.
