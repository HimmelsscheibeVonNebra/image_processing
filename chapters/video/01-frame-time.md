# 프레임 번호, FPS와 시간축

![일정한 간격과 불규칙한 간격으로 표시되는 프레임](../../web/figures/01-video-frame-time.png)

## 기술이 시작된 이야기

**마레가 감광판에 한 초를 나눠 담은 방법**

생리학자 에티엔쥘 마레는 움직임을 연구하기 위해 1882년 한 장의 감광판에 초당 12장의 연속 사진을 기록하는 장치를 만들었습니다. 표본 사이 간격은 약 0.083초입니다. 두 표본 사이에 아주 짧은 동작이 일어나면 사진에 남을지 생각해 보고, 프레임 실험실의 2 FPS와 8 FPS를 비교합니다.

![0.55초부터 0.70초까지의 짧은 동작이 2 FPS 표본 사이에서는 빠지고 8 FPS와 12 FPS 표본에는 잡히는 모습](../../web/figures/01-video-frame-time-3.png)

[프랑스 공예박물관의 연속 촬영 장치](https://artsandculture.google.com/asset/chronophotographic-gun-%C3%89tienne-jules-marey-otto-lund/KAFgqcxSaDadqw?hl=en)

## 일정한 간격에서 시간을 구하기

4 FPS의 프레임 간격은 0.25초입니다. 시작 시각이 0이고 번호를 0부터 센다면 k번 프레임은 k ÷ FPS초에 시작합니다. 8장의 시작은 0초부터 1.75초까지이며, 마지막 장을 0.25초간 표시하므로 전체 길이는 2초입니다.

![4 FPS와 8 FPS에서 0기준 프레임 번호 k가 k ÷ FPS초에 시작하며, 4번 프레임이 각각 1초와 0.5초에 놓이는 모습](../../web/figures/01-video-frame-time-2.png)

프레임 간격이 달라지는 영상에서는 같은 계산으로 구할 수 없습니다. 세 장이 각각 0초, 0.1초, 0.4초에 표시된다면 두 번째와 세 번째의 간격은 0.3초입니다. 평균 FPS만으로는 표시 시각을 복원할 수 없어 각 프레임의 타임스탬프를 읽습니다.

## 실습

1. [프레임 실험실](index.html#video-basics-lab)에서 4 FPS의 다섯 번째 프레임을 선택해 1초인지 확인합니다.
2. 8 FPS에서 같은 번호를 선택하고 시간이 달라진 이유를 설명합니다.
3. 터미널에서 예제 파일의 프레임 표시 시각을 읽습니다.

```sh
ffprobe -v error -select_streams v:0 \
  -show_entries frame=best_effort_timestamp_time -of csv=p=0 web/labs/sample.webm
```

**확인 문제.** 10 FPS에서 0.3초에 시작하는 프레임의 0기준 번호는?

<details><summary>풀이</summary>

0.3 × 10 = 3입니다. 실습 화면처럼 1부터 세면 네 번째입니다.

</details>
