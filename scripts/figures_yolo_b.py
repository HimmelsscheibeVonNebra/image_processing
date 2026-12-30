"""Extra teaching figures for the YOLOv8 – YOLO26 chapters (two per chapter).

Every number drawn here is computed in this file from the chapter's own
example, so the figures and the text cannot drift apart.
"""
import math
from itertools import combinations

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from build_figures import ACCENT, INK, MUTED, OUT

BG = "#f3f6fa"
LINE = "#a4c6be"
GRID = "#c9d5e2"
SOFT = "#d5efe6"
BLUE = "#3c76df"
RED = "#c2412d"
YELLOW = "#edbf41"
GREY = "#9eafc3"
AREAS = ("#3c76df", "#37aa6e", "#edbf41", "#dc4837")


class Sheet:
    """A 900 px wide canvas in the course style that checks its own labels."""

    def __init__(self, name, title, note, height):
        self.name, self.height = name, height
        self.image = Image.new("RGB", (900, height), BG)
        self.draw = ImageDraw.Draw(self.image)
        self.boxes = []
        self.text((35, 28), title, 29)
        self.text((35, height - 42), note, 19, MUTED)

    def text(self, point, value, size=17, color=INK, anchor="la", back=None):
        font = ImageFont.truetype("DejaVuSans.ttf", size)
        box = self.draw.textbbox(point, value, font=font, anchor=anchor)
        if back:
            self.draw.rectangle((box[0] - 3, box[1] - 2, box[2] + 3, box[3] + 2), fill=back)
        self.draw.text(point, value, font=font, fill=color, anchor=anchor)
        self.boxes.append((box, value))
        return box

    def line(self, points, color=INK, width=2, dash=None):
        if not dash:
            self.draw.line(points, fill=color, width=width)
            return
        (x1, y1), (x2, y2) = points
        length = math.hypot(x2 - x1, y2 - y1)
        steps = int(length // dash)
        for i in range(0, steps + 1, 2):
            a, b = i * dash / length, min(1, (i + 1) * dash / length)
            self.draw.line((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a,
                            x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), fill=color, width=width)

    def arrow(self, start, end, color=ACCENT, width=3, dash=None, head=9):
        (x1, y1), (x2, y2) = start, end
        length = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / length, (y2 - y1) / length
        bx, by = x2 - ux * head, y2 - uy * head
        self.line((start, (bx, by)), color, width, dash)
        self.draw.polygon([(x2, y2), (bx - uy * head * .6, by + ux * head * .6),
                           (bx + uy * head * .6, by - ux * head * .6)], fill=color)

    def dashed_box(self, box, color, width=2, dash=6):
        x1, y1, x2, y2 = box
        for a, b in (((x1, y1), (x2, y1)), ((x2, y1), (x2, y2)), ((x2, y2), (x1, y2)), ((x1, y2), (x1, y1))):
            self.line((a, b), color, width, dash)

    def panel(self, box, fill="white"):
        self.draw.rounded_rectangle(box, 10, fill=fill, outline=LINE, width=2)

    def save(self):
        for box, value in self.boxes:
            if box[0] < 8 or box[1] < 4 or box[2] > 892 or box[3] > self.height - 4:
                print(f"[{self.name}] text leaves the canvas: {value!r} {box}")
        for (a, first), (b, second) in combinations(self.boxes, 2):
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                print(f"[{self.name}] text overlap: {first!r} / {second!r}")
        self.image.save(OUT / f"{self.name}.png")


def iou(first, second):
    """Same definition as examples/detection_lab.py (exclusive xyxy)."""
    ax1, ay1, ax2, ay2 = first
    bx1, by1, bx2, by2 = second
    inter = max(0, min(ax2, bx2) - max(ax1, bx1)) * max(0, min(ay2, by2) - max(ay1, by1))
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / union if union else 0.0


# ---------------------------------------------------------------- YOLOv8

POINT = (12, 20)
DIST = (3, 4, 6, 5)  # left, top, right, bottom — the chapter's lab numbers
STRIDE = 8  # example stride


def decode(point, dist):
    (x, y), (l, t, r, b) = point, dist
    return (x - l, y - t, x + r, y + b)


def v8_decode():
    s = Sheet("08-yolov8-2", "YOLOv8 / Decoding four distances into a box",
              "The point and its distances are in feature-map units until scaled.", 440)
    (x, y), (l, t, r, b) = POINT, DIST
    x1, y1, x2, y2 = box = decode(POINT, DIST)
    u, gx, gy, lo_x, hi_x, lo_y, hi_y = 20, 75, 80, 6, 21, 14, 27

    def X(v):
        return gx + (v - lo_x) * u

    def Y(v):
        return gy + (v - lo_y) * u

    d = s.draw
    d.rectangle((X(lo_x), Y(lo_y), X(hi_x), Y(hi_y)), fill="white")
    d.rectangle((X(x1), Y(y1), X(x2), Y(y2)), fill=SOFT)
    for v in range(lo_x, hi_x + 1):
        d.line((X(v), Y(lo_y), X(v), Y(hi_y)), fill=GRID)
    for v in range(lo_y, hi_y + 1):
        d.line((X(lo_x), Y(v), X(hi_x), Y(v)), fill=GRID)
    d.rectangle((X(x1), Y(y1), X(x2), Y(y2)), outline=ACCENT, width=3)
    for v in sorted({lo_x, x1, x, x2, hi_x}):
        s.text((X(v), Y(hi_y) + 6), str(v), 15, MUTED, "mt")
    for v in sorted({lo_y, y1, y, y2, hi_y}):
        s.text((X(lo_x) - 8, Y(v)), str(v), 15, MUTED, "rm")
    s.text((X(lo_x), Y(hi_y) + 30), "feature-map coordinates (x right, y down)", 15, MUTED)
    for end, label, pos, anchor in [
        ((x1, y), f"l = {l}", (X(x - l / 2), Y(y) - 7), "mb"),
        ((x2, y), f"r = {r}", (X(x + r / 2), Y(y) - 7), "mb"),
        ((x, y1), f"t = {t}", (X(x) + 8, Y(y - t / 2)), "lm"),
        ((x, y2), f"b = {b}", (X(x) + 8, Y(y + b / 2)), "lm"),
    ]:
        s.arrow((X(x), Y(y)), (X(end[0]), Y(end[1])), RED, 3)
        s.text(pos, label, 16, RED, anchor, back=SOFT)
    d.ellipse((X(x) - 7, Y(y) - 7, X(x) + 7, Y(y) + 7), fill=INK)
    s.text((X(x1), Y(y1) - 6), f"({x1}, {y1})", 15, INK, "lb", back="white")
    s.text((X(x2), Y(y2) + 6), f"({x2}, {y2})", 15, INK, "rt", back="white")

    image_box = tuple(v * STRIDE for v in box)
    lines = [
        (f"Point (x, y) = ({x}, {y})", INK),
        (f"Distances (l, t, r, b) = ({l}, {t}, {r}, {b})", INK),
        ("", INK),
        (f"x1 = x − l = {x} − {l} = {x1}", MUTED),
        (f"y1 = y − t = {y} − {t} = {y1}", MUTED),
        (f"x2 = x + r = {x} + {r} = {x2}", MUTED),
        (f"y2 = y + b = {y} + {b} = {y2}", MUTED),
        ("", INK),
        (f"Feature-map box  ({x1}, {y1}, {x2}, {y2})", ACCENT),
        (f"× stride {STRIDE} (example)", MUTED),
        ("Image box  ({}, {}, {}, {})".format(*image_box), ACCENT),
    ]
    yy = 84
    for value, color in lines:
        if value:
            s.text((430, yy), value, 18, color)
        yy += 28 if value else 12
    s.save()


def v8_branches():
    s = Sheet("08-yolov8-3", "YOLOv8 / Two predictions at one position",
              "Class scores are example values; the box uses the lab numbers.", 410)
    d = s.draw
    scores = [("class A", 0.86), ("class B", 0.09), ("class C", 0.03)]
    best = max(scores, key=lambda item: item[1])
    box = decode(POINT, DIST)

    cell, gx, gy = 26, 45, 150
    for i in range(6):
        d.line((gx + i * cell, gy, gx + i * cell, gy + 5 * cell), fill=GRID, width=2)
        d.line((gx, gy + i * cell, gx + 5 * cell, gy + i * cell), fill=GRID, width=2)
    cx, cy = gx + 2 * cell, gy + 3 * cell
    d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=INK)
    s.text((gx + 65, gy + 5 * cell + 10), "one feature position", 16, MUTED, "mt")

    s.panel((245, 78, 640, 205))
    s.text((262, 88), "Classification branch: a score per class", 16)
    for i, (label, value) in enumerate(scores):
        yy = 122 + i * 26
        s.text((262, yy), label, 15, MUTED)
        d.rectangle((340, yy + 2, 340 + round(value * 220), yy + 17), fill=BLUE if (label, value) == best else GREY)
        s.text((350 + round(value * 220), yy), f"{value:.2f}", 15, MUTED)
    s.panel((245, 222, 640, 352))
    s.text((262, 232), "Box branch: four distances", 16)
    for i, (label, value) in enumerate(zip("ltrb", DIST)):
        yy = 262 + i * 21
        s.text((262, yy - 2), label, 15, MUTED)
        d.rectangle((290, yy + 2, 290 + value * 30, yy + 15), fill=RED)
        s.text((300 + value * 30, yy - 2), str(value), 15, MUTED)
    s.arrow((cx + 14, cy - 10), (240, 145))
    s.arrow((cx + 14, cy + 10), (240, 285))

    u, bx, by = 13, 700, 142
    x1, y1, x2, y2 = box
    w, h = (x2 - x1) * u, (y2 - y1) * u
    d.rectangle((bx, by, bx + w, by + h), fill=SOFT, outline=ACCENT, width=3)
    px, py = bx + DIST[0] * u, by + DIST[1] * u
    d.ellipse((px - 6, py - 6, px + 6, py + 6), fill=INK)
    s.text((bx + w / 2, 88), "Combined detection", 16, INK, "mt")
    s.text((bx + w / 2, by - 8), f"{best[0]}  {best[1]:.2f}", 15, BLUE, "mb")
    s.text((bx + w / 2, by + h + 10), "box ({}, {}, {}, {})".format(*box), 15, ACCENT, "mt")
    s.arrow((645, 142), (692, 172))
    s.arrow((645, 287), (692, 232))
    s.save()


