# 객체 검출과 평가

검출 결과에는 클래스, 위치, 점수가 있습니다. 이 실습에서 `xyxy`는 오른쪽·아래 경계를 포함하지 않는 좌표를 뜻합니다. IoU는 교집합 면적을 합집합 면적으로 나눕니다. NMS는 점수가 높은 후보를 유지한 뒤 많이 겹치는 같은 클래스 후보를 억제합니다. 모델의 confidence 기준과 NMS IoU 기준은 별개의 설정입니다.

`python examples/detection_lab.py`로 후보 세 개의 점수와 IoU를 확인합니다. NMS 임계값을 0.5에서 0.8로 올리고 살아남는 후보를 예측한 뒤 실행합니다. 수치형 AP를 계산할 때는 평가 이미지별로 같은 클래스의 정답을 한 번씩만 매칭하고, 점수 순으로 precision–recall 변화를 추적합니다. 보고서에는 AP50과 AP50:95를 명시해 구분합니다.

## 실제 모델로 확장

공식 [Ultralytics 검출 문서](https://docs.ultralytics.com/tasks/detect/)에 따라 선택한 모델과 실행 환경을 설치한 뒤, 허가된 로컬 이미지로 아래 예를 실행합니다. 첫 실행에는 모델 가중치를 내려받을 수 있습니다.

```sh
yolo predict model=yolo11n.pt source=sample.jpg device=cpu imgsz=640
```

실험에는 패키지 버전, 모델 이름, 이미지 크기, 장치, 정밀도, 워밍업, 반복 횟수를 적습니다.
