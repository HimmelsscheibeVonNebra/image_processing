"""Supplementary figures for chapters/foundations (<name>-2.png and <name>-3.png).

Every number drawn here is computed from the arrays built in this module.
"""
import importlib.util

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from build_figures import ACCENT, INK, MUTED, OUT, ROOT, comparison, text

BG = "#f3f6fa"
LINE = "#a7b9cf"
GRID = "#e3e9f1"
RED = "#dc4837"
GREEN = "#37aa6e"
BLUE = "#3c76df"
WARN = "#b3261e"
DARK = "#304159"


def frame(title, note, height):
    image = Image.new("RGB", (900, height), BG)
    draw = ImageDraw.Draw(image)
    text(draw, (35, 28), title, 29)
    text(draw, (35, height - 42), note, 19, MUTED)
    return image, draw


def tag(draw, point, value, anchor="la", size=15, fill=INK, color="white"):
    font = ImageFont.truetype("DejaVuSans.ttf", size)
    left, top, right, bottom = draw.textbbox(point, value, font=font, anchor=anchor)
    draw.rectangle((left - 4, top - 3, right + 4, bottom + 3), fill=fill)
    draw.text(point, value, font=font, fill=color, anchor=anchor)


def plot(draw, box, xr, yr, xticks=(), yticks=(), xfmt="{:g}", yfmt="{:g}"):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill="white", outline=LINE)

    def px(value):
        return x0 + (value - xr[0]) / (xr[1] - xr[0]) * (x1 - x0)

    def py(value):
        return y1 - (value - yr[0]) / (yr[1] - yr[0]) * (y1 - y0)

    for tick in yticks:
        draw.line((x0 + 1, py(tick), x1 - 1, py(tick)), fill=GRID)
        text(draw, (x0 - 7, py(tick)), yfmt.format(tick), 15, MUTED, anchor="rm")
    for tick in xticks:
        draw.line((px(tick), y1, px(tick), y1 + 5), fill=LINE)
        text(draw, (px(tick), y1 + 8), xfmt.format(tick), 15, MUTED, anchor="mt")
    return px, py


def curve(draw, px, py, xs, ys, color, width=3):
    draw.line([(px(x), py(y)) for x, y in zip(xs, ys)], fill=color, width=width, joint="curve")


def dot(draw, x, y, color, radius=6):
    draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=color, outline="white")


def lab_scene():
    """The RGB and grayscale images that examples/image_lab.py saves."""
    image = Image.new("RGB", (160, 96), (28, 30, 36))
    canvas = ImageDraw.Draw(image)
    canvas.rectangle((18, 19, 67, 74), fill=(220, 65, 45))
    canvas.ellipse((90, 22, 142, 74), fill=(30, 195, 98))
    return image, image.convert("L")


def luma(rgb):
    return Image.new("RGB", (1, 1), tuple(rgb)).convert("L").getpixel((0, 0))


def save(image, name):
    image.save(OUT / f"{name}.png")


# 00-start ------------------------------------------------------------------

def start_brightness():
    add = 60
    image, draw = frame(f"Adding {add} to every channel",
                        "A channel that would pass 255 stops at 255 (red numbers).", 350)
    pixels = [("Red pixel", (220, 72, 55)), ("Yellow pixel", (237, 191, 65)), ("Blue pixel", (60, 118, 223))]
    for i, (name, rgb) in enumerate(pixels):
        x0 = 35 + 290 * i
        after = tuple(int(v) for v in np.clip(np.array(rgb) + add, 0, 255))
        text(draw, (x0, 70), name, 18)
        draw.rectangle((x0, 100, x0 + 60, 144), fill=rgb)
        text(draw, (x0 + 100, 122), f"+ {add}", 17, MUTED, anchor="mm")
        draw.rectangle((x0 + 140, 100, x0 + 200, 144), fill=after)
        for row, (channel, color) in enumerate(zip("RGB", (RED, GREEN, BLUE))):
            y = 172 + 36 * row
            before, now = rgb[row], after[row]
            clipped = rgb[row] + add > 255
            text(draw, (x0, y + 9), channel, 17, anchor="lm")
            draw.rectangle((x0 + 24, y, x0 + 24 + 128, y + 18), fill="white", outline=LINE)
            draw.rectangle((x0 + 24, y, x0 + 24 + now / 2, y + 18), fill=color)
            mark = x0 + 24 + before / 2
            draw.line((mark, y - 3, mark, y + 21), fill=INK, width=2)
            text(draw, (x0 + 164, y + 9), f"{before} → {now}", 16, WARN if clipped else INK, anchor="lm")
    save(image, "00-start-2")


