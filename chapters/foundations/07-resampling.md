# 크기 조절과 보간

![미세한 줄무늬 원본, 최근접 축소, 영역 평균 축소](../../web/figures/07-resampling.png)

## 기술이 시작된 이야기

**섀넌이 생각한 표본 사이의 정보**

클로드 섀넌은 1949년 논문에서 주파수 범위가 제한된 신호를 일정한 조건의 표본으로 나타낼 수 있음을 설명했습니다. 영상 크기를 줄이는 실습에서도 촘촘한 줄무늬를 먼 간격으로 읽으면 원래 무늬를 구분하기 어려워집니다. 픽셀을 몇 개만 골랐을 때와 주변을 평균한 뒤 줄였을 때를 비교하면 표본을 고르기 전에 어떤 처리가 필요한지 드러납니다.

[섀넌의 Communication in the Presence of Noise](https://www.math.unl.edu/~bdeng1/Teaching/math943/Topics/Genetics/Shannon1949.pdf)

## 새 픽셀의 값을 고르는 방법

이미지를 확대하면 출력 모눈의 좌표가 원본 픽셀 사이에 놓입니다. **최근접 보간**은 가장 가까운 픽셀을 복사합니다. 한 줄에서 두 픽셀이 20과 100이고 새 위치가 한가운데라면 **선형 보간**은 60을 만듭니다. 2차원에서는 주변 네 점을 고려하는 **쌍선형 보간**을 쓸 수 있습니다.

클래스 ID 마스크에는 최근접 보간이 적합합니다. 배경 ID 0과 전경 ID 2 사이에 값 1을 만들면 데이터에 없던 클래스가 생길 수 있습니다.

![최근접 보간과 선형 보간의 비교. 20과 100의 한가운데에서 선형 보간은 60을 만들고, 클래스 ID 0과 2 사이에서는 없던 값 1을 만듭니다](../../web/figures/07-resampling-2.png)

## 축소에서 생기는 문제

짧은 간격으로 반복되는 패턴을 드문드문 샘플링하면 원래와 다른 무늬가 생길 수 있습니다. 이를 **앨리어싱**이라고 합니다. 영역 평균 기반 축소는 새 픽셀에 대응하는 영역의 값을 합쳐 이를 줄입니다.

![96픽셀 줄무늬에서 최근접 축소가 읽는 19개 위치와 그 결과, 그리고 영역 평균으로 얻은 19개 값](../../web/figures/07-resampling-3.png)

## 실습

```python
from pathlib import Path
import numpy as np
from PIL import Image

Path("out/image").mkdir(parents=True, exist_ok=True)
x = np.arange(96)
stripe = np.where((x // 2) % 2, 220, 30).astype(np.uint8)
image = Image.fromarray(np.tile(stripe, (48, 1)))
for name, mode in [("nearest", Image.Resampling.NEAREST), ("box", Image.Resampling.BOX)]:
    small = image.resize((19, 12), mode)
    small.resize(image.size, Image.Resampling.NEAREST).save(f"out/image/resize-{name}.png")
```

**확인 문제.** 96픽셀 폭을 19픽셀로 줄였다가 다시 96픽셀로 확대하면 처음과 같을까요?

<details><summary>풀이</summary>

축소할 때 여러 픽셀을 하나로 합치거나 일부만 골라 저장합니다. 다시 확대할 때는 남은 값으로 사이를 추정하므로 원본 세부 패턴이 모두 돌아오지 않습니다.

</details>
