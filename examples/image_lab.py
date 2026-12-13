from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def sobel(image):
    pixels = np.asarray(image, dtype=np.float32)
    windows = np.lib.stride_tricks.sliding_window_view(
        np.pad(pixels, 1, mode="edge"), (3, 3)
    )
    horizontal = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
    dx = (windows * horizontal).sum(axis=(-1, -2))
    dy = (windows * horizontal.T).sum(axis=(-1, -2))
    return Image.fromarray(np.hypot(dx, dy).clip(0, 255).astype(np.uint8))


def main():
    output = Path("out/image")
    output.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (160, 96), (28, 30, 36))
    canvas = ImageDraw.Draw(image)
    canvas.rectangle((18, 19, 67, 74), fill=(220, 65, 45))
    canvas.ellipse((90, 22, 142, 74), fill=(30, 195, 98))
    gray = image.convert("L")
    noise = np.random.default_rng(42).normal(0, 12, (image.height, image.width))
    noisy = Image.fromarray((np.asarray(gray) + noise).clip(0, 255).astype(np.uint8))
    blurred = noisy.filter(ImageFilter.GaussianBlur(radius=1.3))

    for name, result in [
        ("rgb", image), ("gray", gray), ("noisy", noisy),
        ("blurred", blurred), ("edges", sobel(blurred)),
    ]:
        result.save(output / f"{name}.png")
    print(f"Saved five images in {output}")


if __name__ == "__main__":
    main()