def start_gray():
    colors = [("Background", (48, 65, 89)), ("Red", (220, 72, 55)), ("Yellow", (237, 191, 65)),
              ("Blue", (60, 118, 223)), ("Green", (55, 170, 110))]
    gray = {name: luma(rgb) for name, rgb in colors}
    gap = abs(gray["Red"] - gray["Blue"])
    image, draw = frame("Grayscale keeps one number per pixel",
                        f"L = 0.299 R + 0.587 G + 0.114 B.  Red and blue end up {gap} gray level"
                        f"{'' if gap == 1 else 's'} apart.", 340)
    for i, (name, rgb) in enumerate(colors):
        x0 = 35 + 168 * i
        text(draw, (x0, 68), name, 18)
        text(draw, (x0, 94), "({}, {}, {})".format(*rgb), 16, MUTED)
        draw.rectangle((x0, 122, x0 + 150, 182), fill=rgb)
        draw.rectangle((x0, 190, x0 + 150, 250), fill=(gray[name],) * 3)
        text(draw, (x0, 258), f"L = {gray[name]}", 18)
    save(image, "00-start-3")


# 01-pixels -----------------------------------------------------------------

def pixels_profile():
    rgb_image, gray_image = lab_scene()
    rgb = np.asarray(rgb_image)
    gray = np.asarray(gray_image)
    row = 48
    image, draw = frame("One row read three ways",
                        "The red channel ranks the square brighter; grayscale ranks the circle brighter.", 400)
    image.paste(rgb_image.resize((250, 150), Image.Resampling.NEAREST), (35, 82))
    y_line = 82 + (row + 0.5) * 150 / 96
    draw.line((35, y_line, 285, y_line), fill="white", width=2)
    text(draw, (35, 240), f"image_lab.py scene, row y = {row}", 16, MUTED)
    for i, (label, x) in enumerate([("Square", 42), ("Circle", 116)]):
        text(draw, (35, 272 + 28 * i), f"{label}:  R {rgb[row, x, 0]},  L {gray[row, x]}", 18)
    px, py = plot(draw, (345, 82, 865, 320), (0, 159), (0, 255), (0, 40, 80, 120, 159), (0, 64, 128, 192, 255))
    xs = np.arange(160)
    for values, color, width in [(rgb[row, :, 1], GREEN, 3), (rgb[row, :, 0], RED, 3), (gray[row], INK, 4)]:
        curve(draw, px, py, xs, values, color, width)
    for x in (42, 116):
        for name, value, color in [("R", rgb[row, x, 0], RED), ("G", rgb[row, x, 1], GREEN), ("L", gray[row, x], INK)]:
            text(draw, (px(x), py(value) - 5), f"{name} {value}", 16, color, anchor="mb")
    save(image, "01-pixels-2")


def pixels_array():
    rgb_image, _ = lab_scene()
    rgb = np.asarray(rgb_image)
    xs, ys = range(16, 21), range(17, 21)
    pick = (19, 18)  # [y, x]
    wrapped = int((np.array([220], np.uint8) + np.array([60], np.uint8))[0])
    safe = int(np.clip(np.array([220], np.int16) + 60, 0, 255)[0])
    image, draw = frame("The image is an array indexed [y, x]",
                        "Convert to a wider type before arithmetic, then clip to 0–255.", 420)
    left, top, width, height = 115, 100, 150, 50
    for column, x in enumerate(xs):
        text(draw, (left + width * column + width / 2, top - 12), f"x = {x}", 16, MUTED, anchor="mm")
    for line, y in enumerate(ys):
        text(draw, (left - 12, top + height * line + height / 2), f"y = {y}", 16, MUTED, anchor="rm")
        for column, x in enumerate(xs):
            box = (left + width * column, top + height * line,
                   left + width * (column + 1) - 2, top + height * (line + 1) - 2)
            draw.rectangle(box, fill=tuple(int(v) for v in rgb[y, x]))
            text(draw, ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2),
                 "{}, {}, {}".format(*rgb[y, x]), 17, "white", anchor="mm")
            if (y, x) == pick:
                draw.rectangle(box, outline="white", width=4)
    shape = ", ".join(str(n) for n in rgb.shape)
    value = ", ".join(str(n) for n in rgb[pick])
    text(draw, (35, 318), f"array.shape = ({shape})     array[{pick[0]}, {pick[1]}] = [{value}]   (outlined cell)", 18)
    text(draw, (35, 348), f"uint8:  220 + 60 = {wrapped}  (wraps around)", 18, WARN)
    text(draw, (480, 348), f"int16, then clip:  220 + 60 = {safe}", 18, ACCENT)
    save(image, "01-pixels-3")


# 02-filtering --------------------------------------------------------------