# ---------------------------------------------------------------- YOLOv9

def v9_ablation():
    s = Sheet("09-yolov9-2", "YOLOv9 / Reading an ablation one change at a time",
              "Training schedule and input size stay fixed in all four runs.", 445)
    d = s.draw
    cols, rows = (300, 600), (120, 250)
    w, h = 170, 80
    for i, label in enumerate(("PGI off", "PGI on")):
        s.text((cols[i] + w / 2, 98), label, 18, INK, "mm")
    for j, label in enumerate(("Baseline aggregation", "GELAN aggregation")):
        s.text((35, rows[j] + h / 2), label, 18, INK, "lm")
    run = 0
    for j in range(2):
        for i in range(2):
            run += 1
            d.rounded_rectangle((cols[i], rows[j], cols[i] + w, rows[j] + h), 10, fill="white", outline=LINE, width=2)
            s.text((cols[i] + w / 2, rows[j] + h / 2), f"Run {run}", 18, INK, "mm")
    for j in range(2):
        yy = rows[j] + h / 2
        s.arrow((cols[0] + w + 8, yy), (cols[1] - 8, yy))
        s.text(((cols[0] + w + cols[1]) / 2, yy - 10), "PGI only", 16, ACCENT, "mb")
    for i in range(2):
        xx = cols[i] + w / 2
        s.arrow((xx, rows[0] + h + 6), (xx, rows[1] - 6))
        s.text((xx - 12 if i == 0 else xx + 12, (rows[0] + h + rows[1]) / 2), "aggregation only", 16, ACCENT,
               "rm" if i == 0 else "lm")
    s.arrow((cols[0] + w + 6, rows[0] + h + 4), (cols[1] - 6, rows[1] - 4), RED, 3, dash=7)
    s.arrow((60, 352), (110, 352))
    s.text((122, 352), "one variable changes: the difference can be attributed to it", 16, INK, "lm")
    s.arrow((60, 380), (110, 380), RED, 3, dash=7)
    s.text((122, 380), "Run 1 to Run 4: two changes at once, their effects are mixed", 16, INK, "lm")
    s.save()


