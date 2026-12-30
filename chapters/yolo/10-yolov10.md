# YOLOv10 · 이중 할당과 NMS 없는 추론

![학습 시 이중 할당과 추론 시 one-to-one 출력](../../web/figures/10-yolov10.png)

## 핵심 이론

One-to-many 할당은 한 정답에 여러 학습 위치를 줄 수 있습니다. One-to-one 경로는 정답당 대표 예측을 학습해 추론에서 중복 후처리 의존을 줄입니다. 양쪽 할당을 어떤 점수로 정렬하는지도 논문의 설계 요소입니다.

![같은 정답 박스에 대해 one-to-many 할당은 격자 위치 네 곳을, one-to-one 할당은 한 곳만 양성으로 표시한 격자 두 개](../../web/figures/10-yolov10-2.png)

## 학습 목표

학습에서는 one-to-many와 one-to-one 할당을 활용하고, 종단 간 추론은 one-to-one 출력을 사용한다.

## 실습

겹치는 후보에 NMS를 적용한 결과와 one-to-one 방식이 목표로 하는 출력을 비교한다. 계산 과정이나 실행 환경, 관찰 결과를 실습 기록에 남긴다.

![IoU 0.681로 겹치는 후보 A와 B, 임계값 0.5의 NMS로 B가 제거된 결과, one-to-one 방식이 목표로 하는 박스 하나짜리 출력을 나란히 놓은 그림](../../web/figures/10-yolov10-3.png)

## 확인 문제

NMS 없는 추론이 중복 검출을 항상 없앤다고 볼 수 있는가? 결과로 확인한다.

[원 논문 또는 공식 구현](https://github.com/THU-MIG/yolov10) · [검출 공통 실습](../foundations/04-detection.md)