def filtering_kernels():
    row = np.array([30, 30, 30, 30, 200, 200, 200, 200], dtype=float)
    pixels = np.tile(row, (5, 1))
    windows = np.lib.stride_tricks.sliding_window_view(np.pad(pixels, 1, mode="edge"), (3, 3))
    mean = np.full((3, 3), 1 / 9)
    sobel = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
    mean_out = (windows * mean).sum(axis=(-1, -2))[2]
    sobel_out = (windows * sobel).sum(axis=(-1, -2))[2]
    at = 3
    image, draw = frame("A 3×3 kernel slides along a step edge",
                        f"Outlined window → mean {mean_out[at]:.0f}, Sobel x {sobel_out[at]:.0f}."
                        "  Flat areas give Sobel 0.", 400)
    for k, (name, kernel, labels) in enumerate([
        ("Mean kernel", mean, [["1/9"] * 3] * 3),
        ("Sobel x kernel", sobel, [[f"{v:+d}" if v else "0" for v in line] for line in sobel]),
    ]):
        x0 = 35 + 185 * k
        text(draw, (x0, 78), name, 18)
        for j in range(3):
            for i in range(3):
                box = (x0 + 48 * i, 112 + 48 * j, x0 + 48 * i + 46, 112 + 48 * j + 46)
                draw.rectangle(box, fill="white", outline=LINE)
                text(draw, (box[0] + 23, box[1] + 23), labels[j][i], 17, anchor="mm")
        text(draw, (x0, 268), f"sum = {round(float(kernel.sum()), 6):g}", 18, ACCENT)
    left, size = 520, 43
    for r, (name, values, top) in enumerate([("Input row", row, 96), ("Mean", mean_out, 176), ("Sobel x", sobel_out, 256)]):
        text(draw, (left - 14, top + size / 2), name, 18, anchor="rm")
        for i, value in enumerate(values):
            box = (left + size * i, top, left + size * i + size - 2, top + size - 2)
            if r < 2:
                level = int(round(value))
                fill, ink = (level,) * 3, "white" if level < 140 else INK
            else:
                fill, ink = ("#d5efe6", INK) if value else ("white", MUTED)
            draw.rectangle(box, fill=fill, outline=LINE)
            text(draw, (box[0] + (size - 2) / 2, top + (size - 2) / 2), f"{value:.0f}", 16, ink, anchor="mm")
    draw.rectangle((left + size * (at - 1) - 3, 93, left + size * (at + 2), 96 + size), outline=ACCENT, width=3)
    for top in (176, 256):
        draw.rectangle((left + size * at - 3, top - 3, left + size * (at + 1), top + size), outline=ACCENT, width=3)
    text(draw, (left, 316), "x = 0 … 7, every image row is the same", 16, MUTED)
    save(image, "02-filtering-2")


