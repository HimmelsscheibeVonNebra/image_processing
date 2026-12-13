from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

pixels = np.full((96, 160), 36, dtype=float)
pixels[20:75, 45:115] = 185
pixels += np.random.default_rng(42).normal(0, 18, pixels.shape)
noisy = Image.fromarray(pixels.clip(0, 255).astype(np.uint8))

radius = 1.5
blurred = noisy.filter(ImageFilter.GaussianBlur(radius=radius))
edges = blurred.filter(ImageFilter.FIND_EDGES)
out = Path("/lesson-output")
noisy.save(out / "01-noisy.png")
blurred.save(out / "02-blurred.png")
edges.save(out / "03-edges.png")
print("가우시안 블러 반경:", radius)
