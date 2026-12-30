"""Supplementary figures for the video and FFmpeg chapters (<name>-2.png, <name>-3.png).

Numbers marked "measured" were read with ffprobe (FFmpeg 6.1.1) from the files that
examples/ffmpeg_lab.sh and examples/ffmpeg_timing_lab.sh create.
"""
from fractions import Fraction

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from build_figures import ACCENT, INK, MUTED, OUT, text

BG = "#f3f6fa"
GREEN = "#d5efe6"
BLUE = "#dce8f8"
WARM = "#f8e6c8"
LINE = "#a7b9cf"
BORDER = "#a4c6be"
GREY = "#e3e8ef"
WIDTH = 900

# Measured: first packets of out/ffmpeg-timing/source.mp4 in read order (stream index, pts_time).
SOURCE_PACKETS = [(0, 0.0), (0, 0.25), (1, -0.021333), (0, 0.083333), (1, 0.0), (1, 0.021333),
                  (1, 0.042667), (1, 0.064), (0, 0.166667), (1, 0.085333), (1, 0.106667)]
# Measured: video packets of source.mp4 in read order as (pts, dts) in units of one frame (1/12 s),
# and the picture type of each displayed frame from frames.csv.
REORDER_PACKETS = [(0, -2), (3, -1), (1, 0), (2, 1), (6, 2), (4, 3), (5, 4)]
DISPLAY_TYPES = "IBBPBBP"
# Measured: `scale=80:60,fps=5` on input.mkv keeps these input frames (framemd5 comparison).
FPS_KEPT = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18]


def width_of(value, size):
    return ImageFont.truetype("DejaVuSans.ttf", size).getlength(value)


def sheet(title, note, height):
    assert width_of(note, 19) <= WIDTH - 60, (note, width_of(note, 19))
    assert width_of(title, 29) <= WIDTH - 60, title
    image = Image.new("RGB", (WIDTH, height), BG)
    draw = ImageDraw.Draw(image)
    text(draw, (35, 28), title, 29)
    text(draw, (35, height - 42), note, 19, MUTED)
    return image, draw


def box(draw, rect, lines, size=16, fill="white", outline=BORDER, color=INK, radius=8, width=2):
    draw.rounded_rectangle(rect, radius, fill=fill, outline=outline, width=width)
    if isinstance(lines, str):
        lines = [lines]
    cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
    step = size + 6
    for i, line in enumerate(lines):
        assert width_of(line, size) <= rect[2] - rect[0] - 6, (line, rect)
        text(draw, (cx, cy + (i - (len(lines) - 1) / 2) * step), line, size, color, anchor="mm")


def arrow(draw, points, color=ACCENT, width=3, head=9):
    draw.line(points, fill=color, width=width, joint="curve")
    (x0, y0), (x1, y1) = points[-2], points[-1]
    length = max(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5, 1)
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    bx, by = x1 - ux * head, y1 - uy * head
    draw.polygon([(x1 + ux, y1 + uy), (bx - uy * head * .6, by + ux * head * .6),
                  (bx + uy * head * .6, by - ux * head * .6)], fill=color)


def axis(draw, x0, scale, y, ticks, unit=" s", size=15):
    draw.line((x0 + scale * ticks[0], y, x0 + scale * ticks[-1], y), fill=LINE, width=2)
    for value in ticks:
        x = x0 + scale * value
        draw.line((x, y, x, y + 8), fill=MUTED, width=2)
        text(draw, (x, y + 12), f"{value:g}{unit}", size, MUTED, anchor="mt")


def dashed(draw, start, end, color=MUTED, dash=6, width=2):
    (x0, y0), (x1, y1) = start, end
    length = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5
    for i in range(0, int(length), dash * 2):
        a, b = i / length, min(i + dash, length) / length
        draw.line((x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, x0 + (x1 - x0) * b, y0 + (y1 - y0) * b),
                  fill=color, width=width)


def seconds(value):
    return f"{value:.3f}".replace("-", "\u2212")


# ---------------------------------------------------------------- video/01-frame-time

