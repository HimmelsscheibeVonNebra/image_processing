# 밝기 분포와 명암 조절

![어두운 입력, 밝기를 더한 영상, 밝기 범위를 늘린 영상](../../web/figures/06-tone.png)

## 히스토그램을 읽는 법

가로축은 밝기, 세로축은 해당 밝기의 픽셀 수입니다. 픽셀 값이 [40, 40, 80, 120]이면 40인 픽셀이 두 개입니다. 여기에 30을 더하면 [70, 70, 110, 150]이 되며, 최댓값과 최솟값의 차이는 여전히 80입니다. 히스토그램은 밝기의 분포를 보여 주지만, 해당 픽셀의 위치는 보여 주지 않습니다.

## 선형 명암 변환과 포화

출력값을 a × 입력값 + b로 계산할 때 b는 밝기 이동이고 a는 밝기 차이의 배율입니다. 저장 전에 0–255로 자릅니다. 240과 250에 각각 30을 더하면 결과가 둘 다 255가 되어 원래 차이가 사라집니다. NumPy에서 먼저 부동소수점으로 읽으면 8비트 덧셈 오버플로도 피할 수 있습니다.

## 실습

저장소 루트에서 `python examples/image_lab.py`를 실행한 뒤 다음 코드를 실행합니다.

```python
import numpy as np
from PIL import Image

x = np.asarray(Image.open("out/image/gray.png"), dtype=np.float32) * 0.55 + 20
for name, y in {"dim": x, "brighter": x + 45, "contrast": (x - 65) * 2 + 95}.items():
    pixels = np.rint(y).clip(0, 255).astype(np.uint8)
    print(name, pixels.min(), pixels.max(), np.count_nonzero(pixels == 255))
    Image.fromarray(pixels).save(f"out/image/{name}.png")
```

**확인 문제.** 밝기를 많이 올려 하얗게 뭉친 곳의 세부 패턴을 다시 어둡게 해서 복원할 수 있을까요?

<details><summary>풀이</summary>

포화된 픽셀이 모두 255로 저장되면 원래 값의 차이가 사라집니다. 같은 255에 같은 후처리를 적용해도 서로 다른 원래 값을 구분할 수 없습니다.

</details>
