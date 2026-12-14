# 이미지 처리 기초

[처음 배우는 이미지 처리](00-start.md)에서 픽셀과 RGB, 밝기부터 살펴봅니다. 입문 섹션은 프로그래밍 없이 브라우저에서 실습할 수 있습니다.

Python 실습의 **선수 지식**은 Python의 변수·함수·반복문, 리스트 인덱싱, 터미널에서 스크립트를 실행하는 방법입니다. NumPy 배열과 이미지 좌표는 첫 챕터에서 다룹니다. 신경망을 학습해 본 경험은 YOLO 논문을 깊이 읽을 때 도움이 됩니다.

입문을 마치면 [픽셀과 색](01-pixels.md)에서 Python으로 이어서 실습하고 [필터와 에지](02-filtering.md), [기하 변환과 분할](03-geometry.md), [주파수 영역과 압축](05-frequency.md)을 학습합니다. [밝기 분포와 명암](06-tone.md), [크기 조절과 보간](07-resampling.md), [이진 마스크와 형태학](08-masks.md)에서 각각 작은 Python 예제로 결과를 확인합니다. 이어 [객체 검출과 평가](04-detection.md)에서 IoU와 NMS를 실습한 뒤 [YOLO 버전별 챕터](../yolo/README.md)로 넘어갑니다.

첫 실습은 저장소 루트에서 `python examples/image_lab.py`를 실행합니다. 검출 평가에서는 `python examples/detection_lab.py`를 사용합니다. 기본 실습은 CPU와 합성 입력으로 진행합니다.

[영상처리 예제](../../examples/image_lab.py)

[IoU·NMS 예제](../../examples/detection_lab.py)
