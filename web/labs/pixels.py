from pathlib import Path
import numpy as np
from PIL import Image

y, x = np.mgrid[:96, :160]
rgb = np.stack((x, 2 * y, np.full_like(x, 60)), axis=-1).astype(np.uint8)
rgb[18:54, 20:65] = [220, 65, 45]
rgb[44:82, 90:138] = [30, 195, 98]

image = Image.fromarray(rgb)
gray = image.convert("L")
out = Path("/lesson-output")
image.save(out / "01-rgb.png")
gray.save(out / "02-gray.png")
print("배열 shape:", rgb.shape)
print("빨간 영역의 RGB와 회색조:", rgb[25, 30].tolist(), gray.getpixel((30, 25)))
print("초록 영역의 RGB와 회색조:", rgb[55, 100].tolist(), gray.getpixel((100, 55)))
