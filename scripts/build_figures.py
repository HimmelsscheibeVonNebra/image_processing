"""Generate the course's synthetic teaching figures with NumPy and Pillow."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web/figures"
INK = "#172638"
ACCENT = "#0b6457"
MUTED = "#506277"

DIAGRAMS = {
    "01-yolov1": ("Image grid", "Cell predictions", "Box + class scores"),
    "02-yolov2": ("Training box shapes", "IoU-based clustering", "Anchor templates"),
    "03-yolov3": ("416 × 416 input", "52 / 26 / 13 grids", "Three-scale detection"),
    "04-yolov4": ("CSPDarknet53", "SPP + PAN", "Detection heads"),
    "05-yolov5": ("Images + labels", "Train + validate", "Export checkpoint"),
    "06-yolov6": ("Conv(x)", "Batch normalization", "Fused convolution"),
    "07-yolov7": ("Shared features", "Lead + auxiliary heads", "Lead head at inference"),
    "08-yolov8": ("Feature position", "Left / top / right / bottom", "Decoded box"),
    "09-yolov9": ("Input features", "GELAN + training PGI", "Inference path"),
    "10-yolov10": ("Shared features", "Two training assignments", "One-to-one inference"),
    "11-yolo11": ("Image features", "Task-specific heads", "Boxes or masks"),
    "12-yolov12": ("Feature tokens", "Split attention areas", "Local interactions"),
    "13-yolov13": ("Feature locations", "Shared hyperedge", "Group correlation"),
    "14-yolo26": ("Input tensor", "End-to-end prediction", "Detections"),
    "01-container": ("Container", "Demux by stream", "Compressed packets"),
    "02-decode": ("AVPacket", "Decoder + buffer", "AVFrame"),
    "04-source-trace": ("Container I/O", "Demux + decode", "Pixel planes + stride"),
    "05-timestamps": ("Original: S to S + N/F", "Shift both streams", "Clip: 0 to N/F"),
    "03-filters": ("Decoded frames", "Scale + fps", "Encode + mux"),
}


def text(draw, point, value, size, color=INK, anchor=None):
    font = ImageFont.truetype("DejaVuSans.ttf", size)
    draw.text(point, value, font=font, fill=color, anchor=anchor)


def canvas(title, note):
    image = Image.new("RGB", (900, 310), "#f3f6fa")
    draw = ImageDraw.Draw(image)
    text(draw, (35, 28), title, 29)
    text(draw, (35, 268), note, 19, MUTED)
    return image, draw


def flow(name, stages):
    title = name.split("-", 1)[1].replace("yolov", "YOLOv").replace("yolo", "YOLO")
    if name.endswith("yolo11"):
        title = "YOLO11"
    if not name.split("-", 1)[1].startswith("yolo"):
        title = "FFmpeg / " + title.capitalize()
    image, draw = canvas(title, "Conceptual flow")
    for i, label in enumerate(stages):
        left = 35 + 290 * i
        draw.rounded_rectangle((left, 106, left + 250, 208), 12, fill="white", outline="#a4c6be", width=2)
        text(draw, (left + 125, 157), label, 18, anchor="mm")
        if i < 2:
            draw.line((left + 255, 157, left + 278, 157), fill=ACCENT, width=3)
            draw.polygon([(left + 279, 157), (left + 270, 151), (left + 270, 163)], fill=ACCENT)
    image.save(OUT / f"{name}.png")


def comparison(name, title, note, views):
    image, draw = canvas(title, note)
    for i, (label, view) in enumerate(views):
        x = 35 + 290 * i
        image.paste(view.convert("RGB").resize((250, 150), Image.Resampling.NEAREST), (x, 75))
        text(draw, (x, 233), label, 17, MUTED)
    image.save(OUT / f"{name}.png")


def first_pixels():
    image, draw = canvas("A color image is a grid of pixels", "The top-left pixel is (0, 0). x grows right; y grows down.")
    rows = ["........", ".rr.yyy.", ".rr.yyy.", "...b....", ".ggbbb..", ".gg....."]
    colors = {".": "#304159", "r": "#dc4837", "y": "#edbf41", "b": "#3c76df", "g": "#37aa6e"}
    for y, row in enumerate(rows):
        for x, color in enumerate(row):
            left, top = 53 + 28 * x, 82 + 28 * y
            draw.rectangle((left, top, left + 26, top + 26), fill=colors[color])
            if (x, y) == (1, 1):
                draw.rectangle((left, top, left + 26, top + 26), outline="white", width=3)
    draw.line((109, 124, 330, 124), fill=ACCENT, width=2)
    text(draw, (348, 123), "Pixel (1, 1)  |  RGB (220, 72, 55)", 23, anchor="lm")
    for i, (channel, value, color) in enumerate([("R", 220, "#dc4837"), ("G", 72, "#37aa6e"), ("B", 55, "#3c76df")]):
        y = 153 + i * 30
        text(draw, (348, y), channel, 18)
        draw.rectangle((375, y + 4, 375 + value, y + 18), fill=color)
        text(draw, (608, y), str(value), 16, MUTED)
    image.save(OUT / "00-start.png")


def first_video():
    image, draw = canvas("Frames, time, and sampling", "Green outlines mark the frames kept when sampling at 1 FPS.")
    for index in range(4):
        x = 35 + index * 212
        draw.rounded_rectangle((x, 88, x + 190, 199), 8, fill="#e5eef8",
                               outline=ACCENT if index % 2 == 0 else "#9eafc3", width=3)
        left = x + 15 + index * 38
        draw.rectangle((left, 144, left + 26, 170), fill=ACCENT)
        text(draw, (x, 216), f"Frame {index + 1}  |  {index / 2 :g} s", 16, MUTED)
    image.save(OUT / "00-video-basics.png")


def foundations():
    y, x = np.mgrid[:96, :160]
    rgb = np.stack((x, 2 * y, np.full_like(x, 60)), axis=-1).astype(np.uint8)
    rgb[18:54, 20:65] = [220, 65, 45]
    rgb[44:82, 90:138] = [30, 195, 98]
    original = Image.fromarray(rgb)
    gray = original.convert("L")
    red = Image.fromarray(rgb[:, :, 0])
    comparison("01-pixels", "Channels and grayscale", "The red channel and grayscale encode different information.",
               [("RGB", original), ("Red channel", red), ("Grayscale", gray)])

    values = np.asarray(gray, dtype=float) + np.random.default_rng(42).normal(0, 18, gray.size[::-1])
    noisy = Image.fromarray(values.clip(0, 255).astype(np.uint8))
    blur = noisy.filter(ImageFilter.GaussianBlur(1.5))
    comparison("02-filtering", "Noise, smoothing and edges", "Smoothing attenuates noise and changes the edge response.",
               [("Noisy", noisy), ("Gaussian blur", blur), ("Edges after blur", blur.filter(ImageFilter.FIND_EDGES))])

    padded = Image.new("RGB", (160, 96), "#ccd4df")
    padded.paste(original.resize((120, 72)), (20, 12))
    mask = gray.point(lambda value: 255 if value > 100 else 0)
    comparison("03-geometry", "Geometry and segmentation", "Padding shifts coordinates; thresholding assigns pixel labels.",
               [("Original", original), ("Scaled and padded", padded), ("Binary mask", mask)])

    views = []
    for label, boxes in [
        ("Candidates", ((20, 20, 82, 69), (28, 23, 90, 72), (104, 40, 142, 80))),
        ("NMS survivors", ((20, 20, 82, 69), (104, 40, 142, 80))),
    ]:
        view = original.copy()
        draw = ImageDraw.Draw(view)
        for i, box in enumerate(boxes):
            draw.rectangle(box, outline=("#fff7d3", "#6ee7d1", "white")[i], width=2)
        views.append((label, view))
    comparison("04-detection", "Candidate boxes and NMS", "A lower-scored overlapping candidate is removed.",
               views)

    signal = 70 + 100 * ((x > 45) & (x < 115) & (y > 20) & (y < 75)) + 24 * np.sin(2 * np.pi * x / 5)
    spectrum = np.fft.fftshift(np.fft.fft2(signal))
    band = (x - 80) ** 2 + (y - 48) ** 2 <= 16 ** 2
    filtered = np.fft.ifft2(np.fft.ifftshift(spectrum * band)).real
    magnitude = np.log1p(np.abs(spectrum))
    comparison("05-frequency", "Spatial and frequency domains", "A low-pass mask keeps frequencies near the center.",
               [("Input", Image.fromarray(signal.astype(np.uint8))),
                ("Log spectrum", Image.fromarray((255 * magnitude / magnitude.max()).astype(np.uint8))),
                ("Low-pass output", Image.fromarray(filtered.clip(0, 255).astype(np.uint8)))])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    first_pixels()
    first_video()
    foundations()
    for name, stages in DIAGRAMS.items():
        flow(name, stages)