def frame_index_to_time():
    image, draw = sheet("Frame k starts at k \u00f7 FPS",
                        "Frame index 4 (the fifth frame) starts at 1 s at 4 FPS and at 0.5 s at 8 FPS.", 360)
    x0, scale = 150, 350
    for fps, top in ((4, 100), (8, 195)):
        text(draw, (35, top + 12), f"{fps} FPS", 20, anchor="lm")
        text(draw, (35, top + 36), f"{1 / fps:g} s each", 15, MUTED, anchor="lm")
        for k in range(2 * fps):
            left, right = x0 + scale * k / fps, x0 + scale * (k + 1) / fps
            chosen = k == 4
            draw.rectangle((left, top, right - 2, top + 45), fill=ACCENT if chosen else GREEN,
                           outline=ACCENT if chosen else BORDER, width=2)
            text(draw, ((left + right) / 2 - 1, top + 23), str(k), 16, "white" if chosen else INK, anchor="mm")
        start = Fraction(4, fps)
        x = x0 + scale * float(start)
        text(draw, (x, top - 8), f"k = 4:  4 \u00f7 {fps} = {float(start):g} s", 16, ACCENT, anchor="lb")
    axis(draw, x0, scale, 262, [0, .25, .5, .75, 1, 1.25, 1.5, 1.75, 2])
    image.save(OUT / "01-video-frame-time-2.png")


def short_event():
    begin, end = Fraction(55, 100), Fraction(70, 100)
    counts = {}
    for fps in (2, 8, 12):
        counts[fps] = sum(begin <= Fraction(k, fps) <= end for k in range(fps + 1))
    assert counts == {2: 0, 8: 1, 12: 2}
    image, draw = sheet("A short event between two samples",
                        "At 2 FPS no sample lands inside the 0.15 s event; at 8 and 12 FPS some do.", 370)
    x0, scale = 170, 660
    draw.rectangle((x0 + scale * float(begin), 92, x0 + scale * float(end), 272), fill=WARM)
    text(draw, (x0 + scale * float(begin + end) / 2, 84), "event: 0.55 s to 0.70 s", 16, anchor="mb")
    for row, fps in enumerate((2, 8, 12)):
        y = 122 + row * 58
        text(draw, (35, y - 10), f"{fps} FPS", 20, anchor="lm")
        text(draw, (35, y + 13), f"{counts[fps]} inside", 15, MUTED, anchor="lm")
        draw.line((x0, y, x0 + scale, y), fill=LINE, width=3)
        for k in range(fps + 1):
            x = x0 + scale * k / fps
            if begin <= Fraction(k, fps) <= end:
                draw.ellipse((x - 9, y - 9, x + 9, y + 9), fill=ACCENT)
            else:
                draw.ellipse((x - 6, y - 6, x + 6, y + 6), fill=BG, outline=MUTED, width=2)
    axis(draw, x0, scale, 272, [0, .25, .5, .75, 1])
    image.save(OUT / "01-video-frame-time-3.png")


# ---------------------------------------------------------------- video/02-streams

def copy_or_transcode():
    image, draw = sheet("Decode, copy, or re-encode",
                        "Stream copy skips the decoder and encoder. Changing the codec needs both.", 430)
    cols = [(35, 175), (215, 335), (375, 525), (565, 715), (755, 865)]
    rows = [
        ("Frames as PNG", "decode VP9", "encode PNG", ["frame-01.png", "pixels"]),
        ("Stream copy to a compatible container", None, None, ["copy.mkv", "VP9"]),
        ("Change the codec", "decode VP9", "encode H.264", ["clip.mp4", "H.264"]),
    ]
    for i, (caption, decode, encode, result) in enumerate(rows):
        top = 100 + i * 95
        mid = top + 27
        text(draw, (35, top - 12), caption, 16, MUTED, anchor="lm")
        box(draw, (cols[0][0], top, cols[0][1], top + 54), ["sample.webm", "VP9"], 15, fill=BLUE, outline=LINE)
        box(draw, (cols[1][0], top, cols[1][1], top + 54), "demux", 16)
        arrow(draw, [(cols[0][1] + 4, mid), (cols[1][0] - 4, mid)])
        if decode:
            box(draw, (cols[2][0], top, cols[2][1], top + 54), decode, 16)
            box(draw, (cols[3][0], top, cols[3][1], top + 54), encode, 16)
            arrow(draw, [(cols[1][1] + 4, mid), (cols[2][0] - 4, mid)])
            arrow(draw, [(cols[2][1] + 4, mid), (cols[3][0] - 4, mid)])
            arrow(draw, [(cols[3][1] + 4, mid), (cols[4][0] - 4, mid)])
            text(draw, ((cols[2][1] + cols[3][0]) / 2, top - 4), "pixels", 15, ACCENT, anchor="mb")
        else:
            arrow(draw, [(cols[1][1] + 4, mid), (cols[4][0] - 4, mid)])
            text(draw, ((cols[1][1] + cols[4][0]) / 2, mid - 10), "compressed VP9 packets, unchanged",
                 16, ACCENT, anchor="mb")
        box(draw, (cols[4][0], top, cols[4][1], top + 54), result, 15, fill=GREEN)
    image.save(OUT / "02-video-streams-2.png")


