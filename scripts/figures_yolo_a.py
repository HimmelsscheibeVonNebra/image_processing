"""Supplementary teaching figures for the YOLOv1–YOLOv7 chapters (NumPy + Pillow).

Every number drawn here is computed in this file or quoted from the chapter text.
"""
import numpy as np
from PIL import Image, ImageDraw

from build_figures import ACCENT, INK, MUTED, OUT, text

BG = "#f3f6fa"
LINE = "#a7b9cf"
SOFT = "#a4c6be"
RED = "#dc4837"
BLUE = "#3c76df"
YELLOW = "#edbf41"
GREEN_FILL = "#bfe3d8"
BLUE_FILL = "#dce8f8"
MINUS = "\u2212"


def sheet(title, note, height):
    image = Image.new("RGB", (900, height), BG)
    draw = ImageDraw.Draw(image)
    text(draw, (35, 28), title, 29)
    text(draw, (35, height - 42), note, 19, MUTED)
    return image, draw


def num(value, digits=4):
    """Format a number with a real minus sign."""
    return f"{value:.{digits}f}".replace("-", MINUS)


def short(value):
    """Format without trailing zeros."""
    return f"{value:g}".replace("-", MINUS)


def arrow(draw, start, end, color=ACCENT, width=3, head=8):
    draw.line((*start, *end), fill=color, width=width)
    (x1, y1), (x2, y2) = start, end
    length = max(1e-9, ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5)
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    left = (x2 - head * ux + head * 0.6 * uy, y2 - head * uy - head * 0.6 * ux)
    right = (x2 - head * ux - head * 0.6 * uy, y2 - head * uy + head * 0.6 * ux)
    draw.polygon([(x2 + 2 * ux, y2 + 2 * uy), left, right], fill=color)


def dashed(draw, start, end, color, width=2, dash=7, gap=5):
    (x1, y1), (x2, y2) = start, end
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    if length == 0:
        return
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    position = 0.0
    while position < length:
        stop = min(position + dash, length)
        draw.line((x1 + ux * position, y1 + uy * position, x1 + ux * stop, y1 + uy * stop),
                  fill=color, width=width)
        position += dash + gap


def dashed_box(draw, box, color, width=2):
    x1, y1, x2, y2 = box
    for start, end in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)),
                       ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
        dashed(draw, start, end, color, width)


def grid(draw, left, top, size, cells, color=LINE, width=1):
    for i in range(cells + 1):
        offset = round(size * i / cells)
        draw.line((left + offset, top, left + offset, top + size), fill=color, width=width)
        draw.line((left, top + offset, left + size, top + offset), fill=color, width=width)


def center_iou(first, second):
    """IoU of two (w, h) shapes that share a centre."""
    inter = min(first[0], second[0]) * min(first[1], second[1])
    return inter / (first[0] * first[1] + second[0] * second[1] - inter)


# --------------------------------------------------------------------------- YOLOv1