def v9_graphs():
    s = Sheet("09-yolov9-3", "YOLOv9 / Training graph and inference graph",
              "PGI adds a gradient path for training; GELAN is the aggregation design.", 432)
    d = s.draw
    for k, (left, title) in enumerate(((35, "Training graph"), (465, "Inference graph"))):
        training = k == 0
        s.panel((left, 72, left + 400, 292))
        s.text((left + 16, 82), title, 17)
        boxes = {
            "in": (left + 14, 122, left + 84, 172),
            "main": (left + 116, 122, left + 290, 172),
            "head": (left + 322, 122, left + 386, 172),
            "aux": (left + 116, 214, left + 290, 264),
        }
        for key in ("in", "main", "head"):
            d.rounded_rectangle(boxes[key], 8, fill=SOFT if key == "main" else "white", outline=ACCENT, width=2)
        s.text((left + 49, 147), "Input", 15, INK, "mm")
        s.text((left + 203, 137), "Main branch", 15, INK, "mm")
        s.text((left + 203, 157), "GELAN", 15, MUTED, "mm")
        s.text((left + 354, 147), "Head", 15, INK, "mm")
        s.arrow((left + 86, 147), (left + 114, 147))
        s.arrow((left + 292, 147), (left + 320, 147))
        s.text((left + 354, 180), "loss" if training else "boxes", 15, MUTED, "mt")
        if training:
            d.rounded_rectangle(boxes["aux"], 8, fill="#fbe9e5", outline=RED, width=2)
            s.text((left + 203, 229), "Auxiliary branch", 15, INK, "mm")
            s.text((left + 203, 249), "PGI", 15, MUTED, "mm")
            s.line(((left + 49, 174), (left + 49, 239)), RED, 3)
            s.arrow((left + 49, 239), (left + 114, 239), RED)
            s.arrow((left + 292, 239), (left + 320, 239), RED)
            s.text((left + 326, 239), "loss", 15, MUTED, "lm")
        else:
            s.dashed_box(boxes["aux"], GREY)
            s.text((left + 203, 229), "Auxiliary branch", 15, GREY, "mm")
            s.text((left + 203, 249), "not in this graph", 15, GREY, "mm")
    rows = [("Branch", "Training", "Inference"),
            ("Main branch (GELAN)", "present", "present"),
            ("Auxiliary branch (PGI)", "present", "absent")]
    for j, row in enumerate(rows):
        for xx, value in zip((35, 330, 530), row):
            color = MUTED if j == 0 else (RED if value == "absent" else INK)
            s.text((xx, 304 + j * 25), value, 16, color)
    s.save()