def interleaved_packets():
    image, draw = sheet("Packets of two streams share one file",
                        "Read order of source.mp4 from the timing example; numbers are PTS in seconds.", 410)
    x0, pitch = 190, 62
    lanes = {None: 190, 0: 92, 1: 288}
    text(draw, (35, 206), "file order", 17, anchor="lm")
    text(draw, (35, 228), "V video, A audio", 15, MUTED, anchor="lm")
    for stream, name, codec in ((0, "stream 0", "video / H.264"), (1, "stream 1", "audio / AAC")):
        text(draw, (35, lanes[stream] + 15), name, 17, anchor="lm")
        text(draw, (35, lanes[stream] + 37), codec, 15, MUTED, anchor="lm")
        draw.rounded_rectangle((x0 - 8, lanes[stream] - 6, x0 + pitch * len(SOURCE_PACKETS) + 2,
                                lanes[stream] + 58), 8, outline=LINE, width=2)
    for i, (stream, pts) in enumerate(SOURCE_PACKETS):
        left = x0 + pitch * i
        fill = GREEN if stream == 0 else BLUE
        for lane in (None, stream):
            top = lanes[lane]
            draw.rectangle((left, top, left + pitch - 6, top + 52), fill=fill, outline=BORDER if stream == 0 else LINE,
                           width=2)
            text(draw, (left + (pitch - 6) / 2, top + 16), "VA"[stream], 18, anchor="mm")
            text(draw, (left + (pitch - 6) / 2, top + 38), seconds(pts), 15, MUTED, anchor="mm")
        cx = left + (pitch - 6) / 2
        if stream == 0:
            arrow(draw, [(cx, 187), (cx, 153)], width=2, head=7)
        else:
            arrow(draw, [(cx, 245), (cx, 279)], color="#5f7fb5", width=2, head=7)
    image.save(OUT / "02-video-streams-3.png")


# ---------------------------------------------------------------- video/03-operations

def playback_rate():
    image, draw = sheet("The same two frames at two playback rates",
                        "Duration = number of frames \u00f7 output FPS.", 330)
    x0, scale = 170, 660
    for row, fps in enumerate((2, 4)):
        top = 92 + row * 78
        text(draw, (35, top + 14), f"{fps} FPS", 20, anchor="lm")
        text(draw, (35, top + 38), f"2 \u00f7 {fps} = {2 / fps:g} s", 15, MUTED, anchor="lm")
        draw.rectangle((x0, top, x0 + scale, top + 52), outline=LINE, width=2)
        for k, name in enumerate("AB"):
            left, right = x0 + scale * k / fps, x0 + scale * (k + 1) / fps
            draw.rectangle((left, top, right - 2, top + 52), fill=GREEN if k == 0 else BLUE, outline=ACCENT, width=2)
            text(draw, ((left + right) / 2, top + 26), f"frame {name}", 17, anchor="mm")
        if fps == 4:
            text(draw, (x0 + scale * .75, top + 26), "nothing left to show", 16, MUTED, anchor="mm")
    axis(draw, x0, scale, 232, [0, .25, .5, .75, 1])
    image.save(OUT / "03-video-operations-2.png")


