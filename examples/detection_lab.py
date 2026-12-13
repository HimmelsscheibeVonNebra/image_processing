def iou(first, second):
    ax1, ay1, ax2, ay2 = first
    bx1, by1, bx2, by2 = second
    intersection = max(0, min(ax2, bx2) - max(ax1, bx1)) * max(
        0, min(ay2, by2) - max(ay1, by1)
    )
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - intersection
    return intersection / union if union else 0.0


def nms(candidates, threshold):
    remaining = sorted(candidates, key=lambda candidate: candidate[1], reverse=True)
    kept = []
    while remaining:
        best = remaining[0]
        kept.append(best)
        remaining = [
            candidate for candidate in remaining[1:]
            if candidate[0] != best[0] or iou(best[2], candidate[2]) <= threshold
        ]
    return kept


if __name__ == "__main__":
    candidates = [
        ("square", 0.94, (10, 10, 30, 30)),
        ("square", 0.83, (12, 12, 32, 32)),
        ("circle", 0.76, (12, 12, 32, 32)),
    ]
    print(f"First two boxes have IoU {iou(candidates[0][2], candidates[1][2]):.3f}")
    for threshold in (0.5, 0.8):
        print(f"NMS at {threshold}: {nms(candidates, threshold)}")