# ---------------------------------------------------------------- YOLOv10

def v10_assignment():
    cols, rows, cell, k = 7, 6, 44, 4
    truth = (1.6, 1.2, 5.2, 4.6)  # ground-truth box in cell units
    centre = ((truth[0] + truth[2]) / 2, (truth[1] + truth[3]) / 2)
    inside = [(i, j) for j in range(rows) for i in range(cols)
              if truth[0] < i + .5 < truth[2] and truth[1] < j + .5 < truth[3]]
    ranked = sorted(inside, key=lambda c: math.hypot(c[0] + .5 - centre[0], c[1] + .5 - centre[1]))
    s = Sheet("10-yolov10-2", "YOLOv10 / Two label assignments for one object",
              "Toy ranking by distance to the box centre; the paper defines its own score.", 455)
    d = s.draw
    for left, name, chosen in ((70, "One-to-many", ranked[:k]), (522, "One-to-one", ranked[:1])):
        top = 108
        count = len(chosen)
        s.text((left, 76), f"{name}: {count} positive position{'s' if count > 1 else ''}", 18)
        d.rectangle((left, top, left + cols * cell, top + rows * cell), fill="white")
        for i, j in chosen:
            d.rectangle((left + i * cell, top + j * cell, left + (i + 1) * cell, top + (j + 1) * cell), fill="#8fd6c0")
        for i in range(cols + 1):
            d.line((left + i * cell, top, left + i * cell, top + rows * cell), fill=GRID, width=2)
        for j in range(rows + 1):
            d.line((left, top + j * cell, left + cols * cell, top + j * cell), fill=GRID, width=2)
        for i, j in chosen:
            cx, cy = left + (i + .5) * cell, top + (j + .5) * cell
            d.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), fill=ACCENT)
        d.rectangle((left + truth[0] * cell, top + truth[1] * cell, left + truth[2] * cell, top + truth[3] * cell),
                    outline=BLUE, width=3)
    d.rectangle((70, 386, 92, 402), outline=BLUE, width=3)
    s.text((102, 394), "ground-truth box", 16, INK, "lm")
    d.rectangle((300, 386, 322, 402), fill="#8fd6c0")
    d.ellipse((305, 388, 317, 400), fill=ACCENT)
    s.text((332, 394), "grid position trained to predict this object", 16, INK, "lm")
    s.save()