def yolov1_cell():
    side, cells = 448, 7                     # input and grid of the original paper
    cell = side // cells
    box = (150, 170, 330, 400)               # example object, xyxy in input pixels
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    col, row = int(cx // cell), int(cy // cell)

    image, draw = sheet("YOLOv1: the cell that owns the centre predicts the box",
                        "The grid cell containing the object centre is responsible for that object.", 440)
    left, top, size = 60, 100, 266
    scale = size / side
    draw.rectangle((left, top, left + size, top + size), fill="#e5eef8")
    px = lambda v: v * scale
    draw.rectangle((left + col * size // cells, top + row * size // cells,
                    left + (col + 1) * size // cells, top + (row + 1) * size // cells), fill=GREEN_FILL)
    grid(draw, left, top, size, cells)
    for i in range(cells):
        text(draw, (left + (i + 0.5) * size / cells, top - 12), str(i), 15, MUTED, anchor="mm")
        text(draw, (left - 13, top + (i + 0.5) * size / cells), str(i), 15, MUTED, anchor="mm")
    draw.rectangle((left + px(box[0]), top + px(box[1]), left + px(box[2]), top + px(box[3])),
                   outline=RED, width=3)
    draw.ellipse((left + px(cx) - 6, top + px(cy) - 6, left + px(cx) + 6, top + px(cy) + 6), fill=RED)
    text(draw, (left + size / 2, top + size + 8), f"{side} × {side} input, {cells} × {cells} grid", 16, MUTED, anchor="mt")

    x = 372
    text(draw, (x, 84), f"cell size = {side} / {cells} = {cell} px", 18)
    text(draw, (x, 112), f"box centre = ({short(cx)}, {short(cy)}) px", 18, RED)
    text(draw, (x, 140), f"column = floor({short(cx)} / {cell}) = {col}", 18)
    text(draw, (x, 168), f"row = floor({short(cy)} / {cell}) = {row}", 18)

    boxes, values, classes = 2, 5, 20
    total = boxes * values + classes
    text(draw, (x, 212), f"Output of cell (column {col}, row {row}): {total} numbers", 18, ACCENT)
    slot = 16
    y = 244
    groups = [("box 1", values, "#f6d9d4"), ("box 2", values, "#fbeec4"), (f"{classes} class scores", classes, GREEN_FILL)]
    cursor = x
    for label, count, fill in groups:
        for i in range(count):
            draw.rectangle((cursor + i * slot, y, cursor + (i + 1) * slot, y + 30), fill=fill, outline="#8497ad")
        draw.rectangle((cursor, y, cursor + count * slot, y + 30), outline=INK, width=2)
        text(draw, (cursor + count * slot / 2, y + 44), label, 15, anchor="mm")
        cursor += count * slot
    text(draw, (x, 304), "each box: x, y, w, h, confidence", 17, MUTED)
    text(draw, (x, 332), f"{boxes} × {values} + {classes} = {total} per cell", 18)
    text(draw, (x, 360), f"{cells} × {cells} × {total} = {cells * cells * total} numbers in total", 18)
    image.save(OUT / "01-yolov1-2.png")


def yolov1_collision():
    side, cells = 448, 7
    cell = side // cells
    cases = [
        ("Same cell", [((200, 210), (130, 170)), ((215, 222), (190, 110))]),
        ("Different cells", [((250, 210), (130, 170)), ((262, 214), (190, 110))]),
    ]
    image, draw = sheet("YOLOv1: do two nearby centres share a cell?",
                        f"7 × 7 grid on a 448 px input (cell = {cell} px). One cell has one class set and two box slots.", 450)
    size = 224
    scale = size / side
    for index, (label, objects) in enumerate(cases):
        left, top = 60 + index * 435, 96
        draw.rectangle((left, top, left + size, top + size), fill="#e5eef8")
        owners = [(int(c[0] // cell), int(c[1] // cell)) for c, _ in objects]
        for col, row in set(owners):
            draw.rectangle((left + col * size // cells, top + row * size // cells,
                            left + (col + 1) * size // cells, top + (row + 1) * size // cells),
                           fill="#f6c9c2" if len(set(owners)) == 1 else GREEN_FILL)
        grid(draw, left, top, size, cells)
        for i in range(cells):
            text(draw, (left + (i + 0.5) * size / cells, top - 11), str(i), 15, MUTED, anchor="mm")
            text(draw, (left - 12, top + (i + 0.5) * size / cells), str(i), 15, MUTED, anchor="mm")
        for (centre, (w, h)), color in zip(objects, (RED, BLUE)):
            x1, y1 = centre[0] - w / 2, centre[1] - h / 2
            draw.rectangle((left + x1 * scale, top + y1 * scale, left + (x1 + w) * scale, top + (y1 + h) * scale),
                           outline=color, width=2)
            draw.ellipse((left + centre[0] * scale - 4, top + centre[1] * scale - 4,
                          left + centre[0] * scale + 4, top + centre[1] * scale + 4), fill=color)
        tx = left + size + 16
        text(draw, (tx, top), label, 19, RED if len(set(owners)) == 1 else ACCENT)
        for k, ((centre, _), owner, color, name) in enumerate(zip(objects, owners, (RED, BLUE), "AB")):
            text(draw, (tx, top + 36 + k * 62), f"{name}: ({centre[0]}, {centre[1]})", 16, color)
            text(draw, (tx, top + 58 + k * 62), f"→ cell ({owner[0]}, {owner[1]})", 16, color)
        (a, _), (b, _) = objects
        distance = ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
        text(draw, (tx, top + 166), "centre distance", 15, MUTED)
        text(draw, (tx, top + 186), f"{distance:.1f} px", 16, MUTED)
    text(draw, (60, 344), "cell (column, row) = (floor(x / 64), floor(y / 64))", 17)
    text(draw, (60, 370), "The right pair is closer together, yet a cell border separates the centres.", 17)
    image.save(OUT / "01-yolov1-3.png")


# --------------------------------------------------------------------------- YOLOv2

def kmeans_shapes():
    rng = np.random.default_rng(7)
    groups = [((150, 60), (24, 11)), ((55, 150), (11, 26)), ((90, 90), (20, 20))]
    shapes = np.concatenate([
        np.column_stack((rng.normal(mw, sw, 20), rng.normal(mh, sh, 20))) for (mw, mh), (sw, sh) in groups
    ]).clip(15, 230)
    anchors = shapes[rng.choice(len(shapes), 3, replace=False)].copy()
    for _ in range(50):
        distance = np.array([[1 - center_iou(s, a) for a in anchors] for s in shapes])
        labels = distance.argmin(axis=1)
        updated = np.array([shapes[labels == k].mean(axis=0) if np.any(labels == k) else anchors[k]
                            for k in range(3)])
        if np.allclose(updated, anchors):
            break
        anchors = updated
    order = np.argsort(-anchors[:, 0] / anchors[:, 1])
    remap = np.empty(3, dtype=int)
    remap[order] = np.arange(3)
    labels, anchors = remap[labels], anchors[order]
    mean_iou = float(np.mean([center_iou(s, anchors[k]) for s, k in zip(shapes, labels)]))
    return shapes, labels, anchors, mean_iou


def yolov2_clusters():
    shapes, labels, anchors, mean_iou = kmeans_shapes()
    colors = (BLUE, ACCENT, RED)
    image, draw = sheet("YOLOv2: clustering box shapes into anchors",
                        f"Synthetic box shapes ({len(shapes)} boxes); k-means with distance 1 {MINUS} IoU, k = 3.", 450)
    left, bottom, size, limit = 80, 352, 270, 240
    scale = size / limit
    draw.rectangle((left, bottom - size, left + size, bottom), fill="white", outline=LINE)
    for tick in range(0, limit + 1, 60):
        draw.line((left + tick * scale, bottom, left + tick * scale, bottom + 5), fill=MUTED, width=2)
        text(draw, (left + tick * scale, bottom + 8), str(tick), 15, MUTED, anchor="mt")
        draw.line((left - 5, bottom - tick * scale, left, bottom - tick * scale), fill=MUTED, width=2)
        text(draw, (left - 9, bottom - tick * scale), str(tick), 15, MUTED, anchor="rm")
    text(draw, (left + size + 12, bottom - 8), "width (px)", 15, MUTED, anchor="lm")
    text(draw, (left + 8, bottom - size + 8), "height (px)", 15, MUTED)
    for (w, h), k in zip(shapes, labels):
        x, y = left + w * scale, bottom - h * scale
        draw.ellipse((x - 4, y - 4, x + 4, y + 4), fill=colors[k])
    for (w, h), color in zip(anchors, colors):
        x, y = left + w * scale, bottom - h * scale
        draw.line((x - 9, y - 9, x + 9, y + 9), fill=INK, width=4)
        draw.line((x - 9, y + 9, x + 9, y - 9), fill=INK, width=4)
    text(draw, (left + size - 8, bottom - size + 8), "× = cluster centre", 15, INK, anchor="ra")

    cx, cy = 640, 208
    text(draw, (cx, 78), "The three anchors, drawn with a shared centre", 17, anchor="mt")
    for (w, h), color in zip(anchors, colors):
        draw.rectangle((cx - w * scale / 2, cy - h * scale / 2, cx + w * scale / 2, cy + h * scale / 2),
                       outline=color, width=3)
    for k, ((w, h), color) in enumerate(zip(anchors, colors)):
        text(draw, (490, 318 + k * 23), f"anchor {k + 1}:  {w:.0f} × {h:.0f} px", 16, color)
    text(draw, (700, 318), "mean IoU of a box", 15, MUTED)
    text(draw, (700, 339), "to its anchor:", 15, MUTED)
    text(draw, (700, 361), f"{mean_iou:.2f}", 18, INK)
    image.save(OUT / "02-yolov2-2.png")


def yolov2_match():
    box, anchor = (80, 40), (64, 64)
    inter = min(box[0], anchor[0]) * min(box[1], anchor[1])
    union = box[0] * box[1] + anchor[0] * anchor[1] - inter
    value = inter / union
    assert abs(value - center_iou(box, anchor)) < 1e-12
    image, draw = sheet("YOLOv2: centre-aligned IoU picks the anchor",
                        f"Both shapes share one centre, so only width and height matter. Distance = 1 {MINUS} IoU.", 440)
    scale, cx, cy = 2.3, 150, 168
    iw, ih = min(box[0], anchor[0]) * scale, min(box[1], anchor[1]) * scale
    draw.rectangle((cx - iw / 2, cy - ih / 2, cx + iw / 2, cy + ih / 2), fill=GREEN_FILL)
    draw.rectangle((cx - anchor[0] * scale / 2, cy - anchor[1] * scale / 2,
                    cx + anchor[0] * scale / 2, cy + anchor[1] * scale / 2), outline=BLUE, width=3)
    draw.rectangle((cx - box[0] * scale / 2, cy - box[1] * scale / 2,
                    cx + box[0] * scale / 2, cy + box[1] * scale / 2), outline=RED, width=3)
    draw.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), fill=INK)
    text(draw, (262, 100), f"box {box[0]} × {box[1]}", 16, RED)
    text(draw, (262, 124), f"anchor {anchor[0]} × {anchor[1]}", 16, BLUE)
    draw.rectangle((262, 152, 278, 168), fill=GREEN_FILL, outline=SOFT)
    text(draw, (286, 150), "intersection", 16, MUTED)
    rows = [
        f"intersection = min({box[0]}, {anchor[0]}) × min({box[1]}, {anchor[1]}) = {inter}",
        f"union = {box[0] * box[1]} + {anchor[0] * anchor[1]} {MINUS} {inter} = {union}",
        f"IoU = {inter} / {union} = {value:.3f}",
        f"distance = 1 {MINUS} IoU = {1 - value:.3f}",
    ]
    for k, row in enumerate(rows):
        text(draw, (35, 262 + k * 27), row, 17, ACCENT if k == 2 else INK)

    boxes = [("wide 80 × 40", (80, 40)), ("tall 30 × 90", (30, 90)), ("square 50 × 50", (50, 50))]
    anchors = [("96 × 48", (96, 48)), ("48 × 96", (48, 96)), ("64 × 64", (64, 64))]
    left, top, label_w, col_w, row_h = 470, 112, 150, 82, 46
    text(draw, (left + label_w + col_w * 1.5, 82), "anchor (w × h)", 16, MUTED, anchor="mm")
    text(draw, (left, top + row_h / 2), "box", 16, MUTED, anchor="lm")
    for j, (name, _) in enumerate(anchors):
        text(draw, (left + label_w + (j + 0.5) * col_w, top + row_h / 2), name, 16, BLUE, anchor="mm")
    for i, (name, shape) in enumerate(boxes):
        y = top + (i + 1) * row_h
        text(draw, (left, y + row_h / 2), name, 16, RED, anchor="lm")
        scores = [center_iou(shape, a) for _, a in anchors]
        for j, score in enumerate(scores):
            x = left + label_w + j * col_w
            best = j == int(np.argmax(scores))
            draw.rectangle((x, y, x + col_w, y + row_h), fill=GREEN_FILL if best else "white", outline=LINE)
            text(draw, (x + col_w / 2, y + row_h / 2), f"{score:.3f}", 17, INK, anchor="mm")
    text(draw, (left, top + 4 * row_h + 18), "Green = highest IoU: the anchor chosen for that box.", 16, MUTED)
    text(draw, (left, top + 4 * row_h + 42), "Table entries are IoU with a shared centre.", 16, MUTED)
    image.save(OUT / "02-yolov2-3.png")


# --------------------------------------------------------------------------- YOLOv3

def yolov3_grids():
    side, obj = 416, (96, 128)               # 32 px object from 96 to 128 px on both axes
    image, draw = sheet("YOLOv3: three grids over one 416 × 416 input",
                        "Green square: the same 32 px object. Drawn to scale.", 460)
    size = 250
    for index, stride in enumerate((8, 16, 32)):
        cells = side // stride
        left, top = 35 + index * 290, 108
        draw.rectangle((left, top, left + size, top + size), fill="white")
        x1, x2 = left + obj[0] / side * size, left + obj[1] / side * size
        y1, y2 = top + obj[0] / side * size, top + obj[1] / side * size
        draw.rectangle((x1, y1, x2, y2), fill="#7fcdb8")
        grid(draw, left, top, size, cells, color="#b9c7d8")
        draw.rectangle((left, top, left + size, top + size), outline=INK, width=2)
        draw.rectangle((x1, y1, x2, y2), outline=ACCENT, width=2)
        text(draw, (left, 78), f"stride {stride}:  {side} / {stride} = {cells}", 18)
        covered = (obj[1] - obj[0]) // stride
        text(draw, (left, top + size + 8), f"{cells} × {cells} = {cells * cells} cells", 16, MUTED)
        text(draw, (left, top + size + 30), f"32 px object spans {covered} × {covered}", 16, ACCENT)
    image.save(OUT / "03-yolov3-2.png")


def yolov3_cover():
    objects = [(12, 96), (32, 96), (160, 224)]   # (object size, crop size) in input pixels
    strides = (8, 16, 32)
    image, draw = sheet("YOLOv3: how many cells does an object span?",
                        "cells wide = object size / stride. Each column is a crop at its own zoom.", 472)
    panel, pitch = 88, 98
    for c, (size, crop) in enumerate(objects):
        x = 150 + c * 250
        text(draw, (x, 72), f"{size} px object", 18)
        text(draw, (x, 96), f"crop: {crop} × {crop} px", 15, MUTED)
    for r, stride in enumerate(strides):
        y = 124 + r * pitch
        text(draw, (35, y + panel / 2 - 12), f"stride {stride}", 18, anchor="lm")
        text(draw, (35, y + panel / 2 + 12), f"{stride} px cells", 15, MUTED, anchor="lm")
        for c, (size, crop) in enumerate(objects):
            x = 150 + c * 250
            scale = panel / crop
            draw.rectangle((x, y, x + panel, y + panel), fill="white")
            draw.rectangle((x + 32 * scale, y + 32 * scale, x + (32 + size) * scale, y + (32 + size) * scale),
                           fill="#7fcdb8")
            for k in range(crop // stride + 1):
                offset = round(k * stride * scale)
                draw.line((x + offset, y, x + offset, y + panel), fill="#aebccd")
                draw.line((x, y + offset, x + panel, y + offset), fill="#aebccd")
            draw.rectangle((x + 32 * scale, y + 32 * scale, x + (32 + size) * scale, y + (32 + size) * scale),
                           outline=ACCENT, width=2)
            draw.rectangle((x, y, x + panel, y + panel), outline=INK)
            wide = size / stride
            text(draw, (x + panel + 12, y + panel / 2 - 22), f"{size} / {stride}", 15, MUTED)
            text(draw, (x + panel + 12, y + panel / 2 - 2), f"= {short(wide)} cells", 17, ACCENT)
    image.save(OUT / "03-yolov3-3.png")


# --------------------------------------------------------------------------- YOLOv4

def max_pool_same(values, kernel):
    pad = kernel // 2
    padded = np.pad(values, pad, constant_values=-np.inf)
    out = np.empty_like(values)
    for i in range(values.shape[0]):
        for j in range(values.shape[1]):
            out[i, j] = padded[i:i + kernel, j:j + kernel].max()
    return out


def yolov4_spp():
    n = 13
    yy, xx = np.mgrid[:n, :n]
    rng = np.random.default_rng(3)
    feature = (np.exp(-((xx - 3) ** 2 + (yy - 4) ** 2) / 3.0)
               + 0.7 * np.exp(-((xx - 10) ** 2 + (yy - 9) ** 2) / 2.0)
               + 0.05 * rng.random((n, n)))
    feature /= feature.max()
    kernels = (1, 5, 9, 13)                  # SPP kernel sizes of the YOLOv4 paper
    maps = [feature if k == 1 else max_pool_same(feature, k) for k in kernels]
    assert all(m.shape == (n, n) for m in maps)
    image, draw = sheet("YOLOv4 SPP: max pooling over wider and wider windows",
                        f"Stride 1, padding k // 2: each map stays {n} × {n}. Concatenated: C → 4C channels.", 410)
    cell, focus = 14, 6
    low, high = np.array([255, 255, 255]), np.array([11, 100, 87])
    for index, (kernel, values) in enumerate(zip(kernels, maps)):
        left, top = 35 + index * 216, 112
        label = "input map (k = 1)" if kernel == 1 else f"max pool {kernel} × {kernel}"
        text(draw, (left, 80), label, 17)
        for i in range(n):
            for j in range(n):
                color = tuple(int(v) for v in low + (high - low) * values[i, j])
                draw.rectangle((left + j * cell, top + i * cell, left + (j + 1) * cell, top + (i + 1) * cell),
                               fill=color, outline="#d6dee8")
        half = kernel // 2
        draw.rectangle((left + (focus - half) * cell, top + (focus - half) * cell,
                        left + (focus + half + 1) * cell, top + (focus + half + 1) * cell), outline=RED, width=3)
        text(draw, (left, top + n * cell + 10),
             f"red: {kernel} × {kernel} window", 15, RED)
        text(draw, (left, top + n * cell + 32), f"max of input there: {values[focus, focus]:.2f}", 15, MUTED)
    image.save(OUT / "04-yolov4-2.png")


def yolov4_mosaic():
    source, out, scale = 256, 320, 0.75
    centre = (190, 140)
    small = int(source * scale)
    backgrounds = ("#f3d6cf", "#d3e6f6", "#f6ecc6", "#d3ecdf")
    colors = (RED, BLUE, "#b98a0a", ACCENT)
    boxes = [(40, 100, 160, 220), (120, 88, 232, 200), (60, 20, 200, 120), (152, 40, 252, 140)]
    offsets = [(centre[0] - small, centre[1] - small), (centre[0], centre[1] - small),
               (centre[0] - small, centre[1]), (centre[0], centre[1])]
    sources = []
    for background, color, box in zip(backgrounds, colors, boxes):
        tile = Image.new("RGB", (source, source), background)
        ImageDraw.Draw(tile).ellipse(box, fill=color)
        sources.append(tile)
    mosaic = Image.new("RGB", (out, out), "#ccd4df")
    for tile, (dx, dy), quadrant in zip(sources, offsets,
                                         [(0, 0, centre[0], centre[1]), (centre[0], 0, out, centre[1]),
                                          (0, centre[1], centre[0], out), (centre[0], centre[1], out, out)]):
        placed = tile.resize((small, small), Image.Resampling.BILINEAR)
        crop = (quadrant[0] - dx, quadrant[1] - dy, quadrant[2] - dx, quadrant[3] - dy)
        mosaic.paste(placed.crop(crop), quadrant[:2])
    moved, clipped, kept = [], [], []
    for box, (dx, dy) in zip(boxes, offsets):
        m = (box[0] * scale + dx, box[1] * scale + dy, box[2] * scale + dx, box[3] * scale + dy)
        c = (max(m[0], 0), max(m[1], 0), min(m[2], out), min(m[3], out))
        moved.append(m)
        clipped.append(c)
        kept.append((c[2] - c[0]) * (c[3] - c[1]) / ((m[2] - m[0]) * (m[3] - m[1])))

    image, draw = sheet("YOLOv4 Mosaic: move, scale and clip the boxes",
                        "Dashed: box after scale + shift. Solid: box after clipping to the new image.", 440)
    thumb = 84
    for index, tile in enumerate(sources):
        x, y = 35 + (index % 2) * (thumb + 8), 84 + (index // 2) * (thumb + 8)
        image.paste(tile.resize((thumb, thumb), Image.Resampling.BILINEAR), (x, y))
        b = [v * thumb / source for v in boxes[index]]
        draw.rectangle((x + b[0], y + b[1], x + b[2], y + b[3]), outline=INK, width=2)
    text(draw, (35, 270), "4 source images", 16, MUTED)
    text(draw, (35, 292), f"{source} × {source} px each", 16, MUTED)
    text(draw, (35, 322), f"scale × {scale}", 16)
    text(draw, (35, 344), f"shared corner at", 16)
    text(draw, (35, 366), f"({centre[0]}, {centre[1]})", 16)

    view, left, top = 0.9, 240, 84
    size = int(out * view)
    image.paste(mosaic.resize((size, size), Image.Resampling.BILINEAR), (left, top))
    draw.rectangle((left, top, left + size, top + size), outline=INK, width=2)
    for m, c in zip(moved, clipped):
        if m != c:
            dashed_box(draw, (left + m[0] * view, top + m[1] * view, left + m[2] * view, top + m[3] * view), INK)
        draw.rectangle((left + c[0] * view, top + c[1] * view, left + c[2] * view, top + c[3] * view),
                       outline=INK, width=3)
    text(draw, (left + size / 2, top + size + 6), f"new image: {out} × {out} px", 16, MUTED, anchor="mt")

    fmt = lambda b: "(" + ", ".join(short(v) for v in b) + ")"
    x = 600
    rows = [
        ("Top-right source box", BLUE, 17),
        (fmt(boxes[1]), INK, 16),
        (f"× {scale}, shift (+{offsets[1][0]}, {MINUS}{-offsets[1][1]})", MUTED, 16),
        ("→ " + fmt(moved[1]), INK, 16),
        (f"clip to 0 … {out}", MUTED, 16),
        ("→ " + fmt(clipped[1]), INK, 16),
        (f"kept area: {kept[1] * 100:.0f} %", ACCENT, 17),
        ("", INK, 16),
        ("Bottom-right source box", ACCENT, 17),
        ("→ " + fmt(clipped[3]), INK, 16),
        (f"kept area: {kept[3] * 100:.0f} %", ACCENT, 17),
    ]
    y = 84
    for value, color, font in rows:
        if value:
            text(draw, (x, y), value, font, color)
        y += 25 if value else 12
    image.save(OUT / "04-yolov4-3.png")


# --------------------------------------------------------------------------- YOLOv5

LAB_SIZE = (128, 64)                         # W, H of the chapter's lab image
LAB_BOX = (16, 8, 64, 40)                    # xyxy box of the chapter's lab


def yolov5_letterbox():
    (W, H), box, target = LAB_SIZE, LAB_BOX, 640
    ratio = min(target / W, target / H)
    new_w, new_h = round(W * ratio), round(H * ratio)
    pad_x, pad_y = (target - new_w) / 2, (target - new_h) / 2
    boxed = (box[0] * ratio + pad_x, box[1] * ratio + pad_y, box[2] * ratio + pad_x, box[3] * ratio + pad_y)
    restored = ((boxed[0] - pad_x) / ratio, (boxed[1] - pad_y) / ratio,
                (boxed[2] - pad_x) / ratio, (boxed[3] - pad_y) / ratio)
    assert np.allclose(restored, box)
    cy_original = (box[1] + box[3]) / (2 * H)
    cy_boxed = (boxed[1] + boxed[3]) / (2 * target)
    fmt = lambda b: "(" + ", ".join(short(v) for v in b) + ")"

    image, draw = sheet("YOLOv5: padding to a square input moves the box",
                        "The same box has different normalized values before and after padding.", 440)
    s = 1.5
    left, top = 35, 110
    text(draw, (left, 80), f"original {W} × {H}", 17)
    draw.rectangle((left, top, left + W * s, top + H * s), fill=BLUE_FILL, outline=INK)
    draw.rectangle((left + box[0] * s, top + box[1] * s, left + box[2] * s, top + box[3] * s), outline=RED, width=3)
    text(draw, (left, top + H * s + 10), "box " + fmt(box), 16, RED)
    text(draw, (left, top + H * s + 36), f"cy = {box[1] + box[3]} / (2 · {H})", 16)
    text(draw, (left, top + H * s + 60), f"    = {short(cy_original)}", 16, ACCENT)

    v = 0.4
    lx, ly = 262, 110
    side = target * v
    text(draw, (lx, 80), f"padded input {target} × {target}", 17)
    draw.rectangle((lx, ly, lx + side, ly + side), fill="#c3ccd8")
    draw.rectangle((lx + pad_x * v, ly + pad_y * v, lx + (pad_x + new_w) * v, ly + (pad_y + new_h) * v), fill=BLUE_FILL)
    draw.rectangle((lx, ly, lx + side, ly + side), outline=INK)
    draw.rectangle((lx + boxed[0] * v, ly + boxed[1] * v, lx + boxed[2] * v, ly + boxed[3] * v), outline=RED, width=3)
    text(draw, (lx + side / 2, ly + pad_y * v / 2), f"padding {short(pad_y)} px", 15, MUTED, anchor="mm")
    text(draw, (lx + side / 2, ly + side - pad_y * v / 2), f"padding {short(pad_y)} px", 15, MUTED, anchor="mm")
    arrow(draw, (left + W * s + 8, top + H * s / 2), (lx - 6, top + H * s / 2))

    x = 548
    rows = [
        (f"r = min({target}/{W}, {target}/{H}) = {short(ratio)}", INK),
        (f"resized: {new_w} × {new_h}", INK),
        (f"pad x = {short(pad_x)},  pad y = {short(pad_y)}", INK),
        ("box in the padded input:", MUTED),
        (fmt(boxed), RED),
        (f"cy = {short(boxed[1] + boxed[3])} / (2 · {target}) = {short(cy_boxed)}", ACCENT),
        ("back to the original:", MUTED),
        (f"x = (x′ {MINUS} {short(pad_x)}) / {short(ratio)}", INK),
        (f"y = (y′ {MINUS} {short(pad_y)}) / {short(ratio)}", INK),
        ("→ " + fmt(restored), RED),
    ]
    for k, (value, color) in enumerate(rows):
        text(draw, (x, 82 + k * 28), value, 16, color)
    image.save(OUT / "05-yolov5-2.png")


def yolov5_labels():
    (W, H), (x1, y1, x2, y2) = LAB_SIZE, LAB_BOX
    cx, cy, w, h = (x1 + x2) / (2 * W), (y1 + y2) / (2 * H), (x2 - x1) / W, (y2 - y1) / H
    back = ((cx - w / 2) * W, (cy - h / 2) * H, (cx + w / 2) * W, (cy + h / 2) * H)
    assert np.allclose(back, LAB_BOX)
    image, draw = sheet("YOLOv5 label: xyxy pixels → normalized cx, cy, w, h",
                        "Dividing by the image width and height puts all four label values in the range 0 to 1.", 440)
    s, left, top = 3.25, 45, 104
    draw.rectangle((left, top, left + W * s, top + H * s), fill=BLUE_FILL, outline=INK)
    draw.rectangle((left + x1 * s, top + y1 * s, left + x2 * s, top + y2 * s), fill="#f6d9d4", outline=RED, width=3)
    px, py = left + (x1 + x2) / 2 * s, top + (y1 + y2) / 2 * s
    draw.ellipse((px - 5, py - 5, px + 5, py + 5), fill=RED)
    text(draw, (px, py + 10), f"centre ({short((x1 + x2) / 2)}, {short((y1 + y2) / 2)})", 15, RED, anchor="mt")
    text(draw, (left + x1 * s, top + y1 * s - 5), f"({x1}, {y1})", 15, RED, anchor="lb")
    text(draw, (left + x2 * s + 6, top + y2 * s), f"({x2}, {y2})", 15, RED, anchor="lm")
    text(draw, (left, top - 6), "(0, 0)", 15, MUTED, anchor="lb")
    text(draw, (left + W * s, top - 6), f"W = {W}", 15, MUTED, anchor="rb")
    text(draw, (left + W * s - 6, top + H * s - 6), f"H = {H}", 15, MUTED, anchor="rb")

    x = 490
    text(draw, (x, 92), "xyxy → normalized", 17, MUTED)
    forward = [
        f"cx = ({x1} + {x2}) / (2 · {W}) = {short(cx)}",
        f"cy = ({y1} + {y2}) / (2 · {H}) = {short(cy)}",
        f"w  = ({x2} {MINUS} {x1}) / {W} = {short(w)}",
        f"h  = ({y2} {MINUS} {y1}) / {H} = {short(h)}",
    ]
    for k, row in enumerate(forward):
        text(draw, (x, 122 + k * 28), row, 17)
    text(draw, (x, 244), f"label: {short(cx)}  {short(cy)}  {short(w)}  {short(h)}", 17, ACCENT)
    text(draw, (x, 272), "(order: cx, cy, w, h)", 15, MUTED)

    text(draw, (45, 328), "normalized → xyxy", 17, MUTED)
    inverse = [
        f"x1 = (cx {MINUS} w/2) · W = {short(back[0])}",
        f"y1 = (cy {MINUS} h/2) · H = {short(back[1])}",
        f"x2 = (cx + w/2) · W = {short(back[2])}",
        f"y2 = (cy + h/2) · H = {short(back[3])}",
    ]
    text(draw, (230, 328), inverse[0], 16)
    text(draw, (540, 328), inverse[1], 16)
    text(draw, (230, 356), inverse[2], 16)
    text(draw, (540, 356), inverse[3], 16)
    image.save(OUT / "05-yolov5-3.png")


# --------------------------------------------------------------------------- YOLOv6

def yolov6_fold():
    weight, bias = np.array([0.5, -1.0, 2.0]), 0.1
    gamma, beta, mean, var, eps = 1.5, 0.2, 0.4, 0.25, 1e-5
    signal = np.array([0.2, -0.5, 1.0, 0.7, -1.2, 0.4, 0.9, -0.3])
    a = gamma / np.sqrt(var + eps)
    fused_w, fused_b = a * weight, a * (bias - mean) + beta
    conv = lambda x, w, b: np.array([x[i:i + len(w)] @ w for i in range(len(x) - len(w) + 1)]) + b
    separate = gamma * (conv(signal, weight, bias) - mean) / np.sqrt(var + eps) + beta
    fused = conv(signal, fused_w, fused_b)
    error = float(np.abs(separate - fused).max())
    assert error < 1e-12
    vector = lambda values, digits: "[" + ", ".join(num(v, digits) for v in values) + "]"

    image, draw = sheet("YOLOv6: folding BatchNorm into the convolution",
                        "Inference mode: μ and σ² are fixed, so Conv → BN is one affine map per channel.", 470)
    text(draw, (35, 78), f"Conv (1 channel, 3 taps):   W = {vector(weight, 1)}    b = {short(bias)}", 17)
    text(draw, (35, 106), f"BatchNorm:   γ = {short(gamma)}    β = {short(beta)}    μ = {short(mean)}    "
                          f"σ² = {short(var)}    ε = 1e{MINUS}5", 17)
    draw.rounded_rectangle((35, 138, 865, 232), 10, fill="white", outline=SOFT, width=2)
    text(draw, (52, 148), f"a = γ / sqrt(σ² + ε) = {num(a)}", 17, ACCENT)
    text(draw, (52, 175), f"fused weight = aW = {vector(fused_w, 4)}", 17)
    text(draw, (52, 202), f"fused bias = a(b {MINUS} μ) + β = {num(fused_b)}", 17)

    text(draw, (35, 246), f"input x = {vector(signal, 1)}", 16, MUTED)
    left, top, label_w, col_w, row_h = 35, 276, 170, 110, 34
    rows = [("output position", [str(i) for i in range(len(fused))], MUTED),
            ("Conv, then BN", [num(v) for v in separate], INK),
            ("fused Conv only", [num(v) for v in fused], ACCENT)]
    for r, (label, values, color) in enumerate(rows):
        y = top + r * row_h
        if r:
            draw.rectangle((left + label_w, y, left + label_w + col_w * len(values), y + row_h), fill="white", outline=LINE)
        text(draw, (left, y + row_h / 2), label, 16, color, anchor="lm")
        for c, value in enumerate(values):
            if r:
                draw.line((left + label_w + c * col_w, y, left + label_w + c * col_w, y + row_h), fill=LINE)
            text(draw, (left + label_w + (c + 0.5) * col_w, y + row_h / 2), value, 16, color, anchor="mm")
    text(draw, (35, top + 3 * row_h + 8), f"max |difference| = {error:.1e}".replace("-", MINUS)
         + "  (floating-point rounding only)", 16, MUTED)
    image.save(OUT / "06-yolov6-2.png")


def conv2d_same(values, kernel):
    pad = kernel.shape[0] // 2
    padded = np.pad(values, pad)
    out = np.zeros_like(values, dtype=float)
    for i in range(values.shape[0]):
        for j in range(values.shape[1]):
            out[i, j] = (padded[i:i + kernel.shape[0], j:j + kernel.shape[1]] * kernel).sum()
    return out


def yolov6_branches():
    k3 = np.array([[0.2, -0.1, 0.0], [0.5, 0.3, -0.4], [0.1, 0.0, 0.2]])
    k1 = np.array([[0.6]])
    padded = np.zeros((3, 3))
    padded[1, 1] = k1[0, 0]
    identity = np.zeros((3, 3))
    identity[1, 1] = 1.0
    merged = k3 + padded + identity
    x = np.random.default_rng(5).normal(size=(6, 6))
    branches = conv2d_same(x, k3) + conv2d_same(x, k1) + x
    error = float(np.abs(branches - conv2d_same(x, merged)).max())
    assert error < 1e-12

    image, draw = sheet("YOLOv6: three training branches become one 3 × 3 kernel",
                        "One channel, stride 1, BatchNorm already folded into each branch (previous figure).", 404)
    cell = 52
    kernels = [("3 × 3 branch", k3, None), ("1 × 1 branch, padded", padded, BLUE_FILL),
               ("identity branch", identity, "#fbeec4"), ("merged 3 × 3", merged, GREEN_FILL)]
    for index, (label, kernel, fill) in enumerate(kernels):
        left, top = 40 + index * 216, 118
        text(draw, (left + cell * 1.5, 92), label, 17, ACCENT if index == 3 else INK, anchor="mm")
        for i in range(3):
            for j in range(3):
                centre = (i, j) == (1, 1)
                color = fill if fill and (centre or index == 3) else "white"
                draw.rectangle((left + j * cell, top + i * cell, left + (j + 1) * cell, top + (i + 1) * cell),
                               fill=color, outline="#8497ad")
                text(draw, (left + (j + 0.5) * cell, top + (i + 0.5) * cell), short(round(kernel[i, j], 6)), 17,
                     INK if kernel[i, j] else "#9aa9bb", anchor="mm")
        draw.rectangle((left, top, left + 3 * cell, top + 3 * cell), outline=INK, width=2)
        if index < 3:
            text(draw, (left + 3 * cell + 30, top + 1.5 * cell), "+" if index < 2 else "=", 30, ACCENT, anchor="mm")
    text(draw, (40, 292), f"centre: {short(k3[1, 1])} + {short(k1[0, 0])} + 1 = {short(round(merged[1, 1], 6))}."
                          "  The other eight weights come from the 3 × 3 branch alone.", 17)
    text(draw, (40, 322), "Check on a random 6 × 6 input:  max |sum of branches " + MINUS + " merged conv| = "
         + f"{error:.1e}".replace("-", MINUS), 17, MUTED)
    image.save(OUT / "06-yolov6-3.png")


# --------------------------------------------------------------------------- YOLOv7

def node(draw, box, label, fill="white", outline=SOFT, color=INK, dash=False, sub=None):
    if dash:
        draw.rectangle(box, fill=fill)
        dashed_box(draw, box, outline)
    else:
        draw.rounded_rectangle(box, 9, fill=fill, outline=outline, width=2)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    if sub:
        text(draw, (cx, cy - 10), label, 16, color, anchor="mm")
        text(draw, (cx, cy + 11), sub, 15, color, anchor="mm")
    else:
        text(draw, (cx, cy), label, 16, color, anchor="mm")


def yolov7_paths():
    image, draw = sheet("YOLOv7: the training graph and the inference graph",
                        "The auxiliary head adds a second loss; inference reads the lead head only.", 452)
    xs = [(35, 125), (165, 325), (365, 525), (565, 705), (745, 865)]
    grey = "#9aa9bb"
    for panel, top in enumerate((104, 290)):
        training = panel == 0
        text(draw, (35, top - 28), "Training" if training else "Inference", 19, ACCENT)
        main = (top, top + 40)
        aux = (top + 58, top + 98)
        mid = (main[0] + main[1]) / 2
        aux_mid = (aux[0] + aux[1]) / 2
        labels = ["image", "shared layers", "later layers", "lead head", "lead loss" if training else "detections"]
        for (x1, x2), label in zip(xs, labels):
            last = label in ("lead loss", "detections")
            node(draw, (x1, main[0], x2, main[1]), label,
                 fill=("#f6d9d4" if training else GREEN_FILL) if last else "white",
                 outline=(RED if training else ACCENT) if last else SOFT)
        for (_, x2), (x1, _) in zip(xs, xs[1:]):
            arrow(draw, (x2 + 3, mid), (x1 - 5, mid), INK, 2, 7)
        branch_x = 345
        if training:
            draw.line((branch_x, mid, branch_x, aux_mid), fill=INK, width=2)
            arrow(draw, (branch_x, aux_mid), (xs[2][0] - 5, aux_mid), INK, 2, 7)
            node(draw, (xs[2][0], aux[0], xs[2][1], aux[1]), "auxiliary head")
            arrow(draw, (xs[2][1] + 3, aux_mid), (xs[3][0] - 5, aux_mid), INK, 2, 7)
            node(draw, (xs[3][0], aux[0], xs[3][1], aux[1]), "auxiliary loss", fill="#f6d9d4", outline=RED)
            text(draw, (xs[4][0] - 20, aux_mid - 11), "both losses train", 15, RED, anchor="lm")
            text(draw, (xs[4][0] - 20, aux_mid + 10), "the shared layers", 15, RED, anchor="lm")
            loss_x, shared_x, low = (xs[3][0] + xs[3][1]) / 2, (xs[1][0] + xs[1][1]) / 2, aux[1] + 14
            dashed(draw, (loss_x, aux[1] + 2), (loss_x, low), RED)
            dashed(draw, (loss_x, low), (shared_x, low), RED)
            dashed(draw, (shared_x, low), (shared_x, main[1] + 12), RED)
            arrow(draw, (shared_x, main[1] + 14), (shared_x, main[1] + 4), RED, 2, 7)
            text(draw, (shared_x + 14, low + 6), "gradient of the auxiliary loss", 15, RED)
        else:
            dashed(draw, (branch_x, mid), (branch_x, aux_mid), grey)
            dashed(draw, (branch_x, aux_mid), (xs[2][0] - 3, aux_mid), grey)
            node(draw, (xs[2][0], aux[0], xs[2][1], aux[1]), "auxiliary head", fill=BG, outline=grey, color=grey, dash=True)
            text(draw, (xs[2][1] + 18, aux_mid - 11), "training only: skipped at inference.", 15, MUTED, anchor="lm")
            text(draw, (xs[2][1] + 18, aux_mid + 10), "Confirm it in the exported graph.", 15, MUTED, anchor="lm")
    image.save(OUT / "07-yolov7-2.png")


def yolov7_cost():
    # A toy network (NOT YOLOv7's real layer sizes): multiply-adds = k² · C_in · C_out · H_out · W_out.
    layers = [
        ("shared", "3 × 3 conv, 3 → 16 ch, 64 × 64 out", 3, 3, 16, 64),
        ("shared", "3 × 3 conv, 16 → 32 ch, 32 × 32 out", 3, 16, 32, 32),
        ("lead", "3 × 3 conv, 32 → 64 ch, 16 × 16 out", 3, 32, 64, 16),
        ("lead", "1 × 1 lead head, 64 → 18 ch, 16 × 16 out", 1, 64, 18, 16),
        ("aux", "1 × 1 auxiliary head, 32 → 18 ch, 32 × 32 out", 1, 32, 18, 32),
    ]
    colors = {"shared": "#7fa6e8", "lead": "#5cbfa6", "aux": "#e8877b"}
    names = {"shared": "shared layers", "lead": "later layers + lead head", "aux": "auxiliary head"}
    cost = {key: 0 for key in colors}
    for group, _, k, cin, cout, size in layers:
        cost[group] += k * k * cin * cout * size * size
    training = sum(cost.values())
    inference = cost["shared"] + cost["lead"]
    million = lambda v: f"{v / 1e6:.2f} M"

    image, draw = sheet("YOLOv7: what is computed in training and at inference",
                        "Toy network for counting only, not YOLOv7's real layer sizes.", 450)
    text(draw, (35, 76), "multiply-adds of one conv = k² · C_in · C_out · H_out · W_out", 16, MUTED)
    for index, (group, label, k, cin, cout, size) in enumerate(layers):
        y = 106 + index * 25
        draw.rectangle((35, y + 3, 49, y + 17), fill=colors[group])
        text(draw, (58, y), label, 16)
        text(draw, (620, y), million(k * k * cin * cout * size * size), 16, MUTED, anchor="ra")
    scale = 600 / training
    for row, (label, groups, total) in enumerate([("training forward pass", ("shared", "lead", "aux"), training),
                                                  ("inference", ("shared", "lead"), inference)]):
        y = 262 + row * 68
        text(draw, (35, y - 4), label, 17)
        x = 35
        for group in groups:
            width = cost[group] * scale
            draw.rectangle((x, y + 20, x + width, y + 50), fill=colors[group], outline=INK)
            if width > 70:
                text(draw, (x + width / 2, y + 35), million(cost[group]), 15, INK, anchor="mm")
            x += width
        text(draw, (x + 12, y + 35), "total " + million(total), 17, ACCENT, anchor="lm")
    x = 655
    for index, group in enumerate(("shared", "lead", "aux")):
        y = 108 + index * 25
        draw.rectangle((x, y + 3, x + 14, y + 17), fill=colors[group])
        text(draw, (x + 22, y), names[group], 16)
    text(draw, (x, 190), f"auxiliary head: {million(cost['aux'])}", 16, RED)
    text(draw, (x, 213), "(training only)", 15, MUTED)
    image.save(OUT / "07-yolov7-3.png")


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    yolov1_cell()
    yolov1_collision()
    yolov2_clusters()
    yolov2_match()
    yolov3_grids()
    yolov3_cover()
    yolov4_spp()
    yolov4_mosaic()
    yolov5_letterbox()
    yolov5_labels()
    yolov6_fold()
    yolov6_branches()
    yolov7_paths()
    yolov7_cost()


if __name__ == "__main__":
    build()
