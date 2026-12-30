# 주파수 영역과 압축

![줄무늬가 있는 입력, 로그 푸리에 스펙트럼, 저역 통과 결과](../../web/figures/05-frequency.png)

*가운데 스펙트럼의 중심에서 먼 성분을 줄이면 오른쪽 그림에서 가느다란 줄무늬가 약해집니다.*

## 기술이 시작된 이야기

**쿨리와 터키가 큰 푸리에 계산을 쪼갠 방법**

제임스 쿨리와 존 터키는 1965년 큰 이산 푸리에 변환을 더 작은 계산으로 나눠 컴퓨터에서 효율적으로 수행하는 알고리즘을 발표했습니다. 이 장의 FFT 실습은 그 계열의 계산으로 이미지 속 반복 패턴을 찾습니다. 줄무늬가 스펙트럼의 어느 위치에 나타나는지 먼저 확인하고 그 위치를 줄였을 때 공간 영상에서 무엇이 달라지는지 살펴봅니다.

[쿨리와 터키의 1965년 논문](https://web.stanford.edu/class/cme324/classics/cooley-tukey.pdf)

## 핵심 이론

FFT에 `fftshift`를 적용하면 주파수 0이 중앙으로 이동합니다. 주기적인 줄무늬는 중심 양쪽에 대응하는 성분을 만들며, 그림은 큰 값에 가려진 성분도 보이도록 크기를 로그로 표시했습니다. 원형 마스크 반경을 줄이면 줄무늬가 약해지고 도형의 경계도 함께 흐려집니다.

![주기 20픽셀과 5픽셀 줄무늬의 스펙트럼. 줄무늬가 촘촘할수록 한 쌍의 봉우리가 중심에서 멀어집니다](../../web/figures/05-frequency-2.png)

2차원 이산 푸리에 변환은 픽셀 배열을 수평·수직 주파수 성분으로 나타냅니다. 저주파는 완만한 밝기 변화, 고주파는 선명한 경계나 빠르게 바뀌는 잡음에 해당합니다. 이상적인 저역 통과 필터는 스펙트럼에 경계를 만들어 공간 영역에 링잉을 일으킬 수 있습니다. JPEG의 블록 기반 변환·양자화는 영상 전체에 적용한 FFT와 계산 단위가 다릅니다.

## 코드 읽기와 실습

`python examples/image_lab.py`로 영상을 만든 뒤 아래 코드를 실행합니다. 반경을 8, 16, 32로 바꾸면서 세부 경계와 링잉을 관찰합니다.

```python
import numpy as np
from PIL import Image

gray = np.asarray(Image.open("out/image/gray.png"), dtype=np.float32)
height, width = gray.shape
spectrum = np.fft.fftshift(np.fft.fft2(gray))
yy, xx = np.ogrid[:height, :width]
passband = (yy - height // 2) ** 2 + (xx - width // 2) ** 2 <= 16 ** 2
filtered = np.fft.ifft2(np.fft.ifftshift(spectrum * passband)).real
Image.fromarray(np.rint(filtered).clip(0, 255).astype(np.uint8)).save(
    "out/image/lowpass.png"
)
```

![통과 반경 8, 16, 32로 저역 통과한 예제 영상과 48번째 행의 밝기 변화. 반경이 작을수록 경계가 흐려지고 경계 주변의 출렁임이 넓어집니다](../../web/figures/05-frequency-3.png)

같은 RGB 원본을 JPEG 품질 20과 90으로 저장한 뒤 파일 크기와 재로딩한 이미지의 평균 제곱 오차를 비교합니다. 오차는 부동소수점 배열에서 계산하고, 검출 입력에 압축을 적용하는 실험에서는 블록 경계가 작은 물체에 미치는 영향도 기록합니다.