def v10_nms():
    a, b = (10, 10, 30, 30), (12, 12, 32, 32)  # examples/detection_lab.py candidates
    score_a, score_b, threshold = 0.94, 0.83, 0.5
    value = iou(a, b)
    removed = value > threshold
    s = Sheet("10-yolov10-3", "YOLOv10 / NMS result and the one-to-one target",
              "One-to-one training aims at one box per object; verify it on real outputs.", 395)
    d = s.draw
    u = 5.5

    def rect(left, box):
        return (left + 37 + (box[0] - 5) * u, 87 + (box[1] - 5) * u, left + 37 + (box[2] - 5) * u, 87 + (box[3] - 5) * u)

    captions = [
        (f"Candidates: IoU = {value:.3f}", "same class, two boxes"),
        (f"NMS at {threshold}: B " + ("removed" if removed else "kept"), f"{value:.3f} > {threshold}, lower score goes"),
        ("One-to-one target: 1 box", "no duplicate left to remove"),
    ]
    for k, left in enumerate((35, 325, 615)):
        s.panel((left, 78, left + 250, 272))
        ra, rb = rect(left, a), rect(left, b)
        if k == 0:
            d.rectangle(rb, outline=BLUE, width=3)
            s.text((rb[2], rb[3] + 5), f"B  {score_b}", 15, BLUE, "rt")
        if k == 1 and removed:
            s.dashed_box(rb, GREY)
            s.text((rb[2], rb[3] + 5), "B  removed", 15, GREY, "rt")
        d.rectangle(ra, outline=ACCENT, width=3)
        s.text((ra[0], ra[1] - 5), f"A  {score_a}", 15, ACCENT, "lb")
        s.text((left, 282), captions[k][0], 16)
        s.text((left, 306), captions[k][1], 15, MUTED)
    s.save()


# ---------------------------------------------------------------- YOLO11

def mask_grid(s, left, top, cell, layers, bounds=None):
    """Draw boolean arrays as coloured cells; layers = [(array, colour), ...]."""
    d = s.draw
    h, w = layers[0][0].shape
    d.rectangle((left, top, left + w * cell, top + h * cell), fill="white")
    for array, color in layers:
        for y, x in zip(*np.nonzero(array)):
            d.rectangle((left + x * cell, top + y * cell, left + (x + 1) * cell, top + (y + 1) * cell), fill=color)
    for i in range(w + 1):
        d.line((left + i * cell, top, left + i * cell, top + h * cell), fill=GRID)
    for j in range(h + 1):
        d.line((left, top + j * cell, left + w * cell, top + j * cell), fill=GRID)
    if bounds:
        x1, y1, x2, y2 = bounds
        d.rectangle((left + x1 * cell, top + y1 * cell, left + x2 * cell, top + y2 * cell), outline=RED, width=3)


def bounds_of(mask):
    ys, xs = np.nonzero(mask)
    return (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)  # exclusive xyxy


def y11_iou():
    y, x = np.mgrid[:12, :12]
    inner = (x >= 1) & (x <= 10) & (y >= 1) & (y <= 10)
    truth = (np.abs(x + y - 11) <= 1) & inner
    pred = (np.abs(x - y) <= 1) & inner
    inter, union = int((truth & pred).sum()), int((truth | pred).sum())
    box_iou = iou(bounds_of(truth), bounds_of(pred))
    s = Sheet("11-yolo11-2", "YOLO11 / Box IoU and mask IoU for the same pair",
              "The two IoU values answer different questions about the same prediction.", 425)
    cell = 18
    panels = [
        (35, "Ground-truth mask", [(truth, BLUE)], bounds_of(truth)),
        (342, "Predicted mask", [(pred, YELLOW)], bounds_of(pred)),
        (649, "Overlap of the two masks", [(truth, "#c5d6f5"), (pred, "#f6e2a6"), (truth & pred, ACCENT)], bounds_of(truth)),
    ]
    for left, label, layers, bounds in panels:
        mask_grid(s, left, 78, cell, layers, bounds)
        s.text((left, 302), label, 16)
    s.text((35, 328), f"{int(truth.sum())} pixels", 15, MUTED)
    s.text((342, 328), f"{int(pred.sum())} pixels", 15, MUTED)
    s.text((649, 328), f"{inter} shared, {union} in the union", 15, MUTED)
    s.text((35, 354), f"Box IoU = {box_iou:.2f} (red boxes coincide)", 17, RED)
    s.text((480, 354), f"Mask IoU = {inter} / {union} = {inter / union:.2f}", 17, ACCENT)
    s.save()


def y11_area():
    y, x = np.mgrid[:12, :18]
    angle = math.radians(25)
    dx, dy = x + .5 - 9, y + .5 - 6
    along = dx * math.cos(angle) + dy * math.sin(angle)
    across = -dx * math.sin(angle) + dy * math.cos(angle)
    mask = (along / 7.2) ** 2 + (across / 2.4) ** 2 <= 1
    x1, y1, x2, y2 = bounds = bounds_of(mask)
    box_area, mask_area = (x2 - x1) * (y2 - y1), int(mask.sum())
    extra = box_area - mask_area
    s = Sheet("11-yolo11-3", "YOLO11 / Object area from a box and from a mask",
              "The box also counts the background pixels in its corners.", 420)
    mask_grid(s, 35, 82, 20, [(mask, "#37aa6e")], bounds)
    s.text((35, 330), "green: mask pixels    red: bounding box", 15, MUTED)
    d = s.draw
    full = 380
    s.text((440, 86), f"Box area = {x2 - x1} × {y2 - y1} = {box_area} pixels", 18)
    d.rectangle((440, 118, 440 + full, 140), outline=RED, width=3, fill="white")
    s.text((440, 162), f"Mask area = {mask_area} pixels", 18)
    d.rectangle((440, 194, 440 + round(full * mask_area / box_area), 216), fill="#37aa6e")
    s.text((440, 240), f"Mask / box = {mask_area} / {box_area} = {mask_area / box_area:.0%}", 18, ACCENT)
    s.text((440, 276), f"Using the box as the area adds {extra} pixels,", 17, MUTED)
    s.text((440, 300), f"{extra / mask_area:.0%} more than the mask.", 17, MUTED)
    s.save()