def filtering_padding():
    _, gray_image = lab_scene()
    pixels = np.asarray(gray_image, dtype=np.float32)
    horizontal = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]])
    views = [("Grayscale input", gray_image)]
    for mode in ("edge", "constant"):
        windows = np.lib.stride_tricks.sliding_window_view(np.pad(pixels, 1, mode=mode), (3, 3))
        dx = (windows * horizontal).sum(axis=(-1, -2))
        dy = (windows * horizontal.T).sum(axis=(-1, -2))
        response = np.hypot(dx, dy)
        border = response[0, response.shape[1] // 2]
        views.append((f"Pad '{mode}': border {border:.0f}",
                      Image.fromarray(response.clip(0, 255).astype(np.uint8))))
    comparison("02-filtering-3", "Padding decides the border response",
               "Zero (constant) padding looks like a dark frame, so Sobel answers along the border.", views)


# 03-geometry ---------------------------------------------------------------

def geometry_scene(box):
    pixels = np.empty((96, 160, 3), np.uint8)
    pixels[:] = (28, 30, 36)
    x1, y1, x2, y2 = box
    pixels[y1:y2, x1:x2] = (220, 65, 45)
    return Image.fromarray(pixels)


def geometry_letterbox():
    box = np.array([20, 16, 68, 56], dtype=float)
    width, height, side = 160, 96, 120
    scale = min(side / width, side / height)
    new_w, new_h = round(width * scale), round(height * scale)
    pad_x, pad_y = (side - new_w) // 2, (side - new_h) // 2
    moved = box * scale + [pad_x, pad_y, pad_x, pad_y]
    back = (moved - [pad_x, pad_y, pad_x, pad_y]) / scale
    assert np.allclose(back, box)
    source = geometry_scene(box.astype(int))
    target = Image.new("RGB", (side, side), "#ccd4df")
    target.paste(source.resize((new_w, new_h), Image.Resampling.BILINEAR), (pad_x, pad_y))
    image, draw = frame("Letterbox: the box moves with the pixels",
                        "Forward: scale, then add padding.  Back: subtract padding, then divide by the scale.", 400)
    zoom = 1.75
    for origin, view, coords, caption in [
        ((35, 100), source, box, f"Original {width} × {height}"),
        ((655, 80), target, moved, f"Letterbox {side} × {side}"),
    ]:
        size = (round(view.width * zoom), round(view.height * zoom))
        image.paste(view.resize(size, Image.Resampling.NEAREST), origin)
        x1, y1, x2, y2 = (coords * zoom + [origin[0], origin[1]] * 2).tolist()
        draw.rectangle((x1, y1, x2, y2), outline="white", width=3)
        tag(draw, (x1, y1 - 6), f"({coords[0]:g}, {coords[1]:g})", "lb")
        tag(draw, (x2 + 6, y2 + 6), f"({coords[2]:g}, {coords[3]:g})", "lt")
        text(draw, (origin[0], origin[1] + size[1] + 8), caption, 17, MUTED)
    lines = [
        (f"s = min({side}/{width}, {side}/{height}) = {scale:g}", INK),
        (f"scaled size {new_w} × {new_h}", INK),
        (f"padding = ({pad_x}, {pad_y})", INK),
        (f"x′ = {scale:g}·x + {pad_x}", ACCENT),
        (f"y′ = {scale:g}·y + {pad_y}", ACCENT),
        ("", INK),
        (f"x = ({moved[2]:g} − {pad_x}) / {scale:g} = {back[2]:g}", MUTED),
        (f"y = ({moved[3]:g} − {pad_y}) / {scale:g} = {back[3]:g}", MUTED),
    ]
    for i, (line, color) in enumerate(lines):
        text(draw, (350, 92 + 28 * i), line, 17, color)
    save(image, "03-geometry-2")


def geometry_rotation():
    box = (20, 16, 68, 56)
    angle, centre = 15, np.array([80.0, 48.0])
    corners = np.array([(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])], dtype=float)
    c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    rotated = (corners - centre) @ np.array([[c, s], [-s, c]]) + centre
    low, high = rotated.min(axis=0), rotated.max(axis=0)
    image, draw = frame("Rotation: transform four corners, then take min and max",
                        "The new axis-aligned box encloses the rotated one, so it is larger.", 452)
    zoom, x0, y0 = 3, 55, 82
    draw.rectangle((x0, y0, x0 + 160 * zoom, y0 + 96 * zoom), fill="white", outline=LINE)
    for gx in range(16, 160, 16):
        draw.line((x0 + gx * zoom, y0 + 1, x0 + gx * zoom, y0 + 96 * zoom - 1), fill=GRID)
    for gy in range(16, 96, 16):
        draw.line((x0 + 1, y0 + gy * zoom, x0 + 160 * zoom - 1, y0 + gy * zoom), fill=GRID)
    for value in (0, 80, 160):
        text(draw, (x0 + value * zoom, y0 + 96 * zoom + 6), str(value), 15, MUTED, anchor="mt")
    for value in (0, 48, 96):
        text(draw, (x0 - 7, y0 + value * zoom), str(value), 15, MUTED, anchor="rm")

    def to_px(point):
        return (x0 + point[0] * zoom, y0 + point[1] * zoom)

    draw.rectangle((*to_px(low), *to_px(high)), outline=RED, width=3)
    draw.polygon([to_px(p) for p in corners], outline=MUTED, width=2)
    draw.polygon([to_px(p) for p in rotated], outline=ACCENT, width=3)
    for p in rotated:
        dot(draw, *to_px(p), ACCENT)
    cx, cy = to_px(centre)
    draw.line((cx - 8, cy, cx + 8, cy), fill=INK, width=2)
    draw.line((cx, cy - 8, cx, cy + 8), fill=INK, width=2)
    text(draw, (cx + 12, cy), "centre", 15, MUTED, anchor="lm")
    px = 572
    legend = [(MUTED, "original ({}, {}, {}, {})".format(*box)),
              (ACCENT, f"rotated {angle}° about ({centre[0]:g}, {centre[1]:g})"),
              (RED, "new axis-aligned box")]
    for i, (color, label) in enumerate(legend):
        y = 94 + 27 * i
        draw.line((px, y, px + 26, y), fill=color, width=4)
        text(draw, (px + 36, y), label, 16, anchor="lm")
    text(draw, (px, 172), "Rotated corners (x, y):", 16, MUTED)
    for i, p in enumerate(rotated):
        text(draw, (px + (i % 2) * 150, 198 + 26 * (i // 2)), f"({p[0]:.1f}, {p[1]:.1f})", 16)
    text(draw, (px, 262), f"x: min {low[0]:.1f}, max {high[0]:.1f}", 16)
    text(draw, (px, 288), f"y: min {low[1]:.1f}, max {high[1]:.1f}", 16)
    text(draw, (px, 322), "New box:", 16, RED)
    text(draw, (px, 346), f"({low[0]:.1f}, {low[1]:.1f}, {high[0]:.1f}, {high[1]:.1f})", 17, RED)
    save(image, "03-geometry-3")


# 04-detection --------------------------------------------------------------

def detection_lab():
    spec = importlib.util.spec_from_file_location("detection_lab", ROOT / "examples/detection_lab.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CANDIDATES = [
    ("square", 0.94, (10, 10, 30, 30)),
    ("square", 0.83, (12, 12, 32, 32)),
    ("circle", 0.76, (12, 12, 32, 32)),
]


def detection_iou():
    lab = detection_lab()
    a, b = CANDIDATES[0][2], CANDIDATES[1][2]
    inter = (max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3]))
    iw, ih = inter[2] - inter[0], inter[3] - inter[1]
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    union = area_a + area_b - iw * ih
    value = lab.iou(a, b)
    assert abs(value - iw * ih / union) < 1e-12
    image, draw = frame("IoU = intersection area / union area",
                        "xyxy excludes the right and bottom edge, so width = x2 − x1.", 430)
    low, unit, x0, y0 = 6, 9, 60, 85

    def to_px(box):
        return tuple(o + (v - low) * unit for v, o in zip(box, (x0, y0, x0, y0)))

    draw.rectangle((x0, y0, x0 + 30 * unit, y0 + 30 * unit), fill="white", outline=LINE)
    draw.rectangle(to_px(a), fill="#bfe6da")
    draw.rectangle(to_px(b), fill="#f6e3a6")
    draw.rectangle(to_px(inter), fill="#7fc3a2")
    for g in range(2, 30, 2):
        draw.line((x0 + g * unit, y0 + 1, x0 + g * unit, y0 + 30 * unit - 1), fill="#d5dde8")
        draw.line((x0 + 1, y0 + g * unit, x0 + 30 * unit - 1, y0 + g * unit), fill="#d5dde8")
    draw.rectangle(to_px(a), outline=ACCENT, width=3)
    draw.rectangle(to_px(b), outline="#b7791f", width=3)
    for value_tick in (10, 20, 30):
        text(draw, (x0 + (value_tick - low) * unit, y0 + 30 * unit + 6), str(value_tick), 15, MUTED, anchor="mt")
        text(draw, (x0 - 7, y0 + (value_tick - low) * unit), str(value_tick), 15, MUTED, anchor="rm")
    ax1, ay1, _, _ = to_px(a)
    _, _, bx2, by2 = to_px(b)
    tag(draw, (ax1, ay1 - 7), "A ({}, {}, {}, {})".format(*a), "lb", fill=ACCENT)
    tag(draw, (bx2, by2 + 7), "B ({}, {}, {}, {})".format(*b), "rt", fill="#8a5a12")
    ix1, iy1, ix2, iy2 = to_px(inter)
    text(draw, ((ix1 + ix2) / 2, (iy1 + iy2) / 2), f"{iw} × {ih}", 19, anchor="mm")
    px = 420
    rows = [
        (f"Area A = {a[2] - a[0]} × {a[3] - a[1]} = {area_a}", INK, 20),
        (f"Area B = {b[2] - b[0]} × {b[3] - b[1]} = {area_b}", INK, 20),
        (f"Intersection = {iw} × {ih} = {iw * ih}", INK, 20),
        (f"Union = {area_a} + {area_b} − {iw * ih} = {union}", INK, 20),
        (f"IoU = {iw * ih} / {union} = {value:.3f}", ACCENT, 27),
    ]
    for i, (line, color, size) in enumerate(rows):
        text(draw, (px, 112 + 44 * i + (10 if i == 4 else 0)), line, size, color)
    save(image, "04-detection-2")


def detection_nms():
    lab = detection_lab()
    best = CANDIDATES[0]
    thresholds = (0.5, 0.8)
    kept = {t: lab.nms(CANDIDATES, t) for t in thresholds}
    overlap = lab.iou(best[2], CANDIDATES[1][2])
    image, draw = frame("One IoU, two NMS thresholds",
                        "NMS removes a box only when it has the same class and IoU above the threshold.", 380)
    x0, x1, y = 120, 780, 118

    def at(value):
        return x0 + value * (x1 - x0)

    draw.line((x0, y, x1, y), fill=LINE, width=4)
    for value, label in [(0, "0"), (1, "1")] + [(t, f"threshold {t:g}") for t in thresholds]:
        draw.line((at(value), y - 9, at(value), y + 9), fill=INK, width=3)
        text(draw, (at(value), y + 16), label, 16, anchor="mt")
    dot(draw, at(overlap), y, ACCENT, 8)
    text(draw, (at(overlap), y - 16), f"IoU with top box = {overlap:.3f}", 17, ACCENT, anchor="mb")
    columns = [60, 215, 330, 560, 720]
    headers = ["Class", "Score", "IoU with top box"] + [f"NMS at {t:g}" for t in thresholds]
    for x, header in zip(columns, headers):
        text(draw, (x, 190), header, 16, MUTED)
    draw.line((60, 215, 840, 215), fill=LINE, width=2)
    for i, candidate in enumerate(CANDIDATES):
        top = 226 + 34 * i
        name, score, box = candidate
        if candidate is best:
            relation = "top score"
        else:
            relation = f"{lab.iou(best[2], box):.3f}" + ("" if name == best[0] else ", other class")
        text(draw, (columns[0], top), name, 18)
        text(draw, (columns[1], top), f"{score:.2f}", 18)
        text(draw, (columns[2], top), relation, 18)
        for x, t in zip(columns[3:], thresholds):
            alive = candidate in kept[t]
            text(draw, (x, top), "kept" if alive else "removed", 18, ACCENT if alive else WARN)
    save(image, "04-detection-3")


# 05-frequency --------------------------------------------------------------

def frequency_stripes():
    width = 160
    xs = np.arange(width)
    image, draw = frame("Stripe period sets the peak position",
                        "Finer stripes put their pair of peaks farther from the centre (frequency 0).", 440)
    for r, period in enumerate((20, 5)):
        top = 84 + 150 * r
        signal = 128 + 60 * np.sin(2 * np.pi * xs / period)
        magnitude = np.abs(np.fft.fftshift(np.fft.fft(signal))) / width
        freq = np.arange(width) - width // 2
        peak = int(freq[np.argmax(np.where(freq > 0, magnitude, 0))])
        strip = Image.fromarray(np.tile(np.rint(signal).astype(np.uint8), (70, 1)))
        image.paste(strip.convert("RGB").resize((250, 70), Image.Resampling.BILINEAR), (35, top))
        text(draw, (35, top + 78), f"Period {period} px  =  {width // period} cycles", 16)
        text(draw, (35, top + 100), f"across {width} px", 16, MUTED)
        px, py = plot(draw, (350, top, 865, top + 100), (-80, 80), (0, 175), (-80, -40, 0, 40, 80), (0, 128))
        for k, m in zip(freq, magnitude):
            if m > 0.5:
                draw.line((px(k), py(0), px(k), py(m)), fill=ACCENT if k else INK, width=4)
        text(draw, (px(0) + 8, py(128) + 2), "0 (mean)", 15, INK, anchor="lt")
        for k in (-peak, peak):
            text(draw, (px(k), py(magnitude[k + width // 2]) - 5), f"{k:+d}", 16, ACCENT, anchor="mb")
    text(draw, (865, 386), "horizontal frequency (cycles per 160 px), |FFT| / N", 15, MUTED, anchor="rb")
    save(image, "05-frequency-2")


def frequency_radius():
    _, gray_image = lab_scene()
    gray = np.asarray(gray_image, dtype=np.float32)
    height, width = gray.shape
    spectrum = np.fft.fftshift(np.fft.fft2(gray))
    yy, xx = np.ogrid[:height, :width]
    row = 48
    results = []
    for radius in (8, 16, 32):
        passband = (yy - height // 2) ** 2 + (xx - width // 2) ** 2 <= radius ** 2
        results.append((radius, np.fft.ifft2(np.fft.ifftshift(spectrum * passband)).real))
    low = min(r[row].min() for _, r in results)
    high = max(r[row].max() for _, r in results)
    image, draw = frame("Low-pass radius: detail versus ringing",
                        f"Input holds only {gray.min():.0f}–{gray.max():.0f}. Values outside that range come from ringing.", 478)
    for i, (radius, filtered) in enumerate(results):
        x0 = 35 + 290 * i
        view = Image.fromarray(np.rint(filtered).clip(0, 255).astype(np.uint8))
        image.paste(view.convert("RGB").resize((250, 150), Image.Resampling.NEAREST), (x0, 75))
        y_line = 75 + (row + 0.5) * 150 / height
        draw.line((x0, y_line, x0 + 8, y_line), fill="white", width=2)
        draw.line((x0 + 242, y_line, x0 + 250, y_line), fill="white", width=2)
        text(draw, (x0, 233), f"Radius {radius}:  {filtered.min():.0f} to {filtered.max():.0f}", 17)
        box = (x0, 266, x0 + 250, 396)
        px, py = plot(draw, box, (0, width - 1), (low - 12, high + 12))
        for level in (gray[row].min(), gray[row].max()):
            draw.line((x0 + 1, py(level), x0 + 249, py(level)), fill=GRID, width=2)
        curve(draw, px, py, np.arange(width), gray[row], LINE, 2)
        curve(draw, px, py, np.arange(width), filtered[row], ACCENT, 3)
    text(draw, (865, 402), f"row y = {row}:  grey = input, green = filtered", 15, MUTED, anchor="ra")
    save(image, "05-frequency-3")


# 06-tone -------------------------------------------------------------------

def tone_histograms():
    x = np.tile(np.linspace(25, 110, 160), (96, 1))
    x[20:70, 35:95] += 22
    versions = [("Dim input", x), ("Add 45", x + 45), ("Contrast: (x − 65) × 2 + 95", (x - 65) * 2 + 95)]
    edges = np.arange(0, 257, 4)
    data = []
    for name, values in versions:
        pixels = np.rint(values).clip(0, 255).astype(np.uint8)
        data.append((name, pixels, np.histogram(pixels, bins=edges)[0]))
    top = max(counts.max() for _, _, counts in data)
    image, draw = frame("Histograms: a shift moves, a gain spreads",
                        "Same pixel count in each. Spreading the values makes every bar lower.", 390)
    for i, (name, pixels, counts) in enumerate(data):
        x0 = 35 + 290 * i
        text(draw, (x0, 70), name, 17)
        px, py = plot(draw, (x0, 100, x0 + 250, 260), (0, 256), (0, top * 1.08), (0, 128, 255))
        for left, count in zip(edges[:-1], counts):
            if count:
                draw.rectangle((px(left), py(count), px(left + 4) - 1, py(0) - 1), fill=ACCENT)
        low, high = int(pixels.min()), int(pixels.max())
        draw.line((px(low), 296, px(high), 296), fill=INK, width=3)
        for edge in (low, high):
            draw.line((px(edge), 290, px(edge), 302), fill=INK, width=3)
        text(draw, (x0, 310), f"{low} to {high}  (spread {high - low})", 16)
    save(image, "06-tone-2")


def tone_curves():
    xs = np.arange(256)
    lines = [("unchanged", 1, 0, MUTED), ("brightness", 1, 30, ACCENT), ("contrast", 2, -35, BLUE)]
    image, draw = frame("output = clip(a × input + b, 0, 255)",
                        "Where a line lies flat on 0 or 255, different inputs become the same output.", 452)
    px, py = plot(draw, (85, 82, 425, 352), (0, 255), (0, 255), (0, 64, 128, 192, 255), (0, 64, 128, 192, 255))
    text(draw, (255, 382), "input", 15, MUTED, anchor="mt")

    def apply(value, a, b):
        return int(np.clip(a * value + b, 0, 255))

    for _, a, b, color in lines:
        curve(draw, px, py, xs, np.clip(a * xs + b, 0, 255), color, 3)
    for value in (240, 250):
        dot(draw, px(value), py(apply(value, 1, 30)), ACCENT, 5)
    for value in (100, 110):
        dot(draw, px(value), py(apply(value, 2, -35)), BLUE, 5)
    left = 470
    notes = [
        (MUTED, "a = 1, b = 0", "output equals input"),
        (ACCENT, "a = 1, b = 30  (shift)",
         f"240 → {apply(240, 1, 30)},  250 → {apply(250, 1, 30)}:  difference lost"),
        (BLUE, "a = 2, b = −35  (gain)",
         f"100 → {apply(100, 2, -35)},  110 → {apply(110, 2, -35)}:  difference 10 → "
         f"{apply(110, 2, -35) - apply(100, 2, -35)}"),
    ]
    for i, (color, head, body) in enumerate(notes):
        y = 100 + 84 * i
        draw.line((left, y + 10, left + 30, y + 10), fill=color, width=4)
        text(draw, (left + 42, y), head, 18)
        text(draw, (left + 42, y + 28), body, 16, MUTED)
    low = int(np.argmax(np.clip(2 * xs - 35, 0, 255) > 0)) - 1
    high = int(np.argmax(np.clip(2 * xs - 35, 0, 255) == 255))
    text(draw, (left + 42, 100 + 84 * 2 + 54), f"flat for input ≤ {low} and ≥ {high}", 16, MUTED)
    save(image, "06-tone-3")


# 07-resampling -------------------------------------------------------------

def step_points(values):
    points = []
    for i, value in enumerate(values):
        points += [(max(i - 0.5, 0), value), (min(i + 0.5, len(values) - 1), value)]
    return points


def resampling_interp():
    image, draw = frame("Nearest copies a neighbour, linear mixes two",
                        "Mixing suits brightness. For class IDs it invents a label.", 440)
    panels = [
        ("Brightness: neighbours 20 and 100", (70, 112, 440, 330), [20, 100, 40, 80], (0, 125), (0, 20, 60, 100),
         0.5, "linear: {:g}"),
        ("Class IDs: 0 and 2", (560, 112, 865, 330), [0, 0, 2, 2], (-0.4, 2.6), (0, 1, 2),
         1.5, "{:g}: no such class"),
    ]
    for title, box, values, yr, yticks, where, label in panels:
        text(draw, (box[0], 74), title, 18)
        px, py = plot(draw, box, (-0.15, 3.15), yr, (0, 1, 2, 3), yticks)
        draw.line([(px(x), py(y)) for x, y in step_points(values)], fill=BLUE, width=3)
        curve(draw, px, py, range(4), values, ACCENT, 3)
        for i, value in enumerate(values):
            dot(draw, px(i), py(value), INK)
        mixed = float(np.interp(where, range(4), values))
        dot(draw, px(where), py(mixed), WARN, 7)
        tag(draw, (px(where) + 14, py(mixed) + 12), label.format(mixed), "lt", 16, fill=WARN)
    for x, color, label in [(70, BLUE, "nearest"), (210, ACCENT, "linear"), (340, INK, "source pixel (x axis: pixel index)")]:
        if color == INK:
            dot(draw, x + 13, 372, INK)
        else:
            draw.line((x, 372, x + 26, 372), fill=color, width=4)
        text(draw, (x + 36, 372), label, 16, anchor="lm")
    save(image, "07-resampling-2")


def resampling_aliasing():
    x = np.arange(96)
    stripe = np.where((x // 2) % 2, 220, 30).astype(np.uint8)
    source = Image.fromarray(np.tile(stripe, (48, 1)))
    nearest = np.asarray(source.resize((19, 12), Image.Resampling.NEAREST))[0]
    box = np.asarray(source.resize((19, 12), Image.Resampling.BOX))[0]
    picked = [int((i + 0.5) * 96 / 19) for i in range(19)]
    assert [int(stripe[p]) for p in picked] == nearest.tolist()
    image, draw = frame("Why nearest shows false stripes",
                        f"Nearest gives only {nearest.min()} or {nearest.max()} in uneven runs; "
                        f"averaging stays between {box.min()} and {box.max()}.", 420)
    x0, cell, wide = 42, 8.5, 816 / 19
    text(draw, (x0, 70), "Input row: 96 pixels, 2 dark then 2 bright.  Outlined = read by nearest.", 16)
    for i, value in enumerate(stripe):
        draw.rectangle((x0 + cell * i, 96, x0 + cell * (i + 1) - 1, 138), fill=(int(value),) * 3)

    def cells(values, top):
        for i, value in enumerate(values):
            value = int(value)
            left = x0 + wide * i
            draw.rectangle((left, top, left + wide - 2, top + 44), fill=(value,) * 3, outline=LINE)
            text(draw, (left + (wide - 2) / 2, top + 22), str(value), 15, "white" if value < 140 else INK, anchor="mm")

    for i, p in enumerate(picked):
        centre = x0 + cell * (p + 0.5)
        draw.rectangle((x0 + cell * p - 1, 94, x0 + cell * (p + 1), 140), outline=ACCENT, width=3)
        draw.line((centre, 141, x0 + wide * (i + 0.5), 180), fill=ACCENT, width=2)
    cells(nearest, 182)
    text(draw, (x0, 234), "Nearest → 19 pixels: each copies one input pixel", 16)
    text(draw, (x0, 280), "Area average (BOX) → 19 pixels: each averages about 5 input pixels", 16)
    cells(box, 306)
    save(image, "07-resampling-3")


# 08-masks ------------------------------------------------------------------

def draw_mask(draw, x0, y0, size, mask, reference=None):
    """Draw a 0/255 mask; compared with reference, lost pixels are red and gained ones green."""
    for y in range(mask.shape[0]):
        for x in range(mask.shape[1]):
            on = bool(mask[y, x])
            fill = "white" if on else DARK
            if reference is not None and on != bool(reference[y, x]):
                fill = "#58c79a" if on else "#f09a8f"
            draw.rectangle((x0 + size * x, y0 + size * y, x0 + size * (x + 1) - 2, y0 + size * (y + 1) - 2), fill=fill)


def legend_boxes(draw, y, items):
    x = 35
    for color, label in items:
        draw.rectangle((x, y - 9, x + 18, y + 9), fill=color, outline=LINE)
        text(draw, (x + 28, y), label, 16, anchor="lm")
        x += 28 + draw.textlength(label, font=ImageFont.truetype("DejaVuSans.ttf", 16)) + 34


def masks_window():
    mask = np.zeros((8, 12), np.uint8)
    mask[1:6, 1:8] = 255
    mask[3, 4] = 0
    mask[2, 10] = 255
    source = Image.fromarray(mask)
    eroded = np.asarray(source.filter(ImageFilter.MinFilter(3)))
    dilated = np.asarray(source.filter(ImageFilter.MaxFilter(3)))
    cx, cy = 1, 1
    count = int((mask[cy - 1:cy + 2, cx - 1:cx + 2] > 0).sum())
    image, draw = frame("Erosion and dilation with a 3×3 window",
                        f"Outlined window: {count} of 9 white → erosion writes "
                        f"{'white' if eroded[cy, cx] else 'black'}, dilation writes "
                        f"{'white' if dilated[cy, cx] else 'black'} at its centre.", 400)
    size = 22
    views = [("Input", mask, None), ("Erosion: all 9 must be white", eroded, mask),
             ("Dilation: 1 white is enough", dilated, mask)]
    for i, (label, view, reference) in enumerate(views):
        x0 = 35 + 290 * i
        draw_mask(draw, x0, 80, size, view, reference)
        draw.rectangle((x0 + size * (cx - 1) - 2, 80 + size * (cy - 1) - 2,
                        x0 + size * (cx + 2), 80 + size * (cy + 2)), outline="#f0a500", width=3)
        text(draw, (x0, 266), label, 17, MUTED)
    legend_boxes(draw, 318, [("white", "foreground"), (DARK, "background"),
                             ("#f09a8f", "removed by erosion"), ("#58c79a", "added by dilation")])
    save(image, "08-masks-2")


def masks_strokes():
    mask = np.zeros((16, 30), np.uint8)
    strokes = [(1, 4), (3, 10), (5, 19)]  # (width, left)
    for width, left in strokes:
        mask[2:14, left:left + width] = 255
    source = Image.fromarray(mask)
    views = [("Input strokes", mask)]
    for n in (3, 5):
        opened = np.asarray(source.filter(ImageFilter.MinFilter(n)).filter(ImageFilter.MaxFilter(n)))
        lost = [str(width) for width, left in strokes if not opened[:, left:left + width].any()]
        views.append((f"Opening {n}×{n}: {' and '.join(lost)} px lost", opened))
    image, draw = frame("Opening erases strokes thinner than the window",
                        "Erosion deletes a thin stroke completely, so dilation has nothing to grow back.", 340)
    size = 8
    for i, (label, view) in enumerate(views):
        x0 = 35 + 290 * i
        draw_mask(draw, x0, 100, size, view, mask)
        text(draw, (x0, 238), label, 17, MUTED)
        for width, left in strokes:
            text(draw, (x0 + size * (left + width / 2), 92), f"{width} px", 15, anchor="mb")
    legend_boxes(draw, 280, [("white", "kept"), ("#f09a8f", "removed")])
    save(image, "08-masks-3")


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for figure in (
        start_brightness, start_gray, pixels_profile, pixels_array,
        filtering_kernels, filtering_padding, geometry_letterbox, geometry_rotation,
        detection_iou, detection_nms, frequency_stripes, frequency_radius,
        tone_histograms, tone_curves, resampling_interp, resampling_aliasing,
        masks_window, masks_strokes,
    ):
        figure()


if __name__ == "__main__":
    build()
