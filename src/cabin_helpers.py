"""Hình học và định dạng dùng chung cho checker và bộ kiểm thử cabin."""

import json
import math


def doc_json(path):
    with open(path, encoding="utf-8") as stream:
        return json.load(stream)


def toa_do(point):
    """Occluded có thể có tọa độ; Outside hoặc tọa độ thiếu không dùng được."""
    if not point or str(point.get("outside", "0")) == "1":
        return None
    try:
        xy = float(point["x"]), float(point["y"])
    except (KeyError, ValueError, TypeError):
        return None
    return xy if all(math.isfinite(v) for v in xy) else None


def visible(point):
    return toa_do(point) is not None and str(point.get("occluded", "0")) == "0"


def giao_doan(a, b, c, d):
    return max(0, min(b, d) - max(a, c) + 1)


def ann_ids(*annotations):
    return "ann=" + ";".join(str(i) for i in sorted({a["id"] for a in annotations}))


def trong_hop(xy, box):
    x1, y1, x2, y2 = box
    return x1 <= xy[0] <= x2 and y1 <= xy[1] <= y2


def hop_coco(annotation):
    x, y, w, h = annotation["bbox"]
    return x, y, x + w, y + h


def tao_mask(annotation, size):
    """Hợp tất cả polygon COCO; tọa độ pixel dùng floor, khớp ImageDraw."""
    import numpy as np
    from PIL import Image, ImageDraw

    mask = Image.new("1", size, 0)
    draw = ImageDraw.Draw(mask)
    polygons = annotation.get("segmentation", [])
    if not isinstance(polygons, list):
        raise ValueError("Bộ lab yêu cầu polygon COCO; không hỗ trợ RLE ở helper này")
    for polygon in polygons:
        if len(polygon) >= 6 and len(polygon) % 2 == 0:
            draw.polygon(list(zip(polygon[::2], polygon[1::2])), fill=1)
    return np.asarray(mask, dtype=bool)


def pixel_trong_mask(xy, mask):
    x, y = math.floor(xy[0]), math.floor(xy[1])
    height, width = mask.shape
    return 0 <= x < width and 0 <= y < height and bool(mask[y, x])


def trung_binh(points):
    points = list(points)
    if not points:
        return None
    return tuple(sum(p[i] for p in points) / len(points) for i in (0, 1))