def trim_to_zero():
    start, length, fps = Fraction(1, 2), 1, 2
    image, draw = sheet("A trimmed clip starts again at 0 s",
                        "Video and audio are cut from the same source range and shifted by the same amount.", 420)
    x0, scale = 170, 340
    sx = lambda t: x0 + scale * float(t)
    text(draw, (35, 100), "source", 20, anchor="lm")
    text(draw, (35, 124), "video", 15, MUTED, anchor="lm")
    text(draw, (35, 157), "audio", 15, MUTED, anchor="lm")
    for top, colour in ((108, GREEN), (142, BLUE)):
        draw.rectangle((sx(0), top, sx(2), top + 28), fill=GREY)
        draw.rectangle((sx(start), top, sx(start + length), top + 28), fill=colour, outline=ACCENT, width=2)
    for k in range(length * fps):
        x = sx(start + Fraction(k, fps))
        draw.ellipse((x - 7, 115, x + 7, 129), fill=ACCENT)
    text(draw, (sx(start + Fraction(length, 2)), 100), "-ss 0.5  -t 1", 16, ACCENT, anchor="mb")
    axis(draw, x0, scale, 176, [0, .5, 1, 1.5, 2])
    dashed(draw, (sx(start), 206), (sx(0), 262), ACCENT)
    dashed(draw, (sx(start + length), 206), (sx(length), 262), ACCENT)
    text(draw, (35, 262), "clip", 20, anchor="lm")
    text(draw, (35, 286), "video", 15, MUTED, anchor="lm")
    text(draw, (35, 319), "audio", 15, MUTED, anchor="lm")
    for k in range(length * fps):
        left, right = sx(Fraction(k, fps)), sx(Fraction(k + 1, fps))
        draw.rectangle((left, 270, right - 2, 298), fill=GREEN, outline=ACCENT, width=2)
        draw.ellipse((left + 8, 277, left + 22, 291), fill=ACCENT)
    draw.rectangle((sx(0), 304, sx(length) - 2, 332), fill=BLUE, outline=ACCENT, width=2)
    axis(draw, x0, scale, 338, [0, .5, 1])
    text(draw, (sx(length) + 40, 284), "clip time = source time \u2212 0.5 s", 17, anchor="lm")
    text(draw, (sx(length) + 40, 312), f"fps=2: {length * fps} frames, {length} s", 17, MUTED, anchor="lm")
    image.save(OUT / "03-video-operations-3.png")


# ---------------------------------------------------------------- ffmpeg/01-container

def two_time_bases():
    video, audio = Fraction(1, 1000), Fraction(1, 48000)
    marks = [(750, video, 110, -1), (24000, audio, 222, 1), (36000, audio, 222, -1)]
    assert 750 * video == 36000 * audio == Fraction(3, 4) and 24000 * audio == Fraction(1, 2)
    image, draw = sheet("Integer PTS values need their time base",
                        "24000 > 750 as integers, but 0.5 s comes before 0.75 s: compare in seconds.", 370)
    x0, scale = 220, 620
    for y, name, base in ((110, "video stream", video), (222, "audio stream", audio)):
        text(draw, (35, y - 11), name, 18, anchor="lm")
        text(draw, (35, y + 12), f"time_base = {base}", 15, MUTED, anchor="lm")
        draw.line((x0, y, x0 + scale, y), fill=LINE, width=3)
    dashed(draw, (x0 + scale * .75, 110), (x0 + scale * .75, 276), ACCENT)
    for pts, base, y, side in marks:
        x = x0 + scale * float(pts * base)
        draw.ellipse((x - 8, y - 8, x + 8, y + 8), fill=ACCENT)
        label = f"PTS {pts} \u00d7 {base} = {float(pts * base):g} s"
        if side < 0:
            text(draw, (x - 14, y - 12), label, 16, anchor="rb")
        else:
            text(draw, (x, y + 16), label, 16, anchor="mt")
    axis(draw, x0, scale, 276, [0, .25, .5, .75, 1])
    image.save(OUT / "01-container-2.png")


def packet_times():
    base = Fraction(1, 1000)
    image, draw = sheet("Packet PTS \u00d7 time_base = seconds",
                        "input.mkv from ffmpeg_lab.sh: 10 fps for 2 s. In this file every packet has DTS = PTS.", 350)
    x0, scale = 60, 390
    chosen = {3: 116, 7: 152, 19: 116}
    text(draw, (35, 80), "20 video packets, time_base = 1/1000", 17, MUTED, anchor="lm")
    for k in range(20):
        pts = k * 100
        left = x0 + scale * float(pts * base)
        draw.rectangle((left, 205, left + 37, 245), fill=ACCENT if k in chosen else GREEN,
                       outline=ACCENT if k in chosen else BORDER, width=2)
        if k in chosen:
            label = f"PTS {pts} \u00d7 {base} = {float(pts * base):g} s"
            half = width_of(label, 16) / 2
            cx = min(max(left, 35 + half), WIDTH - 35 - half)
            text(draw, (cx, chosen[k]), label, 16, anchor="mm")
            draw.line((left, chosen[k] + 14, left, 205), fill=ACCENT, width=2)
    text(draw, (x0, 198), "PTS 0", 15, MUTED, anchor="lb")
    axis(draw, x0, scale, 258, [0, .5, 1, 1.5, 2])
    image.save(OUT / "01-container-3.png")


# ---------------------------------------------------------------- ffmpeg/02-decode

