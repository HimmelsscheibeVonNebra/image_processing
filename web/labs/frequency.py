from pathlib import Path
import numpy as np
from PIL import Image

y, x = np.mgrid[:96, :160]
pixels = 70 + 100 * ((x > 45) & (x < 115) & (y > 20) & (y < 75))
pixels = np.clip(pixels + 24 * np.sin(2 * np.pi * x / 5), 0, 255)
spectrum = np.fft.fftshift(np.fft.fft2(pixels))
radius = 16
passband = (x - 80) ** 2 + (y - 48) ** 2 <= radius ** 2
filtered = np.fft.ifft2(np.fft.ifftshift(spectrum * passband)).real

out = Path("/lesson-output")
Image.fromarray(pixels.astype(np.uint8)).save(out / "01-input.png")
Image.fromarray(filtered.clip(0, 255).astype(np.uint8)).save(out / "02-lowpass.png")
print("통과시킨 주파수 반경:", radius)