# ---------------------------------------------------------------- YOLOv12

TOKENS, AREA_COUNT = 64, 4  # the chapter's example


def v12_matrix():
    per_area = TOKENS // AREA_COUNT
    full, split = TOKENS * TOKENS, AREA_COUNT * per_area * per_area
    s = Sheet("12-yolov12-2", "YOLOv12 / Attention scores with and without areas",
              "This counts attention scores only, not the whole network's computation.", 432)
    d = s.draw
    side = int(math.isqrt(TOKENS))
    cell, top = 24, 104
    rows_per_area = side // AREA_COUNT
    for j in range(side):
        for i in range(side):
            d.rectangle((35 + i * cell, top + j * cell, 35 + (i + 1) * cell, top + (j + 1) * cell),
                        fill=AREAS[j // rows_per_area], outline="white")
    s.text((35, 74), f"{TOKENS} tokens in {AREA_COUNT} areas", 17)
    s.text((35, 306), f"{side} × {side} grid, {per_area} tokens per area", 15, MUTED)
    s.text((35, 328), "(one simple way to split)", 15, MUTED)

    token = np.arange(TOKENS)
    area = token // per_area  # row-major order keeps each area contiguous
    same = area[:, None] == area[None, :]
    assert same.sum() == split
    px = 3
    for left, name, keep, formula in (
        (330, "Full attention", np.ones_like(same), f"{TOKENS} × {TOKENS} = {full:,} scores"),
        (625, "Inside each area only", same, f"{AREA_COUNT} × ({per_area} × {per_area}) = {split:,} scores"),
    ):
        d.rectangle((left, top, left + TOKENS * px, top + TOKENS * px), fill="white", outline=GRID)
        if keep.all():
            d.rectangle((left, top, left + TOKENS * px, top + TOKENS * px), fill=MUTED)
        else:
            for a in range(AREA_COUNT):
                lo, hi = a * per_area * px, (a + 1) * per_area * px
                d.rectangle((left + lo, top + lo, left + hi, top + hi), fill=AREAS[a])
        d.rectangle((left, top, left + TOKENS * px, top + TOKENS * px), outline=INK)
        s.text((left, 74), name, 17)
        s.text((left, 306), formula, 16)
        s.text((left, 330), "rows and columns: tokens", 15, MUTED)
    s.text((35, 358), f"{split:,} / {full:,} = {split / full:.0%} of the score entries remain", 17, ACCENT)
    s.save()


def v12_tradeoff():
    s = Sheet("12-yolov12-3", "YOLOv12 / Area size, reach and score count",
              "Smaller areas need fewer scores, but each token compares with fewer tokens.", 400)
    d = s.draw
    full = TOKENS * TOKENS
    for row, areas in enumerate((1, 2, 4, 8)):
        per_area = TOKENS // areas
        scores = areas * per_area * per_area
        yy = 84 + row * 54
        chapter = areas in (1, AREA_COUNT)
        label = f"{areas} area{'s' if areas > 1 else ''} of {per_area} tokens"
        s.text((35, yy + 16), label, 17, INK if chapter else MUTED, "lm")
        length = round(470 * scores / full)
        d.rectangle((250, yy, 250 + length, yy + 32), fill=ACCENT if chapter else "#9fcfc4")
        value = f"{scores:,} scores, reach {per_area}"
        if length > 400:
            s.text((238 + length, yy + 16), value, 17, "white", "rm")
        else:
            s.text((262 + length, yy + 16), value, 17, INK if chapter else MUTED, "lm")
    s.text((35, 306), "scores = areas × (tokens per area)²     reach = tokens one token is compared with", 16, MUTED)
    s.text((35, 330), "Dark bars are the two cases in the chapter.", 16, MUTED)
    s.save()


# ---------------------------------------------------------------- YOLOv13

def vertex(s, x, y, label):
    s.draw.ellipse((x - 18, y - 18, x + 18, y + 18), fill=INK)
    s.text((x, y), label, 15, "white", "mm")


def v13_edges():
    names = ["v1", "v2", "v3", "v4"]
    pairs = list(combinations(range(len(names)), 2))
    assert len(pairs) == math.comb(len(names), 2)
    s = Sheet("13-yolov13-2", "YOLOv13 / Pairwise edges and one hyperedge",
              "An edge joins exactly two vertices; a hyperedge joins a set of them.", 420)
    d = s.draw
    offsets = [(105, 55), (295, 55), (295, 170), (105, 170)]
    for left, hyper in ((35, False), (465, True)):
        s.panel((left, 72, left + 400, 298))
        points = [(left + ox, 72 + oy) for ox, oy in offsets]
        if hyper:
            d.rounded_rectangle((left + 62, 84, left + 338, 286), 44, fill=SOFT, outline=ACCENT, width=3)
            s.text((left + 200, 185), "e1", 17, ACCENT, "mm")
        else:
            for a, b in pairs:
                s.line((points[a], points[b]), ACCENT, 3)
        for (px, py), name in zip(points, names):
            vertex(s, px, py, name)
    n = len(names)
    s.text((35, 308), "Pairwise graph: each edge holds 2 vertices", 16)
    s.text((35, 332), f"every pair of {n} vertices: C({n}, 2) = {len(pairs)} edges", 15, MUTED)
    s.text((465, 308), f"Hypergraph: one hyperedge holds all {n}", 16)
    s.text((465, 332), "e1 = {" + ", ".join(names) + "}", 15, MUTED)
    s.save()


def v13_incidence():
    vertices = ["v1", "v2", "v3", "v4", "v5"]
    graph = {"e1": {"v1", "v2"}, "e2": {"v2", "v3"}, "e3": {"v3", "v4"}, "e4": {"v4", "v5"}}
    hyper = {"E1": {"v1", "v2", "v3"}, "E2": {"v3", "v4", "v5"}}
    s = Sheet("13-yolov13-3", "YOLOv13 / Incidence tables: who belongs to which edge",
              "Columns show how a group is formed; rows show which groups reach a vertex.", 435)
    d = s.draw
    cw, ch, top = 46, 30, 132
    for left, title, edges in ((185, "Graph: every column has two 1s", graph),
                               (635, "Hypergraph: a column may have more", hyper)):
        s.text((left - 150, 76), title, 17)
        for c, (name, members) in enumerate(edges.items()):
            s.text((left + c * cw + cw / 2, top - 14), name, 15, ACCENT, "mm")
            for r, v in enumerate(vertices):
                on = v in members
                box = (left + c * cw, top + r * ch, left + (c + 1) * cw, top + (r + 1) * ch)
                d.rectangle(box, fill=SOFT if on else "white", outline=GRID, width=2)
                s.text((left + c * cw + cw / 2, top + r * ch + ch / 2), "1" if on else "0", 16,
                       INK if on else GREY, "mm")
            s.text((left + c * cw + cw / 2, top + 5 * ch + 16), str(len(members)), 16, RED, "mm")
        for r, v in enumerate(vertices):
            s.text((left - 14, top + r * ch + ch / 2), v, 15, INK, "rm")
        s.text((left - 14, top + 5 * ch + 16), "vertices in edge", 15, RED, "rm")
    shared = [v for v in vertices if sum(v in m for m in hyper.values()) > 1]
    first = sorted(hyper["E1"])
    s.text((35, 322), f"Column E1: {', '.join(first)} form one group of {len(first)}.", 16)
    s.text((35, 346), f"Row {shared[0]}: it belongs to {' and '.join(k for k, m in hyper.items() if shared[0] in m)},"
                      " so both groups pass information to it.", 16)
    s.save()


# ---------------------------------------------------------------- YOLO26

def y26_letterbox():
    src_w, src_h, size = 1280, 720, 640
    box = (400, 200, 720, 520)
    scale = min(size / src_w, size / src_h)
    new_w, new_h = round(src_w * scale), round(src_h * scale)
    pad_x, pad_y = (size - new_w) // 2, (size - new_h) // 2
    lb = (box[0] * scale + pad_x, box[1] * scale + pad_y, box[2] * scale + pad_x, box[3] * scale + pad_y)
    back = ((lb[0] - pad_x) / scale, (lb[1] - pad_y) / scale, (lb[2] - pad_x) / scale, (lb[3] - pad_y) / scale)
    assert back == box
    sx, sy = size / src_w, size / src_h
    st = (box[0] * sx, box[1] * sy, box[2] * sx, box[3] * sy)
    s = Sheet("14-yolo26-2", "YOLO26 / Letterbox, plain resize and box restore",
              "Restoring boxes must undo the same resize that prepared the input.", 468)
    d = s.draw
    u, top = 0.25, 84

    def fmt(values):
        return "(" + ", ".join(f"{v:.0f}" for v in values) + ")"

    def scene(left, width, height, offset, obj):
        d.rectangle((left + offset[0] * u, top + offset[1] * u, left + (offset[0] + width) * u, top + (offset[1] + height) * u),
                    fill="#dce8f8")
        r = tuple(v * u for v in obj)
        d.ellipse((left + r[0], top + r[1], left + r[2], top + r[3]), fill=YELLOW)
        d.rectangle((left + r[0], top + r[1], left + r[2], top + r[3]), outline=RED, width=3)

    scene(35, src_w, src_h, (0, 0), box)
    d.rectangle((35, top, 35 + src_w * u, top + src_h * u), outline=INK)
    d.rectangle((400, top, 400 + size * u, top + size * u), fill=GREY)
    scene(400, new_w, new_h, (pad_x, pad_y), lb)
    d.rectangle((400, top, 400 + size * u, top + size * u), outline=INK)
    scene(660, size, size, (0, 0), st)
    d.rectangle((660, top, 660 + size * u, top + size * u), outline=INK)

    yy = top + src_h * u + 12
    for left, lines in (
        (35, (f"Source frame {src_w} × {src_h}", f"box {fmt(box)}")),
        (400, (f"Letterbox to {size} × {size}", f"scale {scale:g}, pad ({pad_x}, {pad_y})", f"box {fmt(lb)}")),
        (660, (f"Plain resize to {size} × {size}", f"sx {sx:g}, sy {sy:.3f}", f"box {fmt(st)}")),
    ):
        for k, value in enumerate(lines):
            s.text((left, yy + k * 23), value, 16 if k == 0 else 15, INK if k == 0 else MUTED)
    s.text((35, 350), "Restore from the letterbox:  x = (x' − pad_x) / scale,  y = (y' − pad_y) / scale", 16)
    s.text((35, 374), f"({lb[0]:.0f} − {pad_x}) / {scale:g} = {back[0]:.0f},   ({lb[1]:.0f} − {pad_y}) / {scale:g} = {back[1]:.0f},   "
                      f"({lb[2]:.0f} − {pad_x}) / {scale:g} = {back[2]:.0f},   ({lb[3]:.0f} − {pad_y}) / {scale:g} = {back[3]:.0f}",
           16, ACCENT)
    s.text((35, 398), f"The plain resize needs different factors: x = x' / {sx:g},  y = y' / {sy:.3f}", 16, MUTED)
    s.save()


def y26_timing():
    s = Sheet("14-yolo26-3", "YOLO26 / What each timing span contains",
              "Segment widths are illustrative, not measurements.", 425)
    d = s.draw
    rows = [
        (112, "A. Export without post-processing",
         [(35, 215, "pre-process", "#dce8f8"), (215, 575, "model inference", SOFT),
          (575, 865, "post-process outside model", "#f6e2a6")],
         "model-only time: stops at raw outputs"),
        (232, "B. Export with post-processing inside",
         [(35, 215, "pre-process", "#dce8f8"), (215, 705, "model inference + post-process", SOFT),
          (705, 865, "restore boxes", "#f6e2a6")],
         "model-only time: already includes post-processing"),
    ]
    for top, title, segments, label in rows:
        s.text((35, top - 14), title, 17, INK, "lm")
        for x1, x2, name, color in segments:
            d.rectangle((x1, top, x2, top + 40), fill=color, outline="white", width=2)
            s.text(((x1 + x2) / 2, top + 20), name, 15, INK, "mm")
        x1, x2 = segments[1][0] + 2, segments[1][1] - 2
        d.line((x1, top + 46, x1, top + 54, x2, top + 54, x2, top + 46), fill=ACCENT, width=3)
        s.text(((x1 + x2) / 2, top + 60), label, 15, ACCENT, "mt")
    d.line((37, 330, 37, 338, 863, 338, 863, 330), fill=RED, width=3)
    s.text((450, 344), "end-to-end time: frame in, final boxes out (the span to compare between A and B)", 15, RED, "mt")
    s.save()


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    v8_decode()
    v8_branches()
    v9_ablation()
    v9_graphs()
    v10_assignment()
    v10_nms()
    y11_iou()
    y11_area()
    v12_matrix()
    v12_tradeoff()
    v13_edges()
    v13_incidence()
    y26_letterbox()
    y26_timing()


if __name__ == "__main__":
    build()
