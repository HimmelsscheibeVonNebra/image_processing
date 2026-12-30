# 이진 마스크와 형태학

![점과 구멍이 든 이진 마스크와 열기·닫기 결과](../../web/figures/08-masks.png)

## 기술이 시작된 이야기

**마테롱과 세라가 그림 속 형태를 재는 방법**

조르주 마테롱과 장 세라는 파리 광업학교에서 영상 속 형태를 수학적으로 분석하는 형태학의 기초를 발전시켰습니다. 작은 모양을 탐침처럼 움직이면서 어느 위치에 들어맞는지 묻는 방식으로 생각할 수 있습니다. 실습에서는 3×3 주변 영역이 작은 점, 얇은 선, 전경의 구멍에 서로 다르게 작용하는지 확인합니다.

[장 세라의 수학적 형태학 탄생 회고](https://citeseerx.ist.psu.edu/document?doi=85749ed5e89ce5b2d1d7490ab442da1bf11b18e5&repid=rep1&type=pdf)

## 임계값과 주변 픽셀

회색 영상에서 120 이상이면 전경, 미만이면 배경으로 정해 만든 결과를 **이진 마스크**라고 합니다. 흰색을 전경으로 할 때 **팽창**은 주변에 흰색이 하나라도 있으면 흰색을 남깁니다. **침식**은 주변이 모두 흰색이어야 흰색을 남깁니다. 주변의 크기를 크게 하면 작은 구조에 미치는 영향도 커집니다.

![3×3 창으로 침식과 팽창을 적용한 모눈. 침식으로 사라진 칸과 팽창으로 늘어난 칸을 색으로 표시했습니다](../../web/figures/08-masks-2.png)

| 연산 | 순서 | 관찰할 효과 |
|---|---|---|
| 열기 | 침식 → 팽창 | 작은 전경 점 제거 |
| 닫기 | 팽창 → 침식 | 전경의 작은 구멍이나 짧은 틈 메우기 |

![두께 1, 3, 5픽셀 획에 3×3과 5×5 열기를 적용한 결과. 창보다 얇은 획이 사라집니다](../../web/figures/08-masks-3.png)

## 실습

```python
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

Path("out/image").mkdir(parents=True, exist_ok=True)
mask = Image.new("L", (32, 24))
draw = ImageDraw.Draw(mask)
draw.rectangle((6, 5, 24, 18), fill=255)
draw.point((14, 12), fill=0)
draw.point((3, 9), fill=255)
for name, result in [
    ("mask", mask),
    ("opened", mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))),
    ("closed", mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))),
]:
    result.resize((320, 240), Image.Resampling.NEAREST).save(f"out/image/{name}.png")
```

**확인 문제.** 얇은 글씨를 검출할 때 큰 주변 영역으로 열기를 적용하면 어떤 문제가 생길까요?

<details><summary>풀이</summary>

얇은 획이 침식에서 통째로 없어질 수 있습니다. 사라진 획은 뒤의 팽창에서 그대로 돌아오지 않으므로 획 두께를 보고 작은 영역부터 비교합니다.

</details>