def decode_loop():
    image, draw = sheet("The send / receive loop in decode_frames.c",
                        "EAGAIN asks for more input; AVERROR_EOF after the NULL packet ends the loop.", 480)
    read, send, recv = (35, 125, 225, 185), (315, 125, 545, 185), (635, 125, 865, 185)
    use = (635, 228, 865, 284)
    drain, recv2, done = (35, 320, 265, 380), (335, 320, 565, 380), (705, 320, 865, 380)
    box(draw, read, "av_read_frame", 16, fill=BLUE, outline=LINE)
    box(draw, send, ["avcodec_send_packet", "the packet just read"], 16)
    box(draw, recv, "avcodec_receive_frame", 16)
    box(draw, use, ["print the frame,", "av_frame_unref"], 15, fill=GREEN)
    box(draw, drain, ["avcodec_send_packet", "NULL packet = drain"], 16)
    box(draw, recv2, "avcodec_receive_frame", 16)
    box(draw, done, ["done:", "all frames out"], 16, fill=GREEN)
    arrow(draw, [(229, 155), (311, 155)])
    arrow(draw, [(549, 155), (631, 155)])
    # frame returned: use it and call receive again
    arrow(draw, [(675, 189), (675, 224)])
    arrow(draw, [(835, 224), (835, 189)])
    text(draw, (686, 206), "0: got a frame", 15, ACCENT, anchor="lm")
    # EAGAIN: back to reading
    arrow(draw, [(750, 121), (750, 98), (130, 98), (130, 121)])
    text(draw, (440, 84), "AVERROR(EAGAIN): no frame yet, read the next packet", 16, ACCENT, anchor="mm")
    # input EOF: drain
    arrow(draw, [(130, 189), (130, 316)])
    text(draw, (144, 252), "AVERROR_EOF: no more packets", 16, ACCENT, anchor="lm")
    arrow(draw, [(269, 350), (331, 350)])
    arrow(draw, [(569, 350), (701, 350)])
    text(draw, (635, 340), "AVERROR_EOF", 15, ACCENT, anchor="mb")
    arrow(draw, [(510, 384), (510, 404), (390, 404), (390, 384)])
    text(draw, (450, 410), "0: got a frame, call again", 15, ACCENT, anchor="mt")
    image.save(OUT / "02-decode-2.png")


def delayed_output():
    delay, packets = 2, 6
    image, draw = sheet("One packet in is not one frame out",
                        "Skipping the NULL packet would lose the frames the decoder still holds.", 380)
    text(draw, (35, 80), f"Example: a decoder that holds back {delay} frames, fed {packets} packets", 17, MUTED,
         anchor="lm")
    x0, pitch, last_width = 222, 87, 121
    text(draw, (35, 136), "avcodec_send_packet", 15, anchor="lm")
    text(draw, (35, 221), "avcodec_receive_frame", 15, anchor="lm")
    text(draw, (35, 243), "until it stops", 15, MUTED, anchor="lm")
    for step in range(packets + 1):
        left = x0 + pitch * step
        last = step == packets
        right = left + (last_width if last else pitch - 10)
        box(draw, (left, 112, right, 160), "NULL packet" if last else f"packet {step + 1}", 15,
            fill=WARM if last else BLUE, outline=LINE, radius=4)
        arrow(draw, [((left + right) / 2, 163), ((left + right) / 2, 186)], width=2, head=7)
        if last:
            got = [f"frame {n}" for n in range(packets - delay + 1, packets + 1)] + ["AVERROR_EOF"]
        elif step < delay:
            got = ["no frame", "EAGAIN"]
        else:
            got = [f"frame {step - delay + 1}"]
        box(draw, (left, 190, right, 270), got, 15, fill="white" if got[0] == "no frame" else GREEN, radius=4)
    left_end, right_end = x0 + pitch * packets - 10, x0 + pitch * packets + last_width
    draw.line((x0, 288, left_end, 288), fill=MUTED, width=2)
    text(draw, ((x0 + left_end) / 2, 298), f"while packets arrive: {packets - delay} frames", 16, anchor="mt")
    draw.line((left_end + 10, 288, right_end, 288), fill=ACCENT, width=2)
    text(draw, (right_end, 298), f"drain: {delay} more", 16, ACCENT, anchor="rt")
    image.save(OUT / "02-decode-3.png")


# ---------------------------------------------------------------- ffmpeg/03-filters

