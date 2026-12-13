# YOLOv10 · 이중 할당과 NMS 없는 추론

## 학습 목표

학습에서는 one-to-many와 one-to-one 할당을 활용하고, 종단 간 추론은 one-to-one 출력을 사용한다.

## 실습

겹치는 후보에 NMS를 적용한 결과와 one-to-one 방식이 목표로 하는 출력을 비교한다. 계산 과정이나 실행 환경, 관찰 결과를 실습 기록에 남긴다.

## 확인 문제

NMS 없는 추론이 중복 검출을 항상 없앤다고 볼 수 있는가? 결과로 확인한다.

[원 논문 또는 공식 구현](https://github.com/THU-MIG/yolov10) · [검출 공통 실습](../foundations/04-detection.md)