def frame_stack(image, draw, left, top, width, height, copies):
    y, x = np.mgrid[:height, :width]
    pixels = np.stack((90 + 150 * x / width, 110 + 110 * y / height, np.full_like(x, 150)), axis=-1).astype(np.uint8)
    picture = Image.fromarray(pixels)
    for i in reversed(range(copies)):
        ox, oy = left + 7 * i, top - 7 * i
        image.paste(picture, (ox, oy))
        draw.rectangle((ox, oy, ox + width - 1, oy + height - 1), outline="white", width=1)


def filter_graph():
    size, rate, duration = (160, 120), 10, 2
    stages = [("input.mkv", size, rate), ("after scale", (80, 60), rate), ("after fps", (80, 60), 5)]
    image, draw = sheet("What each filter changes in ffmpeg_lab.sh",
                        "scale changes the pixel grid; fps changes how many frames cover the same 2 s.", 410)
    text(draw, (35, 80), "-vf 'scale=80:60,fps=5'     frames drawn to scale, 1 pixel = 1 sample", 17, MUTED,
         anchor="lm")
    lefts = [35, 395, 660]
    mid = 180
    for (name, (w, h), fps), left in zip(stages, lefts):
        frame_stack(image, draw, left, mid - h // 2 + 10, w, h, 3)
        cx = left + w / 2 + 7
        for i, line in enumerate((name, f"{w} \u00d7 {h}", f"{fps} fps", f"{fps * duration} frames")):
            text(draw, (cx, 262 + 23 * i), line, 16, INK if i else MUTED, anchor="mm")
    box(draw, (240, mid - 22, 365, mid + 22), "scale=80:60", 16)
    box(draw, (520, mid - 22, 620, mid + 22), "fps=5", 16)
    box(draw, (775, mid - 32, 865, mid + 32), ["-c:v ffv1", "encode"], 15, fill=GREEN)
    text(draw, (820, mid + 82), "filtered.mkv", 15, MUTED, anchor="mm")
    arrow(draw, [(214, mid), (236, mid)])
    arrow(draw, [(369, mid), (391, mid)])
    arrow(draw, [(494, mid), (516, mid)])
    arrow(draw, [(624, mid), (656, mid)])
    arrow(draw, [(759 - 10, mid), (771, mid)])
    arrow(draw, [(820, mid + 36), (820, mid + 68)], width=2, head=7)
    image.save(OUT / "03-filters-2.png")


def fps_selection():
    assert FPS_KEPT == [2 * k for k in range(10)]
    image, draw = sheet("fps=5 on a 10 fps input: which frames survive",
                        "Measured with FFmpeg 6.1.1: output k carries input frame 2k; odd frames are dropped.", 390)
    x0, scale = 60, 390
    text(draw, (35, 80), "input to fps: 20 frames at 10 fps (frame number)", 16, MUTED, anchor="lm")
    for k in range(20):
        left = x0 + scale * k / 10
        kept = k in FPS_KEPT
        draw.rectangle((left, 94, left + 37, 134), fill=GREEN if kept else GREY, outline=ACCENT if kept else LINE,
                       width=2)
        text(draw, (left + 18.5, 114), str(k), 15, INK if kept else MUTED, anchor="mm")
        if kept:
            arrow(draw, [(left + 18.5, 137), (left + 18.5, 196)], width=2, head=7)
    for k in range(10):
        left = x0 + scale * k / 5
        draw.rectangle((left, 200, left + 76, 240), fill=GREEN, outline=ACCENT, width=2)
        text(draw, (left + 38, 220), f"PTS {k}", 15, anchor="mm")
    text(draw, (35, 258), "output of fps=5: 10 frames, PTS in time_base 1/5 (PTS \u00d7 1/5 = seconds)", 16, MUTED,
         anchor="lm")
    axis(draw, x0, scale, 284, [0, .5, 1, 1.5, 2])
    image.save(OUT / "03-filters-3.png")


# ---------------------------------------------------------------- ffmpeg/04-source-trace

def hatch(image, rect):
    x0, y0, x1, y1 = rect
    tile = Image.new("RGB", (x1 - x0, y1 - y0), "#ffffff")
    pen = ImageDraw.Draw(tile)
    for offset in range(-(y1 - y0), x1 - x0, 8):
        pen.line((offset, y1 - y0, offset + (y1 - y0), 0), fill="#b9c4d2", width=2)
    image.paste(tile, (x0, y0))
    ImageDraw.Draw(image).rectangle((x0, y0, x1 - 1, y1 - 1), outline=LINE, width=1)


def bracket(draw, x0, x1, y, label, size=15):
    draw.line((x0, y, x1, y), fill=MUTED, width=2)
    for x in (x0, x1):
        draw.line((x, y - 6, x, y + 6), fill=MUTED, width=2)
    half = width_of(label, size) / 2 + 6
    cx = (x0 + x1) / 2
    draw.rectangle((cx - half, y - 10, cx + half, y + 10), fill=BG)
    text(draw, (cx, y), label, size, anchor="mm")


def yuv_planes():
    width, height = 160, 120
    y, x = np.mgrid[:height, :width]
    rgb = np.stack((x * 255 // width, y * 255 // height, np.full_like(x, 70)), axis=-1).astype(np.uint8)
    rgb[22:66, 24:80] = [220, 65, 45]
    rgb[54:104, 92:140] = [30, 195, 98]
    rgb[14:44, 104:150] = [60, 118, 223]
    luma, cb, cr = Image.fromarray(rgb).convert("YCbCr").split()
    chroma_size = (width // 2, height // 2)
    samples = [width * height, chroma_size[0] * chroma_size[1], chroma_size[0] * chroma_size[1]]
    image, draw = sheet("8-bit yuv420p frame, 160 \u00d7 120, drawn to scale",
                        "Row r of plane p starts at data[p] + r \u00d7 linesize[p]. Do not step by width.", 470)
    zoom = 2
    image.paste(luma.resize((width * zoom, height * zoom), Image.Resampling.NEAREST), (35, 100))
    hatch(image, (35 + width * zoom, 100, 35 + width * zoom + 40, 100 + height * zoom))
    text(draw, (35, 82), f"data[0]: Y, {width} \u00d7 {height} = {samples[0]} samples", 16, anchor="lm")
    bracket(draw, 35, 35 + width * zoom, 358, f"width = {width}")
    bracket(draw, 35, 35 + width * zoom + 40, 388, "linesize[0] = bytes from one row to the next")
    for i, (plane, name, top) in enumerate(((cb, "U", 100), (cr, "V", 245))):
        small = plane.resize(chroma_size, Image.Resampling.BOX)
        image.paste(small.resize((chroma_size[0] * zoom, chroma_size[1] * zoom), Image.Resampling.NEAREST), (470, top))
        hatch(image, (470 + chroma_size[0] * zoom, top, 470 + chroma_size[0] * zoom + 20, top + chroma_size[1] * zoom))
        text(draw, (672, top + 22), f"data[{i + 1}]: {name}", 17, anchor="lm")
        text(draw, (672, top + 48), f"{chroma_size[0]} \u00d7 {chroma_size[1]} = {samples[i + 1]}", 16, MUTED,
             anchor="lm")
        text(draw, (672, top + 72), f"linesize[{i + 1}]", 16, MUTED, anchor="lm")
    hatch(image, (470, 378, 500, 398))
    text(draw, (510, 388), "alignment padding, if any", 16, MUTED, anchor="lm")
    text(draw, (865, 82), f"{samples[0]} + {samples[1]} + {samples[2]} = {sum(samples)} samples", 16, anchor="rm")
    image.save(OUT / "04-source-trace-2.png")


def object_layers():
    image, draw = sheet("Which object holds which state",
                        "Bytes, container structure and codec state live in separate objects.", 450)
    box(draw, (35, 82, 250, 128), "AVIOContext", 17, fill=BLUE, outline=LINE)
    text(draw, (270, 105), "reads bytes from a file or protocol", 16, MUTED, anchor="lm")
    arrow(draw, [(142, 131), (142, 156)])
    text(draw, (160, 144), "avformat_open_input, avformat_find_stream_info", 15, ACCENT, anchor="lm")
    draw.rounded_rectangle((35, 160, 530, 300), 10, fill="white", outline=LINE, width=2)
    text(draw, (52, 181), "AVFormatContext", 17, anchor="lm")
    text(draw, (212, 181), "demuxer: header and stream layout", 15, MUTED, anchor="lm")
    for i, left in enumerate((52, 295)):
        box(draw, (left, 202, left + 220, 284), [f"AVStream {i}", "time_base", "codecpar"], 15, fill=GREEN)
    arrow(draw, [(162, 287), (162, 336)])
    text(draw, (176, 318), "avcodec_parameters_to_context", 15, ACCENT, anchor="lm")
    box(draw, (35, 340, 530, 390), "AVCodecContext: the opened decoder", 17, fill=WARM, outline="#d9bd8c")
    box(draw, (640, 186, 865, 278), ["AVPacket", "stream_index, size", "pts, dts"], 16, fill=BLUE, outline=LINE)
    arrow(draw, [(534, 232), (636, 232)])
    text(draw, (752, 166), "av_read_frame fills", 15, ACCENT, anchor="mm")
    arrow(draw, [(752, 282), (752, 365), (534, 365)])
    text(draw, (764, 318), "avcodec_", 15, ACCENT, anchor="lm")
    text(draw, (764, 338), "send_packet", 15, ACCENT, anchor="lm")
    image.save(OUT / "04-source-trace-3.png")


# ---------------------------------------------------------------- ffmpeg/05-timestamps

def reorder():
    image, draw = sheet("Packet order and display order with B frames",
                        "Each P frame is sent before the two B frames that are shown ahead of it.", 460)
    x0, pitch, wide = 62, 114, 92
    fills = {"I": (ACCENT, "white"), "P": (BLUE, INK), "B": (WARM, INK)}
    text(draw, (35, 80), "Packet order in source.mp4 (ffmpeg_timing_lab.sh, 12 fps): DTS rises, PTS jumps", 16, MUTED,
         anchor="lm")
    assert [dts for _, dts in REORDER_PACKETS] == sorted(dts for _, dts in REORDER_PACKETS)
    for slot, (pts, dts) in enumerate(REORDER_PACKETS):
        kind = DISPLAY_TYPES[pts]
        left = x0 + pitch * slot
        fill, ink = fills[kind]
        text(draw, (left + wide / 2, 106), f"DTS {seconds(dts / 12)}", 15, MUTED, anchor="mm")
        text(draw, (left + wide / 2, 126), f"PTS {seconds(pts / 12)}", 15, anchor="mm")
        draw.rectangle((left, 140, left + wide, 186), fill=fill, outline=ACCENT, width=2)
        text(draw, (left + wide / 2, 163), kind, 22, ink, anchor="mm")
        target = x0 + pitch * pts
        draw.line((left + wide / 2, 189, target + wide / 2, 295), fill=ACCENT if kind != "B" else "#c79a4b", width=3)
    for slot, kind in enumerate(DISPLAY_TYPES):
        left = x0 + pitch * slot
        fill, ink = fills[kind]
        draw.rectangle((left, 298, left + wide, 344), fill=fill, outline=ACCENT, width=2)
        text(draw, (left + wide / 2, 321), kind, 22, ink, anchor="mm")
        text(draw, (left + wide / 2, 358), f"PTS {seconds(slot / 12)}", 15, anchor="mm")
    text(draw, (35, 388), "Display order (frames.csv): PTS rises by 1/12 s", 16, MUTED, anchor="lm")
    image.save(OUT / "05-timestamps-2.png")


def rescale():
    fine, coarse = Fraction(1, 90000), Fraction(1, 1000)
    result = 9000 * fine / coarse
    assert result == 100
    image, draw = sheet("One instant in two time bases",
                        "The instant does not move; only the integer that names it changes.", 370)
    x0, scale = 250, 2900
    rows = ((112, "time_base 1/90000", fine), (172, "seconds", None), (232, "time_base 1/1000", coarse))
    x_mark = x0 + scale * .1
    draw.rectangle((x_mark - 42, 90, x_mark + 42, 254), fill=GREEN)
    for y, name, base in rows:
        text(draw, (35, y), name, 17, anchor="lm")
        draw.line((x0, y + 18, x0 + scale * .2, y + 18), fill=LINE, width=2)
        for step in range(5):
            t = Fraction(step, 20)
            x = x0 + scale * float(t)
            draw.line((x, y + 12, x, y + 24), fill=MUTED, width=2)
            label = f"{float(t):g} s" if base is None else str(t / base)
            marked = t == Fraction(1, 10)
            text(draw, (x, y - 2), label, 18 if marked else 15, ACCENT if marked else MUTED, anchor="mm")
    text(draw, (35, 292), f"av_rescale_q(9000, 1/90000, 1/1000):  9000 \u00d7 (1/90000) \u00f7 (1/1000) = {result}",
         17, anchor="lm")
    image.save(OUT / "05-timestamps-3.png")


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    frame_index_to_time()
    short_event()
    copy_or_transcode()
    interleaved_packets()
    playback_rate()
    trim_to_zero()
    two_time_bases()
    packet_times()
    decode_loop()
    delayed_output()
    filter_graph()
    fps_selection()
    yuv_planes()
    object_layers()
    reorder()
    rescale()


if __name__ == "__main__":
    build()
