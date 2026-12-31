#!/usr/bin/env python3
"""
Vienna Convention Parametric Traffic Sign Generator for Minecraft (image2map)
=============================================================================
Pure Python (Pillow + standard library) generator that outputs:
  1. Clean, scalable SVG files (viewBox="0 0 100*W 100*H")
  2. Crisp hard-edge transparent PNGs snapped to 128-pixel map tiles
     (128x128, 256x128, 384x128, etc., 4x supersampled then Alpha-thresholded)
  3. Chinese filenames (e.g. A01a_左急彎.png) for quick browsing
  4. Matching grey aluminum backplates for every sign silhouette
  5. A visual preview contact sheet with Chinese labels (preview_sheet.png)

Usage:
  python3 generate_signs.py
  python3 generate_signs.py --size 64
  python3 generate_signs.py --size 128 --warning-bg yellow --motorway-bg blue
"""

from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont

from extended_symbols import draw_extended_symbol, draw_extended_template

# ---------------------------------------------------------------------------
# Font discovery (macOS / Linux / Windows fallbacks)
# ---------------------------------------------------------------------------
FONT_CANDIDATES = {
    "bold": [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ],
    "narrow": [
        "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf",
        "C:/Windows/Fonts/arialnb.ttf",
    ],
    "black": [
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/ariblk.ttf",
    ],
    "cjk": [
        "/System/Library/Fonts/PingFang.ttc",
        "/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "C:/Windows/Fonts/msjhbd.ttc",
    ],
}


def resolve_font_path(style: str = "bold") -> Optional[str]:
    for path in FONT_CANDIDATES.get(style, FONT_CANDIDATES["bold"]):
        if Path(path).exists():
            return path
    return None


def has_cjk(text: str) -> bool:
    return any("\u4e00" <= ch <= "\u9fff" or "\u3000" <= ch <= "\u303f" for ch in text)


def make_chinese_filename(spec: Dict[str, Any]) -> str:
    raw_code = spec["id"].split("_")[0]
    code = raw_code[0].upper() + raw_code[1:]
    name = spec["name"].strip()
    name = name.replace("/", "_").replace("／", "_").replace("\\", "_")
    name = re.sub(r"\s+", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")
    return f"{code}_{name}"


# ---------------------------------------------------------------------------
# Geometry helpers (100x100 per tile normalized space, identical in SVG & PIL)
# ---------------------------------------------------------------------------
Point = Tuple[float, float]


def hex_to_rgba(color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    c = color.lstrip("#")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha)


def rounded_polygon_points(
    vertices: Sequence[Point], corner_r: float, segments: int = 10
) -> List[Point]:
    """Generate smooth circularly rounded vertices for any convex polygon."""
    n = len(vertices)
    if corner_r <= 0 or n < 3:
        return list(vertices)

    out: List[Point] = []
    for i in range(n):
        p_prev = vertices[(i - 1) % n]
        p_curr = vertices[i]
        p_next = vertices[(i + 1) % n]

        v1x, v1y = p_prev[0] - p_curr[0], p_prev[1] - p_curr[1]
        v2x, v2y = p_next[0] - p_curr[0], p_next[1] - p_curr[1]
        len1 = math.hypot(v1x, v1y)
        len2 = math.hypot(v2x, v2y)
        if len1 == 0 or len2 == 0:
            out.append(p_curr)
            continue

        u1x, u1y = v1x / len1, v1y / len1
        u2x, u2y = v2x / len2, v2y / len2

        dot = max(-1.0, min(1.0, u1x * u2x + u1y * u2y))
        angle = math.acos(dot)
        half = angle / 2.0
        tan_h = math.tan(half)
        sin_h = math.sin(half)
        if tan_h < 1e-6 or sin_h < 1e-6:
            out.append(p_curr)
            continue

        r = min(corner_r, len1 * 0.45 * tan_h, len2 * 0.45 * tan_h)
        dist_tan = r / tan_h
        dist_ctr = r / sin_h

        t1 = (p_curr[0] + u1x * dist_tan, p_curr[1] + u1y * dist_tan)
        t2 = (p_curr[0] + u2x * dist_tan, p_curr[1] + u2y * dist_tan)

        bx, by = u1x + u2x, u1y + u2y
        blen = math.hypot(bx, by)
        if blen < 1e-6:
            out.append(p_curr)
            continue
        cx = p_curr[0] + (bx / blen) * dist_ctr
        cy = p_curr[1] + (by / blen) * dist_ctr

        a1 = math.atan2(t1[1] - cy, t1[0] - cx)
        a2 = math.atan2(t2[1] - cy, t2[0] - cx)
        diff = a2 - a1
        while diff > math.pi:
            diff -= 2 * math.pi
        while diff < -math.pi:
            diff += 2 * math.pi

        for s in range(segments + 1):
            a = a1 + diff * (s / segments)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def inset_convex_polygon(vertices: Sequence[Point], inset: float) -> List[Point]:
    """Inset a clockwise or counter-clockwise convex polygon by a constant distance."""
    n = len(vertices)
    area = 0.0
    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]
        area += (x1 * y2 - x2 * y1)
    sign = 1.0 if area > 0 else -1.0

    lines: List[Tuple[Point, Point]] = []
    for i in range(n):
        x1, y1 = vertices[i]
        x2, y2 = vertices[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        nx, ny = -sign * dy / length, sign * dx / length
        lines.append(((x1 + nx * inset, y1 + ny * inset), (x2 + nx * inset, y2 + ny * inset)))

    result: List[Point] = []
    for i in range(n):
        p1, p2 = lines[(i - 1) % n]
        p3, p4 = lines[i]
        denom = (p1[0] - p2[0]) * (p3[1] - p4[1]) - (p1[1] - p2[1]) * (p3[0] - p4[0])
        if abs(denom) < 1e-9:
            result.append(p3)
        else:
            t = ((p1[0] - p3[0]) * (p3[1] - p4[1]) - (p1[1] - p3[1]) * (p3[0] - p4[0])) / denom
            result.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
    return result


def rounded_rect_points(x: float, y: float, w: float, h: float, rx: float) -> List[Point]:
    verts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    return rounded_polygon_points(verts, rx, segments=8)


def regular_octagon(cx: float, cy: float, r: float) -> List[Point]:
    pts: List[Point] = []
    for i in range(8):
        a = math.radians(22.5 + i * 45.0)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def equilateral_triangle_up(cx: float = 50.0, top_y: float = 7.0, side: float = 96.0) -> List[Point]:
    h = side * math.sqrt(3) / 2.0
    return [
        (cx, top_y),
        (cx + side / 2.0, top_y + h),
        (cx - side / 2.0, top_y + h),
    ]


def equilateral_triangle_down(cx: float = 50.0, top_y: float = 10.0, side: float = 96.0) -> List[Point]:
    h = side * math.sqrt(3) / 2.0
    return [
        (cx - side / 2.0, top_y),
        (cx + side / 2.0, top_y),
        (cx, top_y + h),
    ]


def thick_segment_poly(p1: Point, p2: Point, width: float) -> List[Point]:
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    if L < 1e-6:
        return [p1]
    nx, ny = -dy / L * (width / 2.0), dx / L * (width / 2.0)
    return [
        (p1[0] + nx, p1[1] + ny),
        (p2[0] + nx, p2[1] + ny),
        (p2[0] - nx, p2[1] - ny),
        (p1[0] - nx, p1[1] - ny),
    ]


def arc_points(
    cx: float, cy: float, r: float, start_deg: float, end_deg: float, steps: int = 24
) -> List[Point]:
    pts: List[Point] = []
    for i in range(steps + 1):
        a = math.radians(start_deg + (end_deg - start_deg) * (i / steps))
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def ribbon_polygon(
    points: Sequence[Point],
    width: float,
    tip_len: float = 0.0,
    notch_len: float = 0.0,
) -> List[Point]:
    """Build a smooth constant-width ribbon polygon with optional flush pointed tip and V-notch tail."""
    pts: List[Point] = [points[0]]
    for p in points[1:]:
        if math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]) > 1e-4:
            pts.append(p)
    n = len(pts)
    if n < 2:
        return list(pts)

    hw = width / 2.0
    tangents: List[Point] = []
    for i in range(n):
        if i == 0:
            dx, dy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            dx, dy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy) or 1.0
        tangents.append((dx / L, dy / L))

    left_pts: List[Point] = []
    right_pts: List[Point] = []
    for (x, y), (tx, ty) in zip(pts, tangents):
        nx, ny = -ty, tx
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))

    poly: List[Point] = list(left_pts)
    if tip_len > 0:
        tx, ty = tangents[-1]
        poly.append((pts[-1][0] + tx * tip_len, pts[-1][1] + ty * tip_len))
    poly.extend(reversed(right_pts))
    if notch_len > 0:
        tx, ty = tangents[0]
        poly.append((pts[0][0] + tx * notch_len, pts[0][1] + ty * notch_len))
    return poly


def arrow_polygon(
    tail: Point,
    tip: Point,
    shaft_w: float,
    head_w: float,
    head_len: float,
) -> List[Point]:
    """Build a crisp filled arrow polygon from tail to tip."""
    dx, dy = tip[0] - tail[0], tip[1] - tail[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    base_x = tip[0] - ux * head_len
    base_y = tip[1] - uy * head_len
    return [
        (tail[0] + nx * shaft_w / 2, tail[1] + ny * shaft_w / 2),
        (base_x + nx * shaft_w / 2, base_y + ny * shaft_w / 2),
        (base_x + nx * head_w / 2, base_y + ny * head_w / 2),
        tip,
        (base_x - nx * head_w / 2, base_y - ny * head_w / 2),
        (base_x - nx * shaft_w / 2, base_y - ny * shaft_w / 2),
        (tail[0] - nx * shaft_w / 2, tail[1] - ny * shaft_w / 2),
    ]


def chevron_polygon(cx: float, cy: float, w: float, h: float, thickness: float, direction: str = "right") -> List[Point]:
    """Build a crisp chevron arrow ('>' or '<') centered at (cx, cy)."""
    hw, hh = w / 2.0, h / 2.0
    if direction == "right":
        return [
            (cx - hw, cy - hh),
            (cx - hw + thickness, cy - hh),
            (cx + hw, cy),
            (cx - hw + thickness, cy + hh),
            (cx - hw, cy + hh),
            (cx + hw - thickness, cy),
        ]
    else:
        return [
            (cx + hw, cy - hh),
            (cx + hw - thickness, cy - hh),
            (cx - hw, cy),
            (cx + hw - thickness, cy + hh),
            (cx + hw, cy + hh),
            (cx - hw + thickness, cy),
        ]



def circle_polygon(cx: float, cy: float, r: float, steps: int = 64) -> List[Point]:
    return [
        (cx + r * math.cos(2.0 * math.pi * i / steps), cy + r * math.sin(2.0 * math.pi * i / steps))
        for i in range(steps)
    ]


def clip_polygon_to_convex(subject: Sequence[Point], clip_poly: Sequence[Point]) -> List[Point]:
    """Sutherland-Hodgman polygon clipping against a convex clip polygon (CW or CCW)."""
    if not subject or len(clip_poly) < 3:
        return list(subject)
    area = 0.0
    n = len(clip_poly)
    for i in range(n):
        x1, y1 = clip_poly[i]
        x2, y2 = clip_poly[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    sign = 1.0 if area > 0 else -1.0

    output = list(subject)
    for i in range(n):
        if not output:
            break
        cp1 = clip_poly[i]
        cp2 = clip_poly[(i + 1) % n]
        ex, ey = cp2[0] - cp1[0], cp2[1] - cp1[1]

        def inside(p: Point) -> bool:
            return sign * (ex * (p[1] - cp1[1]) - ey * (p[0] - cp1[0])) >= -1e-9

        def intersect(s: Point, e: Point) -> Point:
            dx, dy = e[0] - s[0], e[1] - s[1]
            denom = ex * dy - ey * dx
            if abs(denom) < 1e-12:
                return e
            t = ((cp1[0] - s[0]) * ey - (cp1[1] - s[1]) * ex) / (-denom)
            return (s[0] + t * dx, s[1] + t * dy)

        inp = output
        output = []
        s_pt = inp[-1]
        for e_pt in inp:
            if inside(e_pt):
                if not inside(s_pt):
                    output.append(intersect(s_pt, e_pt))
                output.append(e_pt)
            elif inside(s_pt):
                output.append(intersect(s_pt, e_pt))
            s_pt = e_pt
    return output


def draw_clipped_slash(
    c: SignCanvas,
    p1: Point,
    p2: Point,
    width: float,
    color: str,
    clip_poly: Sequence[Point],
) -> None:
    """Draw a straight bar from p1 to p2 cleanly clipped edge-to-edge inside clip_poly."""
    bar = thick_segment_poly(p1, p2, width)
    clipped = clip_polygon_to_convex(bar, clip_poly)
    if len(clipped) >= 3:
        c.poly(clipped, color)


def panel_y_offset(align: str, h: float = 52.0, pad: float = 2.0) -> float:
    if align == "top":
        return pad
    if align == "bottom":
        return 100.0 - pad - h
    return (100.0 - h) / 2.0


# ---------------------------------------------------------------------------
# Dual-backend Canvas (renders to both SVG and high-res PIL RGBA)
# ---------------------------------------------------------------------------
class SignCanvas:
    def __init__(self, tiles_w: int = 1, tiles_h: int = 1) -> None:
        self.tiles_w = tiles_w
        self.tiles_h = tiles_h
        self.width_u = 100.0 * tiles_w
        self.height_u = 100.0 * tiles_h
        self.ops: List[Dict[str, Any]] = []

    def poly(self, points: Sequence[Point], fill: str) -> None:
        self.ops.append({"type": "poly", "points": list(points), "fill": fill})

    def circle(self, cx: float, cy: float, r: float, fill: str) -> None:
        self.ops.append({"type": "circle", "cx": cx, "cy": cy, "r": r, "fill": fill})

    def ring(self, cx: float, cy: float, r_outer: float, r_inner: float, fill_outer: str, fill_inner: str) -> None:
        self.circle(cx, cy, r_outer, fill_outer)
        self.circle(cx, cy, r_inner, fill_inner)

    def stroke_polyline(self, points: Sequence[Point], color: str, width: float, round_caps: bool = True) -> None:
        """Render a thick polyline using filled segments + round joint circles (identical in SVG & PIL)."""
        for i in range(len(points) - 1):
            self.poly(thick_segment_poly(points[i], points[i + 1], width), color)
        if round_caps:
            for p in points:
                self.circle(p[0], p[1], width / 2.0, color)
        else:
            for p in points[1:-1]:
                self.circle(p[0], p[1], width / 2.0, color)

    def text(
        self,
        cx: float,
        cy: float,
        content: str,
        size: float,
        fill: str,
        font_style: str = "bold",
    ) -> None:
        self.ops.append(
            {
                "type": "text",
                "cx": cx,
                "cy": cy,
                "content": content,
                "size": size,
                "fill": fill,
                "font_style": font_style,
            }
        )

    def to_svg(self) -> str:
        svg_w = 256 * self.tiles_w
        svg_h = 256 * self.tiles_h
        lines = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width_u:.0f} {self.height_u:.0f}" width="{svg_w}" height="{svg_h}">',
        ]
        for op in self.ops:
            t = op["type"]
            if t == "poly":
                pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in op["points"])
                lines.append(f'  <polygon points="{pts}" fill="{op["fill"]}"/>')
            elif t == "circle":
                lines.append(
                    f'  <circle cx="{op["cx"]:.2f}" cy="{op["cy"]:.2f}" r="{op["r"]:.2f}" fill="{op["fill"]}"/>'
                )
            elif t == "text":
                if has_cjk(op["content"]):
                    fam = "PingFang TC, STHeiti, Noto Sans CJK TC, sans-serif"
                elif op["font_style"] == "narrow":
                    fam = "Arial Narrow, Arial, Helvetica, sans-serif"
                else:
                    fam = "Arial, Helvetica, sans-serif"
                weight = "900" if op["font_style"] == "black" else "700"
                lines.append(
                    f'  <text x="{op["cx"]:.2f}" y="{op["cy"]:.2f}" fill="{op["fill"]}" '
                    f'font-family="{fam}" font-weight="{weight}" font-size="{op["size"]:.2f}" '
                    f'text-anchor="middle" dominant-baseline="central">{escape(op["content"])}</text>'
                )
        lines.append("</svg>")
        return "\n".join(lines) + "\n"

    def to_png(self, tile_size: int = 128, supersample: int = 4, alpha_threshold: int = 128) -> Image.Image:
        out_w = tile_size * self.tiles_w
        out_h = tile_size * self.tiles_h
        hi_w = out_w * supersample
        hi_h = out_h * supersample
        scale = hi_w / self.width_u
        img = Image.new("RGBA", (hi_w, hi_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        for op in self.ops:
            t = op["type"]
            if t == "poly":
                pts = [(x * scale, y * scale) for x, y in op["points"]]
                if len(pts) >= 3:
                    draw.polygon(pts, fill=hex_to_rgba(op["fill"]))
            elif t == "circle":
                cx, cy, r = op["cx"] * scale, op["cy"] * scale, op["r"] * scale
                draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=hex_to_rgba(op["fill"]))
            elif t == "text":
                style = "cjk" if has_cjk(op["content"]) else op["font_style"]
                font_path = resolve_font_path(style)
                px_size = max(8, int(round(op["size"] * scale)))
                if font_path:
                    font = ImageFont.truetype(font_path, px_size)
                else:
                    font = ImageFont.load_default()
                cx, cy = op["cx"] * scale, op["cy"] * scale
                draw.text((cx, cy), op["content"], fill=hex_to_rgba(op["fill"]), font=font, anchor="mm")

        if supersample > 1:
            img = img.resize((out_w, out_h), Image.Resampling.LANCZOS)

        px = img.load()
        for y in range(out_h):
            for x in range(out_w):
                r, g, b, a = px[x, y]
                if a >= alpha_threshold:
                    px[x, y] = (r, g, b, 255)
                else:
                    px[x, y] = (0, 0, 0, 0)
        return img


# ---------------------------------------------------------------------------
# Templates (A through H base sign shapes)
# ---------------------------------------------------------------------------
def draw_template(
    c: SignCanvas,
    template: str,
    pal: Dict[str, str],
    opts: Dict[str, Any],
    spec: Dict[str, Any],
) -> None:
    warn_bg = pal[opts.get("warning_bg", "white")]
    proh_bg = pal[opts.get("prohibitory_bg", "white")]
    mway_bg = pal[opts.get("motorway_bg", "green")]
    align = spec.get("align", opts.get("additional_align", "top"))

    if template == "warning_triangle":
        outer = equilateral_triangle_up(50.0, 7.0, 96.0)
        inner = inset_convex_polygon(outer, 9.8)
        c.poly(rounded_polygon_points(outer, 5.5), pal["red"])
        c.poly(rounded_polygon_points(inner, 2.2), warn_bg)

    elif template == "warning_diamond_ab":
        outer = [(50.0, 2.0), (98.0, 50.0), (50.0, 98.0), (2.0, 50.0)]
        rim = inset_convex_polygon(outer, 3.2)
        inner = inset_convex_polygon(outer, 6.2)
        c.poly(rounded_polygon_points(outer, 5.0), pal["yellow"])
        c.poly(rounded_polygon_points(rim, 3.6), pal["black"])
        c.poly(rounded_polygon_points(inner, 2.6), pal["yellow"])

    elif template == "level_crossing_single":
        # St. Andrew's Cross (A28a): X arms with white center + red tips
        arm_w = 18.0
        for p1, p2 in [((10.0, 18.0), (90.0, 82.0)), ((90.0, 18.0), (10.0, 82.0))]:
            c.poly(thick_segment_poly(p1, p2, arm_w + 3.0), pal["black"])
        for p1, p2 in [((11.5, 19.2), (88.5, 80.8)), ((88.5, 19.2), (11.5, 80.8))]:
            c.poly(thick_segment_poly(p1, p2, arm_w), pal["white"])
        # Red tips at the 4 ends
        for p1, p2 in [
            ((11.5, 19.2), (28.0, 32.4)),
            ((72.0, 67.6), (88.5, 80.8)),
            ((88.5, 19.2), (72.0, 32.4)),
            ((28.0, 67.6), (11.5, 80.8)),
        ]:
            c.poly(thick_segment_poly(p1, p2, arm_w - 0.8), pal["red"])

    elif template == "level_crossing_multi":
        # Multi-track St. Andrew's Cross (A28b): upper X + lower V chevron
        arm_w = 15.5
        segs = [
            ((12.0, 10.0), (88.0, 66.0)),
            ((88.0, 10.0), (12.0, 66.0)),
            ((50.0, 62.0), (12.0, 90.0)),
            ((50.0, 62.0), (88.0, 90.0)),
        ]
        for p1, p2 in segs:
            c.poly(thick_segment_poly(p1, p2, arm_w + 2.8), pal["black"])
        for p1, p2 in segs:
            c.poly(thick_segment_poly(p1, p2, arm_w), pal["white"])
        tips = [
            ((13.0, 10.8), (29.0, 22.5)),
            ((71.0, 53.5), (87.0, 65.2)),
            ((87.0, 10.8), (71.0, 22.5)),
            ((29.0, 53.5), (13.0, 65.2)),
            ((27.0, 79.0), (13.0, 89.2)),
            ((73.0, 79.0), (87.0, 89.2)),
        ]
        for p1, p2 in tips:
            c.poly(thick_segment_poly(p1, p2, arm_w - 0.8), pal["red"])

    elif template == "countdown_bar":
        # 1x3 canvas (100x300) -> 128x384 true 1:3 ratio
        c.poly(rounded_rect_points(2.0, 2.0, 96.0, 296.0, 6.0), pal["black"])
        c.poly(rounded_rect_points(7.0, 7.0, 86.0, 286.0, 3.5), pal["white"])

    elif template == "countdown_motorway":
        # 1x3 canvas (100x300) -> 128x384 motorway exit countdown
        c.poly(rounded_rect_points(2.0, 2.0, 96.0, 296.0, 6.0), mway_bg)
        c.poly(rounded_rect_points(6.0, 6.0, 88.0, 288.0, 4.5), pal["white"])
        c.poly(rounded_rect_points(9.5, 9.5, 81.0, 281.0, 3.0), mway_bg)

    elif template == "give_way_triangle":
        outer = equilateral_triangle_down(50.0, 10.0, 96.0)
        inner = inset_convex_polygon(outer, 9.8)
        c.poly(rounded_polygon_points(outer, 5.5), pal["red"])
        c.poly(rounded_polygon_points(inner, 2.2), warn_bg)

    elif template == "stop_octagon":
        outer = regular_octagon(50.0, 50.0, 49.0)
        mid = inset_convex_polygon(outer, 2.5)
        inner = inset_convex_polygon(outer, 5.5)
        c.poly(rounded_polygon_points(outer, 2.2), pal["red"])
        c.poly(rounded_polygon_points(mid, 1.8), pal["white"])
        c.poly(rounded_polygon_points(inner, 1.4), pal["red"])

    elif template == "priority_diamond":
        outer = [(50.0, 2.0), (98.0, 50.0), (50.0, 98.0), (2.0, 50.0)]
        rim = inset_convex_polygon(outer, 2.2)
        mid = inset_convex_polygon(outer, 12.0)
        inner = inset_convex_polygon(outer, 14.0)
        c.poly(rounded_polygon_points(outer, 4.5), pal["black"])
        c.poly(rounded_polygon_points(rim, 3.8), pal["white"])
        c.poly(rounded_polygon_points(mid, 2.2), pal["black"])
        c.poly(rounded_polygon_points(inner, 1.8), pal["yellow"])

    elif template == "prohibitory_circle":
        c.ring(50.0, 50.0, 48.0, 37.5, pal["red"], proh_bg)

    elif template == "red_circle":
        c.circle(50.0, 50.0, 48.0, pal["red"])

    elif template == "derestriction_circle":
        c.ring(50.0, 50.0, 48.0, 44.8, pal["black"], pal["white"])

    elif template == "no_parking_circle":
        c.ring(50.0, 50.0, 48.0, 37.5, pal["red"], pal["blue"])

    elif template == "mandatory_circle":
        c.circle(50.0, 50.0, 48.0, pal["blue"])
        c.ring(50.0, 50.0, 46.0, 43.2, pal["white"], pal["blue"])

    elif template == "special_square":
        c.poly(rounded_rect_points(3.0, 3.0, 94.0, 94.0, 7.0), pal["blue"])
        c.poly(rounded_rect_points(6.5, 6.5, 87.0, 87.0, 5.0), pal["white"])
        c.poly(rounded_rect_points(9.0, 9.0, 82.0, 82.0, 3.5), pal["blue"])

    elif template == "special_wide":
        c.poly(rounded_rect_points(2.0, 23.0, 96.0, 54.0, 6.0), pal["blue"])
        c.poly(rounded_rect_points(5.0, 26.0, 90.0, 48.0, 4.0), pal["white"])
        c.poly(rounded_rect_points(7.5, 28.5, 85.0, 43.0, 3.0), pal["blue"])

    elif template == "motorway_square":
        c.poly(rounded_rect_points(3.0, 3.0, 94.0, 94.0, 7.0), mway_bg)
        c.poly(rounded_rect_points(6.5, 6.5, 87.0, 87.0, 5.0), pal["white"])
        c.poly(rounded_rect_points(9.0, 9.0, 82.0, 82.0, 3.5), mway_bg)

    elif template == "built_up_area":
        # 2x1 canvas (200x100)
        c.poly(rounded_rect_points(2.0, 12.0, 196.0, 76.0, 7.0), pal["black"])
        c.poly(rounded_rect_points(6.0, 16.0, 188.0, 68.0, 4.5), pal["white"])

    elif template == "zone_rect":
        # Portrait rect inside 100x100 (76x96)
        c.poly(rounded_rect_points(12.0, 2.0, 76.0, 96.0, 5.5), pal["black"])
        c.poly(rounded_rect_points(15.5, 5.5, 69.0, 89.0, 3.5), pal["white"])

    elif template == "service_rect":
        c.poly(rounded_rect_points(12.0, 2.0, 76.0, 96.0, 6.0), pal["blue"])
        c.poly(rounded_rect_points(21.5, 11.5, 57.0, 57.0, 3.0), pal["white"])

    elif template == "emergency_green_rect":
        c.poly(rounded_rect_points(3.0, 15.0, 94.0, 70.0, 6.0), pal["green"])
        c.poly(rounded_rect_points(6.5, 18.5, 87.0, 63.0, 4.0), pal["white"])
        c.poly(rounded_rect_points(9.0, 21.0, 82.0, 58.0, 3.0), pal["green"])

    elif template.startswith("direction_rect_wide_"):
        # 2x1 canvas (200x100)
        bg_key = template.rsplit("_", 1)[-1]
        bg = pal[bg_key]
        border = pal["black"] if bg_key in ("white", "yellow") else pal["white"]
        c.poly(rounded_rect_points(2.0, 12.0, 196.0, 76.0, 7.0), bg)
        c.poly(rounded_rect_points(5.5, 15.5, 189.0, 69.0, 5.0), border)
        c.poly(rounded_rect_points(8.5, 18.5, 183.0, 63.0, 3.5), bg)

    elif template.startswith("direction_arrow_wide_"):
        # 2x1 canvas (200x100)
        parts = template.split("_")  # direction, arrow, wide, right/left, color
        side, bg_key = parts[3], parts[4]
        bg = pal[bg_key]
        border = pal["black"] if bg_key in ("white", "yellow") else pal["white"]
        if side == "right":
            outer = [(2.0, 16.0), (164.0, 16.0), (198.0, 50.0), (164.0, 84.0), (2.0, 84.0)]
        else:
            outer = [(198.0, 16.0), (36.0, 16.0), (2.0, 50.0), (36.0, 84.0), (198.0, 84.0)]
        mid = inset_convex_polygon(outer, 3.5)
        inner = inset_convex_polygon(outer, 6.5)
        c.poly(rounded_polygon_points(outer, 4.0), bg)
        c.poly(rounded_polygon_points(mid, 2.5), border)
        c.poly(rounded_polygon_points(inner, 1.8), bg)

    elif template == "gantry_highway":
        # 3x1 canvas (300x100)
        c.poly(rounded_rect_points(2.0, 4.0, 296.0, 92.0, 6.5), mway_bg)
        c.poly(rounded_rect_points(5.5, 7.5, 289.0, 85.0, 4.5), pal["white"])
        c.poly(rounded_rect_points(8.5, 10.5, 283.0, 79.0, 3.0), mway_bg)

    elif template.startswith("route_shield_"):
        bg_key = template.rsplit("_", 1)[-1]
        bg = pal[bg_key]
        border = pal["black"] if bg_key == "yellow" else pal["white"]
        c.poly(rounded_rect_points(6.0, 20.0, 88.0, 60.0, 9.0), bg)
        c.poly(rounded_rect_points(9.5, 23.5, 81.0, 53.0, 6.5), border)
        c.poly(rounded_rect_points(12.5, 26.5, 75.0, 47.0, 4.5), bg)

    elif template.startswith("chevron_square_"):
        bg_key = template.rsplit("_", 1)[-1]
        bg = pal[bg_key]
        border = pal["black"] if bg_key == "yellow" else pal["white"]
        c.poly(rounded_rect_points(3.0, 3.0, 94.0, 94.0, 6.0), bg)
        c.poly(rounded_rect_points(6.0, 6.0, 88.0, 88.0, 4.5), border)
        c.poly(rounded_rect_points(8.5, 8.5, 83.0, 83.0, 3.0), bg)

    elif template.startswith("chevron_double_"):
        # 2x1 canvas (200x100)
        bg_key = template.rsplit("_", 1)[-1]
        bg = pal[bg_key]
        border = pal["black"] if bg_key == "yellow" else pal["white"]
        c.poly(rounded_rect_points(2.0, 18.0, 196.0, 64.0, 6.0), bg)
        c.poly(rounded_rect_points(5.0, 21.0, 190.0, 58.0, 4.5), border)
        c.poly(rounded_rect_points(7.5, 23.5, 185.0, 53.0, 3.0), bg)

    elif template in ("additional_panel", "additional_panel_blue", "additional_panel_yellow"):
        y0 = panel_y_offset(align, h=52.0, pad=2.0)
        if template == "additional_panel_blue":
            c.poly(rounded_rect_points(2.0, y0, 96.0, 52.0, 5.5), pal["blue"])
            c.poly(rounded_rect_points(5.0, y0 + 3.0, 90.0, 46.0, 3.8), pal["white"])
            c.poly(rounded_rect_points(7.5, y0 + 5.5, 85.0, 41.0, 2.5), pal["blue"])
        elif template == "additional_panel_yellow":
            c.poly(rounded_rect_points(2.0, y0, 96.0, 52.0, 5.5), pal["black"])
            c.poly(rounded_rect_points(5.5, y0 + 3.5, 89.0, 45.0, 3.5), pal["yellow"])
        else:
            c.poly(rounded_rect_points(2.0, y0, 96.0, 52.0, 5.5), pal["black"])
            c.poly(rounded_rect_points(5.5, y0 + 3.5, 89.0, 45.0, 3.5), pal["white"])

    elif template == "additional_panel_vertical":
        c.poly(rounded_rect_points(30.0, 2.0, 40.0, 96.0, 4.5), pal["black"])
        c.poly(rounded_rect_points(33.5, 5.5, 33.0, 89.0, 2.5), pal["white"])

    elif template == "additional_panel_square":
        c.poly(rounded_rect_points(3.0, 3.0, 94.0, 94.0, 7.0), pal["black"])
        c.poly(rounded_rect_points(7.0, 7.0, 86.0, 86.0, 4.5), pal["white"])

    else:
        if not draw_extended_template(c, template, pal, opts, rounded_rect_points):
            raise ValueError(f"Unknown template: {template}")


# ---------------------------------------------------------------------------
# Symbols library (clean pixel-optimized geometric pictograms)
# ---------------------------------------------------------------------------
def draw_car_silhouette(c: SignCanvas, cx: float, cy: float, scale: float, color: str) -> None:
    """Reusable clean European front-view car silhouette."""
    w = 23.0 * scale
    h = 13.0 * scale
    c.poly(rounded_rect_points(cx - w / 2, cy - 2.0 * scale, w, h, 3.0 * scale), color)
    c.poly(
        [
            (cx - 8.5 * scale, cy - 1.5 * scale),
            (cx - 5.5 * scale, cy - 11.5 * scale),
            (cx + 5.5 * scale, cy - 11.5 * scale),
            (cx + 8.5 * scale, cy - 1.5 * scale),
        ],
        color,
    )
    c.poly(rounded_rect_points(cx - 9.5 * scale, cy + 9.5 * scale, 5.2 * scale, 6.5 * scale, 1.2 * scale), color)
    c.poly(rounded_rect_points(cx + 4.3 * scale, cy + 9.5 * scale, 5.2 * scale, 6.5 * scale, 1.2 * scale), color)


def draw_symbol(
    c: SignCanvas,
    symbol: str,
    pal: Dict[str, str],
    spec: Dict[str, Any],
    opts: Dict[str, Any],
) -> None:
    bk = pal["black"]
    wh = pal["white"]
    rd = pal["red"]
    gn = pal["green"]
    am = pal["amber"]
    gr = pal["grey_muted"]
    bl = pal["blue"]
    align = spec.get("align", opts.get("additional_align", "top"))

    # --- A: Warning symbols ---
    if symbol == "exclamation":
        c.poly(rounded_rect_points(46.2, 37.0, 7.6, 26.0, 3.2), bk)
        c.circle(50.0, 72.5, 4.4, bk)

    elif symbol == "bend_left":
        # Official UN Vienna Annex 3 A,1a: smooth arc with V-notch tail & flush pointed tip
        pts = [(57.0, 76.5)] + arc_points(38.0, 66.5, 19.0, 0.0, -66.0, steps=24)
        c.poly(ribbon_polygon(pts, width=8.2, tip_len=3.4, notch_len=3.4), bk)

    elif symbol == "bend_right":
        # Official UN Vienna Annex 3 A,1b: exact horizontal mirror of A,1a
        pts = [(43.0, 76.5)] + arc_points(62.0, 66.5, 19.0, 180.0, 246.0, steps=24)
        c.poly(ribbon_polygon(pts, width=8.2, tip_len=3.4, notch_len=3.4), bk)

    elif symbol == "double_bend_left":
        # Official UN Vienna Annex 3 A,1c: reverse-N double bend with V-notch tail & flush pointed tip
        a1 = arc_points(54.7, 62.5, 4.3, 0.0, -125.0, steps=18)
        a2 = arc_points(45.3, 58.6, 4.3, 55.0, 180.0, steps=18)
        pts = [(59.0, 76.0)] + a1 + a2 + [(41.0, 44.5)]
        c.poly(ribbon_polygon(pts, width=7.2, tip_len=3.2, notch_len=3.2), bk)

    elif symbol == "road_narrows":
        c.stroke_polyline([(36.0, 77.0), (36.0, 62.0), (43.5, 52.0), (43.5, 40.0)], bk, 5.2, round_caps=False)
        c.stroke_polyline([(64.0, 77.0), (64.0, 62.0), (56.5, 52.0), (56.5, 40.0)], bk, 5.2, round_caps=False)

    elif symbol == "uneven_road":
        pts = [
            (28.0, 74.0), (33.0, 64.0), (38.0, 60.0), (43.0, 64.0),
            (50.0, 71.0), (57.0, 64.0), (62.0, 60.0), (67.0, 64.0), (72.0, 74.0),
        ]
        c.poly(pts + [(72.0, 77.0), (28.0, 77.0)], bk)

    elif symbol == "pedestrian_warn":
        c.circle(51.5, 41.5, 4.2, bk)
        c.stroke_polyline([(51.0, 47.0), (49.5, 59.0)], bk, 5.4)
        c.stroke_polyline([(50.5, 49.0), (43.0, 55.5)], bk, 3.6)
        c.stroke_polyline([(50.5, 49.0), (57.5, 55.0)], bk, 3.6)
        c.stroke_polyline([(49.5, 59.0), (43.5, 72.0)], bk, 4.2)
        c.stroke_polyline([(49.5, 59.0), (56.5, 72.0)], bk, 4.2)
        for sx in (32.0, 44.5, 57.0):
            c.poly(rounded_rect_points(sx, 74.5, 9.5, 3.8, 1.0), bk)

    elif symbol == "roadworks":
        c.circle(52.0, 41.0, 4.0, bk)
        c.stroke_polyline([(52.0, 46.5), (56.0, 58.0)], bk, 5.2)
        c.stroke_polyline([(56.0, 58.0), (52.0, 72.0)], bk, 4.2)
        c.stroke_polyline([(56.0, 58.0), (63.5, 72.0)], bk, 4.2)
        c.stroke_polyline([(52.0, 49.5), (43.0, 58.0)], bk, 3.8)
        c.stroke_polyline([(41.0, 56.0), (49.0, 73.0)], bk, 3.0)
        c.poly([(29.0, 75.5), (37.5, 62.5), (46.0, 75.5)], bk)

    elif symbol == "traffic_signals":
        c.poly(rounded_rect_points(42.5, 37.0, 15.0, 39.0, 3.5), bk)
        c.circle(50.0, 44.5, 4.6, rd)
        c.circle(50.0, 56.5, 4.6, am)
        c.circle(50.0, 68.5, 4.6, gn)

    elif symbol == "two_way":
        # Annex 3 A,23 (right-hand traffic): left arrow DOWN, right arrow UP
        c.poly(arrow_polygon((41.5, 42.0), (41.5, 76.0), 5.2, 13.5, 11.0), bk)
        c.poly(arrow_polygon((58.5, 76.0), (58.5, 42.0), 5.2, 13.5, 11.0), bk)

    elif symbol == "crossroads":
        c.stroke_polyline([(37.0, 46.0), (63.0, 72.0)], bk, 7.2, round_caps=False)
        c.stroke_polyline([(63.0, 46.0), (37.0, 72.0)], bk, 7.2, round_caps=False)

    elif symbol == "priority_crossroads":
        # Official Annex 3 A,19a: bold main road with flush pointed tip & V-notch tail
        c.poly([(45.5, 76.5), (45.5, 46.5), (50.0, 39.5), (54.5, 46.5), (54.5, 76.5), (50.0, 72.5)], bk)
        c.poly(rounded_rect_points(34.5, 57.5, 31.0, 5.4, 0.6), bk)

    elif symbol == "priority_side_right":
        c.poly([(45.5, 76.5), (45.5, 46.5), (50.0, 39.5), (54.5, 46.5), (54.5, 76.5), (50.0, 72.5)], bk)
        c.poly(rounded_rect_points(50.0, 57.5, 15.5, 5.4, 0.6), bk)

    elif symbol == "priority_side_left":
        c.poly([(45.5, 76.5), (45.5, 46.5), (50.0, 39.5), (54.5, 46.5), (54.5, 76.5), (50.0, 72.5)], bk)
        c.poly(rounded_rect_points(34.5, 57.5, 15.5, 5.4, 0.6), bk)

    elif symbol == "roundabout_warn":
        # Counter-clockwise arrows for right-hand traffic
        r = 12.5
        cy = 61.5
        for start in (35, 155, 275):
            pts = arc_points(50.0, cy, r, start, start - 75, steps=12)
            c.stroke_polyline(pts, bk, 4.2, round_caps=False)
            p_end, p_prev = pts[-1], pts[-2]
            dx, dy = p_end[0] - p_prev[0], p_end[1] - p_prev[1]
            L = math.hypot(dx, dy)
            tip = (p_end[0] + dx / L * 4.0, p_end[1] + dy / L * 4.0)
            c.poly(arrow_polygon(p_prev, tip, 1.0, 10.5, 7.5), bk)

    elif symbol in ("countdown_3", "countdown_2", "countdown_1"):
        # 1x3 canvas (100x300): Annex 3 A,29a-c red diagonal stripes sloping down-right (\)
        count = int(symbol[-1])
        ys = [82.0, 150.0, 218.0] if count == 3 else ([116.0, 184.0] if count == 2 else [150.0])
        for cy in ys:
            c.poly(
                [(7.0, cy - 34.0), (93.0, cy + 6.0), (93.0, cy + 34.0), (7.0, cy - 6.0)],
                rd,
            )

    elif symbol in ("motorway_countdown_3", "motorway_countdown_2", "motorway_countdown_1"):
        # 1x3 canvas (100x300): top distance text + white diagonal stripes
        count = int(symbol[-1])
        txt = spec.get("text", f"{count * 100}m")
        c.text(50.0, 38.0, txt, 24.0, wh, font_style="narrow")
        ys = [114.0, 176.0, 238.0] if count == 3 else ([145.0, 207.0] if count == 2 else [176.0])
        for cy in ys:
            c.poly(
                [(9.5, cy + 5.0), (90.5, cy - 31.0), (90.5, cy - 5.0), (9.5, cy + 31.0)],
                wh,
            )

    # --- B: Priority symbols ---
    elif symbol == "end_priority_slash":
        outer = [(50.0, 2.0), (98.0, 50.0), (50.0, 98.0), (2.0, 50.0)]
        clip_d = rounded_polygon_points(inset_convex_polygon(outer, 2.0), 3.8)
        for off in (-7.0, 0.0, 7.0):
            draw_clipped_slash(c, (0.0 + off, 100.0 + off), (100.0 + off, 0.0 + off), 3.6, bk, clip_d)

    elif symbol == "priority_oncoming":
        # Official Annex 3 B,5: left arrow BLACK DOWN (priority), right arrow RED UP (yield)
        c.poly(arrow_polygon((37.0, 27.0), (37.0, 73.0), 8.2, 19.5, 14.5), bk)
        c.poly(arrow_polygon((63.0, 73.0), (63.0, 27.0), 7.5, 18.0, 14.0), rd)

    elif symbol == "priority_over_oncoming":
        c.poly(arrow_polygon((36.0, 27.0), (36.0, 73.0), 8.0, 19.0, 14.0), rd)
        c.poly(arrow_polygon((64.0, 73.0), (64.0, 27.0), 8.5, 20.0, 15.0), wh)

    # --- C: Prohibitory symbols ---
    elif symbol == "no_entry_bar":
        c.poly(rounded_rect_points(14.0, 41.0, 72.0, 18.0, 2.5), wh)

    elif symbol == "height_limit":
        c.poly([(41.0, 13.5), (59.0, 13.5), (50.0, 26.5)], bk)
        c.poly([(41.0, 86.5), (59.0, 86.5), (50.0, 73.5)], bk)
        c.text(50.0, 50.5, spec.get("text", "4.5m"), 26.0, bk, font_style="narrow")

    elif symbol == "turn_left_prohibit":
        # Official Annex 3 C,11a: smooth bent ribbon with V-notch tail & flush pointed tip
        pts = [(61.0, 75.5)] + arc_points(48.0, 56.0, 13.0, 0.0, -90.0, steps=18) + [(30.0, 43.0)]
        c.poly(ribbon_polygon(pts, width=10.5, tip_len=4.5, notch_len=4.5), bk)
        draw_clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circle_polygon(50.0, 50.0, 39.5))

    elif symbol == "turn_right_prohibit":
        # Official Annex 3 C,11b: exact mirror of C,11a
        pts = [(39.0, 75.5)] + arc_points(52.0, 56.0, 13.0, 180.0, 270.0, steps=18) + [(70.0, 43.0)]
        c.poly(ribbon_polygon(pts, width=10.5, tip_len=4.5, notch_len=4.5), bk)
        draw_clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circle_polygon(50.0, 50.0, 39.5))

    elif symbol == "u_turn_prohibit":
        # Official Annex 3 C,12: smooth U-ribbon with V-notch tail & flush pointed tip
        pts = [(63.5, 74.0)] + arc_points(50.0, 42.0, 13.5, 0.0, -180.0, steps=24) + [(36.5, 67.5)]
        c.poly(ribbon_polygon(pts, width=10.2, tip_len=4.5, notch_len=4.5), bk)
        draw_clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circle_polygon(50.0, 50.0, 39.5))

    elif symbol == "no_overtaking":
        draw_car_silhouette(c, 35.0, 50.0, 1.0, rd)
        draw_car_silhouette(c, 65.0, 50.0, 1.0, bk)

    elif symbol == "derestrict_stripes":
        clip_c = circle_polygon(50.0, 50.0, 45.4)
        for off in (-8.5, -3.0, 2.5, 8.0):
            draw_clipped_slash(c, (0.0 + off, 100.0 + off), (100.0 + off, 0.0 + off), 3.2, bk, clip_c)

    elif symbol == "derestrict_speed":
        txt = spec.get("text", "50")
        fstyle = "narrow" if len(txt) >= 3 else "bold"
        fsize = 36.0 if len(txt) >= 3 else 41.0
        c.text(50.0, 51.0, txt, fsize, gr, font_style=fstyle)
        clip_c = circle_polygon(50.0, 50.0, 45.4)
        for off in (-8.5, -3.0, 2.5, 8.0):
            draw_clipped_slash(c, (0.0 + off, 100.0 + off), (100.0 + off, 0.0 + off), 3.0, bk, clip_c)

    elif symbol == "derestrict_overtaking":
        draw_car_silhouette(c, 35.0, 50.0, 0.95, gr)
        draw_car_silhouette(c, 65.0, 50.0, 0.95, gr)
        clip_c = circle_polygon(50.0, 50.0, 45.4)
        for off in (-8.5, -3.0, 2.5, 8.0):
            draw_clipped_slash(c, (0.0 + off, 100.0 + off), (100.0 + off, 0.0 + off), 3.0, bk, clip_c)

    elif symbol == "slash_single":
        c.stroke_polyline([(21.0, 21.0), (79.0, 79.0)], rd, 9.5, round_caps=False)

    elif symbol == "slash_cross":
        c.stroke_polyline([(21.0, 21.0), (79.0, 79.0)], rd, 9.5, round_caps=False)
        c.stroke_polyline([(79.0, 21.0), (21.0, 79.0)], rd, 9.5, round_caps=False)

    # --- D: Mandatory symbols ---
    elif symbol == "arrow_up_white":
        c.poly(arrow_polygon((50.0, 80.0), (50.0, 19.0), 11.5, 30.0, 22.0), wh)

    elif symbol == "arrow_right_white":
        c.poly(arrow_polygon((20.0, 50.0), (81.0, 50.0), 11.5, 30.0, 22.0), wh)

    elif symbol == "arrow_left_white":
        c.poly(arrow_polygon((80.0, 50.0), (19.0, 50.0), 11.5, 30.0, 22.0), wh)

    elif symbol == "arrow_down_right_white":
        c.poly(arrow_polygon((29.0, 29.0), (73.0, 73.0), 11.5, 30.0, 22.0), wh)

    elif symbol == "roundabout_white":
        # Counter-clockwise arrows for right-hand traffic
        r = 22.5
        for start in (20, 140, 260):
            pts = arc_points(50.0, 50.0, r, start, start - 76, steps=16)
            c.stroke_polyline(pts, wh, 6.8, round_caps=False)
            p_end, p_prev = pts[-1], pts[-2]
            dx, dy = p_end[0] - p_prev[0], p_end[1] - p_prev[1]
            L = math.hypot(dx, dy)
            tip = (p_end[0] + dx / L * 6.0, p_end[1] + dy / L * 6.0)
            c.poly(arrow_polygon(p_prev, tip, 1.0, 16.5, 11.5), wh)

    # --- E: Special regulation symbols ---
    elif symbol == "one_way_up":
        c.poly(arrow_polygon((50.0, 83.0), (50.0, 17.0), 13.0, 34.0, 24.0), wh)

    elif symbol == "one_way_right":
        c.poly(arrow_polygon((16.0, 50.0), (84.0, 50.0), 11.5, 28.0, 21.0), wh)

    elif symbol in ("motorway", "motorway_end"):
        c.poly([(23.0, 84.0), (42.0, 20.0), (47.5, 20.0), (43.5, 84.0)], wh)
        c.poly([(77.0, 84.0), (58.0, 20.0), (52.5, 20.0), (56.5, 84.0)], wh)
        c.poly(rounded_rect_points(18.0, 41.0, 64.0, 9.5, 1.5), wh)
        c.poly(rounded_rect_points(21.0, 49.0, 7.5, 12.0, 1.0), wh)
        c.poly(rounded_rect_points(71.5, 49.0, 7.5, 12.0, 1.0), wh)
        if symbol == "motorway_end":
            clip_sq = rounded_rect_points(8.8, 8.8, 82.4, 82.4, 3.5)
            draw_clipped_slash(c, (0.0, 100.0), (100.0, 0.0), 9.5, rd, clip_sq)

    elif symbol in ("expressway_car", "expressway_car_end"):
        # Clean large white car front silhouette on blue square
        c.poly(rounded_rect_points(22.0, 45.0, 56.0, 24.0, 5.0), wh)
        c.poly([(28.0, 46.0), (35.0, 26.0), (65.0, 26.0), (72.0, 46.0)], wh)
        # Windshield cutout
        c.poly([(33.0, 45.0), (38.0, 31.0), (62.0, 31.0), (67.0, 45.0)], bl)
        # Headlights
        c.circle(32.0, 56.5, 4.5, bl)
        c.circle(68.0, 56.5, 4.5, bl)
        # Wheels
        c.poly(rounded_rect_points(26.0, 67.0, 11.0, 12.0, 2.0), wh)
        c.poly(rounded_rect_points(63.0, 67.0, 11.0, 12.0, 2.0), wh)
        if symbol == "expressway_car_end":
            clip_sq = rounded_rect_points(8.8, 8.8, 82.4, 82.4, 3.5)
            draw_clipped_slash(c, (0.0, 100.0), (100.0, 0.0), 9.5, rd, clip_sq)

    elif symbol in ("town_skyline", "town_skyline_end"):
        # 2x1 canvas (200x100): stylized European town skyline + label
        base_y = 75.0
        c.poly(rounded_rect_points(16.0, base_y - 3.0, 168.0, 3.5, 1.0), bk)
        # Houses + church spire on left/right
        c.poly([(24.0, base_y), (24.0, 56.0), (38.0, 46.0), (52.0, 56.0), (52.0, base_y)], bk)
        c.poly([(55.0, base_y), (55.0, 50.0), (70.0, 50.0), (70.0, base_y)], bk)
        c.poly([(74.0, base_y), (74.0, 44.0), (81.0, 26.0), (88.0, 44.0), (88.0, base_y)], bk)
        c.poly([(114.0, base_y), (114.0, 52.0), (132.0, 52.0), (132.0, base_y)], bk)
        c.poly([(136.0, base_y), (136.0, 57.0), (150.0, 46.0), (164.0, 57.0), (164.0, base_y)], bk)
        # Town name above/center-right
        txt = spec.get("text", "CITY")
        c.text(135.0, 34.0, txt, 21.0, bk, font_style="bold")
        if symbol == "town_skyline_end":
            clip_r = rounded_rect_points(5.8, 15.8, 188.4, 68.4, 4.5)
            draw_clipped_slash(c, (0.0, 86.0), (200.0, 14.0), 9.0, rd, clip_r)

    elif symbol == "zone_speed":
        c.text(50.0, 19.0, "ZONE", 18.0, bk, font_style="narrow")
        c.ring(50.0, 58.0, 26.5, 20.0, rd, wh)
        c.text(50.0, 58.5, spec.get("text", "30"), 23.0, bk, font_style="bold")

    elif symbol == "zone_speed_end":
        c.text(50.0, 19.0, "ZONE", 18.0, gr, font_style="narrow")
        c.ring(50.0, 58.0, 26.5, 20.0, gr, wh)
        c.text(50.0, 58.5, spec.get("text", "30"), 23.0, gr, font_style="bold")
        clip_z = rounded_rect_points(15.2, 5.2, 69.6, 89.6, 3.5)
        for off in (-7.0, 0.0, 7.0):
            draw_clipped_slash(c, (0.0 + off, 108.0 + off), (100.0 + off, -8.0 + off), 3.0, bk, clip_z)

    elif symbol == "zone_no_parking":
        c.text(50.0, 19.0, "ZONE", 18.0, bk, font_style="narrow")
        c.ring(50.0, 58.0, 26.5, 20.0, rd, bl)
        draw_clipped_slash(c, (24.0, 32.0), (76.0, 84.0), 6.2, rd, circle_polygon(50.0, 58.0, 22.0))

    elif symbol == "crosswalk_e12":
        tri = [(50.0, 15.0), (85.0, 81.0), (15.0, 81.0)]
        c.poly(rounded_polygon_points(tri, 2.5), wh)
        c.circle(51.5, 42.0, 4.0, bk)
        c.stroke_polyline([(51.0, 47.0), (49.5, 58.0)], bk, 5.0)
        c.stroke_polyline([(50.5, 49.0), (43.5, 55.0)], bk, 3.4)
        c.stroke_polyline([(50.5, 49.0), (57.0, 54.5)], bk, 3.4)
        c.stroke_polyline([(49.5, 58.0), (44.0, 69.5)], bk, 4.0)
        c.stroke_polyline([(49.5, 58.0), (56.0, 69.5)], bk, 4.0)
        for sx in (31.0, 44.5, 58.0):
            c.poly(rounded_rect_points(sx, 73.0, 10.0, 4.2, 0.8), bk)

    # --- F: Facilities & services symbols ---
    elif symbol == "first_aid":
        c.poly(rounded_rect_points(43.5, 22.0, 13.0, 36.0, 1.5), rd)
        c.poly(rounded_rect_points(32.0, 33.5, 36.0, 13.0, 1.5), rd)

    elif symbol == "hospital":
        c.text(50.0, 56.0, "H", 54.0, wh, font_style="bold")
        c.poly(rounded_rect_points(64.0, 17.0, 18.0, 18.0, 2.5), wh)
        c.poly(rounded_rect_points(70.5, 19.5, 5.0, 13.0, 0.8), rd)
        c.poly(rounded_rect_points(66.5, 23.5, 13.0, 5.0, 0.8), rd)

    elif symbol == "fuel":
        c.poly(rounded_rect_points(33.0, 20.0, 24.0, 39.0, 3.0), bk)
        c.poly(rounded_rect_points(37.5, 24.5, 15.0, 12.0, 1.5), wh)
        c.poly(rounded_rect_points(30.0, 57.5, 30.0, 4.5, 1.0), bk)
        c.stroke_polyline([(57.0, 29.0), (65.5, 33.5), (65.5, 53.0), (60.0, 53.0)], bk, 3.6)

    elif symbol == "ev_charging":
        bolt = [(54.0, 18.0), (37.0, 43.0), (49.0, 43.0), (45.0, 62.0), (63.0, 37.0), (51.0, 37.0)]
        c.poly(bolt, gn)

    elif symbol == "emergency_exit":
        c.poly(rounded_rect_points(19.0, 29.0, 25.0, 42.0, 2.0), wh)
        c.poly(rounded_rect_points(24.0, 34.0, 15.0, 37.0, 1.0), gn)
        c.poly(arrow_polygon((49.0, 50.0), (82.0, 50.0), 8.5, 22.0, 15.0), wh)

    # --- G: Direction / indication symbols ---
    elif symbol == "no_through_road":
        c.poly(rounded_rect_points(43.5, 33.0, 13.0, 51.0, 1.5), wh)
        c.poly(rounded_rect_points(27.0, 19.0, 46.0, 14.5, 2.0), rd)

    elif symbol == "gantry_3lane":
        # 3x1 canvas (300x100) overhead highway gantry sign
        # Route shield badge (top-left)
        c.poly(rounded_rect_points(22.0, 19.0, 34.0, 22.0, 3.5), wh)
        c.poly(rounded_rect_points(24.0, 21.0, 30.0, 18.0, 2.2), gn)
        c.text(39.0, 30.2, "E1", 13.5, wh, font_style="bold")
        # Destinations
        c.text(132.0, 30.5, "CITY CENTER", 21.0, wh, font_style="narrow")
        # Vertical lane divider line
        c.poly(rounded_rect_points(204.0, 16.0, 3.0, 68.0, 1.0), wh)
        # Right exit destination
        c.text(248.0, 29.5, "EXIT 12", 18.0, wh, font_style="narrow")
        # 2 downward lane arrows (left/center lanes) + 1 exit-right arrow
        c.poly(arrow_polygon((68.0, 50.0), (68.0, 82.0), 7.0, 18.0, 13.0), wh)
        c.poly(arrow_polygon((148.0, 50.0), (148.0, 82.0), 7.0, 18.0, 13.0), wh)
        c.poly(arrow_polygon((234.0, 76.0), (266.0, 52.0), 7.0, 18.0, 13.0), wh)

    elif symbol == "chevron_right":
        fg = bk if spec["template"].endswith("_yellow") else wh
        c.poly(chevron_polygon(52.0, 50.0, 56.0, 68.0, 22.0, "right"), fg)

    elif symbol == "chevron_left":
        fg = bk if spec["template"].endswith("_yellow") else wh
        c.poly(chevron_polygon(48.0, 50.0, 56.0, 68.0, 22.0, "left"), fg)

    elif symbol == "chevron_both":
        # 2x1 canvas (200x100): opposing chevrons
        fg = bk if spec["template"].endswith("_yellow") else wh
        for cx in (32.0, 64.0):
            c.poly(chevron_polygon(cx, 50.0, 28.0, 42.0, 12.0, "left"), fg)
        for cx in (136.0, 168.0):
            c.poly(chevron_polygon(cx, 50.0, 28.0, 42.0, 12.0, "right"), fg)

    # --- H: Additional panel symbols ---
    elif symbol == "length_arrows":
        y0 = panel_y_offset(align, h=52.0, pad=2.0)
        cy = y0 + 26.0
        c.poly(arrow_polygon((16.0, cy + 14.5), (16.0, cy - 14.5), 4.0, 10.5, 8.5), bk)
        c.poly(arrow_polygon((84.0, cy + 14.5), (84.0, cy - 14.5), 4.0, 10.5, 8.5), bk)

    elif symbol == "panel_arrow_left":
        y0 = panel_y_offset(align, h=52.0, pad=2.0)
        cy = y0 + 26.0
        c.poly(arrow_polygon((80.0, cy), (20.0, cy), 9.0, 23.0, 17.0), bk)

    elif symbol == "panel_arrow_right":
        y0 = panel_y_offset(align, h=52.0, pad=2.0)
        cy = y0 + 26.0
        c.poly(arrow_polygon((20.0, cy), (80.0, cy), 9.0, 23.0, 17.0), bk)

    elif symbol == "panel_arrow_both":
        y0 = panel_y_offset(align, h=52.0, pad=2.0)
        cy = y0 + 26.0
        c.poly(arrow_polygon((50.0, cy), (16.0, cy), 8.0, 20.0, 14.0), bk)
        c.poly(arrow_polygon((50.0, cy), (84.0, cy), 8.0, 20.0, 14.0), bk)

    elif symbol == "panel_arrow_up":
        c.poly(arrow_polygon((50.0, 82.0), (50.0, 18.0), 8.5, 22.0, 17.0), bk)

    elif symbol == "panel_arrow_down":
        c.poly(arrow_polygon((50.0, 18.0), (50.0, 82.0), 8.5, 22.0, 17.0), bk)

    elif symbol == "panel_arrow_updown":
        c.poly(arrow_polygon((50.0, 50.0), (50.0, 14.0), 7.5, 20.0, 14.5), bk)
        c.poly(arrow_polygon((50.0, 50.0), (50.0, 86.0), 7.5, 20.0, 14.5), bk)

    elif symbol in ("priority_turn_cross_left", "priority_turn_cross_right", "priority_turn_t_left", "priority_turn_t_right"):
        # Official Annex 3 H,8: smooth curved priority road + disconnected thin side roads
        is_left = symbol.endswith("_left")
        is_cross = "_cross_" in symbol
        if is_cross:
            c.poly(rounded_rect_points(46.5, 16.0, 7.0, 20.0, 1.0), bk)
        if is_left:
            c.poly(rounded_rect_points(64.0, 46.5, 20.0, 7.0, 1.0), bk)
            pts = [(50.0, 84.0)] + arc_points(34.0, 66.0, 16.0, 0.0, -90.0, steps=18) + [(16.0, 50.0)]
            c.poly(ribbon_polygon(pts, width=15.0), bk)
        else:
            c.poly(rounded_rect_points(16.0, 46.5, 20.0, 7.0, 1.0), bk)
            pts = [(50.0, 84.0)] + arc_points(66.0, 66.0, 16.0, 180.0, 270.0, steps=18) + [(84.0, 50.0)]
            c.poly(ribbon_polygon(pts, width=15.0), bk)

    else:
        helpers = {
            "rounded_rect_points": rounded_rect_points,
            "arrow_polygon": arrow_polygon,
            "arc_points": arc_points,
            "ribbon_polygon": ribbon_polygon,
            "draw_car_silhouette": draw_car_silhouette,
            "panel_y_offset": panel_y_offset,
            "circle_polygon": circle_polygon,
            "draw_clipped_slash": draw_clipped_slash,
        }
        if not draw_extended_symbol(c, symbol, pal, spec, opts, helpers):
            raise ValueError(f"Unknown symbol: {symbol}")



def fit_ops_inside_warning_triangle(ops: List[Dict[str, Any]], margin: float = 4.2) -> None:
    """Uniformly scale symbol ops around the inner triangle incenter so zero pixels touch the red border."""
    if not ops:
        return
    outer = equilateral_triangle_up(50.0, 7.0, 96.0)
    safe = inset_convex_polygon(outer, 9.8 + margin)
    cx = sum(pt[0] for pt in safe) / 3.0
    cy = sum(pt[1] for pt in safe) / 3.0

    # Outward unit normals and signed distance r_in from incenter to each edge
    edges: List[Tuple[float, float, float]] = []
    for i in range(3):
        x1, y1 = safe[i]
        x2, y2 = safe[(i + 1) % 3]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        # Candidate normal
        nx, ny = dy / L, -dx / L
        # Ensure normal points outward (away from incenter)
        dist = (x1 - cx) * nx + (y1 - cy) * ny
        if dist < 0:
            nx, ny = -nx, -ny
            dist = -dist
        edges.append((nx, ny, dist))

    max_ratio = 0.0
    for op in ops:
        t = op["type"]
        if t == "poly":
            for x, y in op["points"]:
                for nx, ny, dist in edges:
                    proj = (x - cx) * nx + (y - cy) * ny
                    if proj > 0:
                        max_ratio = max(max_ratio, proj / dist)
        elif t == "circle":
            x, y, r = op["cx"], op["cy"], op["r"]
            for nx, ny, dist in edges:
                proj = (x - cx) * nx + (y - cy) * ny + r
                if proj > 0:
                    max_ratio = max(max_ratio, proj / dist)
        elif t == "text":
            x, y, sz = op["cx"], op["cy"], op["size"]
            hw = sz * 0.36 * max(1, len(op["content"]))
            hh = sz * 0.45
            for px, py in [(x - hw, y - hh), (x + hw, y - hh), (x + hw, y + hh), (x - hw, y + hh)]:
                for nx, ny, dist in edges:
                    proj = (px - cx) * nx + (py - cy) * ny
                    if proj > 0:
                        max_ratio = max(max_ratio, proj / dist)

    if max_ratio <= 1.0:
        return

    s = 1.0 / max_ratio
    for op in ops:
        t = op["type"]
        if t == "poly":
            op["points"] = [(cx + (x - cx) * s, cy + (y - cy) * s) for x, y in op["points"]]
        elif t == "circle":
            op["cx"] = cx + (op["cx"] - cx) * s
            op["cy"] = cy + (op["cy"] - cy) * s
            op["r"] = op["r"] * s
        elif t == "text":
            op["cx"] = cx + (op["cx"] - cx) * s
            op["cy"] = cy + (op["cy"] - cy) * s
            op["size"] = op["size"] * s


# ---------------------------------------------------------------------------
# Sign builder (Template + Symbol + Text)
# ---------------------------------------------------------------------------
def build_sign(spec: Dict[str, Any], pal: Dict[str, str], opts: Dict[str, Any]) -> SignCanvas:
    tiles = spec.get("tiles", [1, 1])
    c = SignCanvas(tiles_w=int(tiles[0]), tiles_h=int(tiles[1]))
    tpl = spec["template"]
    draw_template(c, tpl, pal, opts, spec)

    sym_start = len(c.ops)
    sym = spec.get("symbol")
    if sym:
        draw_symbol(c, sym, pal, spec, opts)
        if tpl == "warning_triangle":
            fit_ops_inside_warning_triangle(c.ops[sym_start:], margin=4.2)

    txt = spec.get("text")
    # Symbols that render their own integrated text
    self_text_syms = {
        "height_limit", "width_limit", "weight_limit", "axle_weight_limit", "length_limit", "min_distance",
        "steep_descent", "steep_ascent", "steep_descent_mc", "steep_ascent_mc", "derestrict_speed", "end_min_speed", "end_advisory_speed",
        "town_skyline", "town_skyline_end", "zone_speed", "zone_speed_end", "river_sign",
        "motorway_countdown_3", "motorway_countdown_2", "motorway_countdown_1",
    }
    if txt and sym not in self_text_syms:
        align = spec.get("align", opts.get("additional_align", "top"))
        if tpl == "stop_octagon":
            c.text(50.0, 51.0, txt, 28.0, pal["white"], font_style="narrow")
        elif tpl == "prohibitory_circle":
            font_style = "narrow" if len(txt) >= 3 else "bold"
            size = 37.0 if len(txt) >= 3 else 42.0
            c.text(50.0, 51.0, txt, size, pal["black"], font_style=font_style)
        elif tpl == "mandatory_circle":
            color = pal[spec.get("text_color", "white")]
            font_style = "narrow" if len(txt) >= 3 else "bold"
            size = 37.0 if len(txt) >= 3 else 41.0
            c.text(50.0, 51.0, txt, size, color, font_style=font_style)
        elif tpl == "special_square":
            color = pal[spec.get("text_color", "white")]
            fstyle = "narrow" if len(txt) >= 3 else "bold"
            default_sz = 38.0 if len(txt) >= 3 else 46.0
            size = float(spec.get("text_size", default_sz))
            c.text(50.0, 51.0, txt, size, color, font_style=fstyle)
        elif tpl.startswith("direction_arrow_wide_"):
            parts = tpl.split("_")
            side, bg_key = parts[3], parts[4]
            color = pal["black"] if bg_key in ("white", "yellow") else pal["white"]
            cx = 92.0 if side == "right" else 108.0
            size = 28.0 if len(txt) <= 6 else 24.0
            c.text(cx, 50.5, txt, size, color, font_style="bold")
        elif tpl.startswith("route_shield_"):
            bg_key = tpl.rsplit("_", 1)[-1]
            color = pal["black"] if bg_key == "yellow" else pal["white"]
            c.text(50.0, 50.5, txt, 33.0 if len(txt) <= 2 else 26.0, color, font_style="bold")
        elif tpl in ("additional_panel", "additional_panel_blue", "additional_panel_yellow"):
            y0 = panel_y_offset(align, h=52.0, pad=2.0)
            cy = y0 + 26.5
            color = pal["white"] if tpl == "additional_panel_blue" else pal["black"]
            size = 20.5 if sym == "length_arrows" else 24.5
            c.text(50.0, cy, txt, size, color, font_style="narrow")
        else:
            color = pal[spec.get("text_color", "black")]
            c.text(c.width_u / 2.0, c.height_u / 2.0 + 0.5, txt, float(spec.get("text_size", 26.0)), color, font_style="bold")

    return c


# ---------------------------------------------------------------------------
# Aluminum backplates (one per distinct silhouette, Chinese names)
# ---------------------------------------------------------------------------
def build_backplates(pal: Dict[str, str], opts: Dict[str, Any]) -> Dict[str, SignCanvas]:
    fill = pal["back_fill"]
    edge = pal["back_stroke"]
    align = opts.get("additional_align", "top")
    backs: Dict[str, SignCanvas] = {}

    def make_poly_back(name: str, verts: Sequence[Point], r: float, tw: int = 1, th: int = 1) -> None:
        c = SignCanvas(tiles_w=tw, tiles_h=th)
        c.poly(rounded_polygon_points(verts, r), edge)
        c.poly(rounded_polygon_points(inset_convex_polygon(verts, 2.8), max(1.0, r - 1.5)), fill)
        backs[name] = c

    make_poly_back("背面鋁板_正三角形", equilateral_triangle_up(50.0, 7.0, 96.0), 5.5)
    make_poly_back("背面鋁板_倒三角形", equilateral_triangle_down(50.0, 10.0, 96.0), 5.5)
    make_poly_back("背面鋁板_八角形", regular_octagon(50.0, 50.0, 49.0), 2.2)
    make_poly_back("背面鋁板_菱形", [(50.0, 2.0), (98.0, 50.0), (50.0, 98.0), (2.0, 50.0)], 4.5)

    c_circ = SignCanvas()
    c_circ.ring(50.0, 50.0, 48.0, 45.2, edge, fill)
    backs["背面鋁板_圓形"] = c_circ

    make_poly_back("背面鋁板_正方形", [(3.0, 3.0), (97.0, 3.0), (97.0, 97.0), (3.0, 97.0)], 7.0)
    make_poly_back("背面鋁板_直矩形_服務與區域", [(12.0, 2.0), (88.0, 2.0), (88.0, 98.0), (12.0, 98.0)], 5.5)
    make_poly_back("背面鋁板_細長直立_直立附加", [(30.0, 2.0), (70.0, 2.0), (70.0, 98.0), (30.0, 98.0)], 4.0)
    make_poly_back("背面鋁板_倒數長條_128x384", [(2.0, 2.0), (98.0, 2.0), (98.0, 298.0), (2.0, 298.0)], 6.0, tw=1, th=3)
    make_poly_back("背面鋁板_路線盾牌", [(6.0, 20.0), (94.0, 20.0), (94.0, 80.0), (6.0, 80.0)], 9.0)

    y0 = panel_y_offset(align, h=52.0, pad=2.0)
    make_poly_back("背面鋁板_橫矩形_附加牌", [(2.0, y0), (98.0, y0), (98.0, y0 + 52.0), (2.0, y0 + 52.0)], 5.5)
    make_poly_back("背面鋁板_橫矩形_單行道", [(2.0, 23.0), (98.0, 23.0), (98.0, 77.0), (2.0, 77.0)], 6.0)
    make_poly_back("背面鋁板_中寬矩形_緊急出口", [(3.0, 15.0), (97.0, 15.0), (97.0, 85.0), (3.0, 85.0)], 6.0)

    # St. Andrew's cross backplate
    c_x = SignCanvas()
    for p1, p2 in [((10.0, 18.0), (90.0, 82.0)), ((90.0, 18.0), (10.0, 82.0))]:
        c_x.poly(thick_segment_poly(p1, p2, 21.0), edge)
    for p1, p2 in [((11.5, 19.2), (88.5, 80.8)), ((88.5, 19.2), (11.5, 80.8))]:
        c_x.poly(thick_segment_poly(p1, p2, 16.5), fill)
    backs["背面鋁板_平交道十字"] = c_x

    # Multi-tile backplates (2x1 and 3x1)
    make_poly_back("背面鋁板_寬矩形_256x128", [(2.0, 12.0), (198.0, 12.0), (198.0, 88.0), (2.0, 88.0)], 7.0, tw=2, th=1)
    make_poly_back("背面鋁板_雙向導標_256x128", [(2.0, 18.0), (198.0, 18.0), (198.0, 82.0), (2.0, 82.0)], 6.0, tw=2, th=1)
    make_poly_back("背面鋁板_右箭頭_256x128", [(2.0, 16.0), (164.0, 16.0), (198.0, 50.0), (164.0, 84.0), (2.0, 84.0)], 4.0, tw=2, th=1)
    make_poly_back("背面鋁板_左箭頭_256x128", [(198.0, 16.0), (36.0, 16.0), (2.0, 50.0), (36.0, 84.0), (198.0, 84.0)], 4.0, tw=2, th=1)
    make_poly_back("背面鋁板_門架大牌_384x128", [(2.0, 4.0), (298.0, 4.0), (298.0, 96.0), (2.0, 96.0)], 6.5, tw=3, th=1)
    make_poly_back("背面鋁板_預告大牌_256x128", [(2.0, 6.0), (198.0, 6.0), (198.0, 94.0), (2.0, 94.0)], 7.0, tw=2, th=1)
    make_poly_back("背面鋁板_直立大牌_128x256", [(3.0, 3.0), (97.0, 3.0), (97.0, 197.0), (3.0, 197.0)], 7.0, tw=1, th=2)
    return backs


# ---------------------------------------------------------------------------
# Visual contact sheet generator (supports 1x1, 2x1, 3x1 previews + CJK labels)
# ---------------------------------------------------------------------------
def build_preview_sheet(items: List[Tuple[str, Image.Image]], out_path: Path, cols: int = 8) -> None:
    cell_w, cell_h = 136, 124
    thumb_max_w, thumb_max_h = 116, 76
    pad = 18
    rows = math.ceil(len(items) / cols)
    w = cols * cell_w + pad * 2
    h = rows * cell_h + pad * 2 + 34

    sheet = Image.new("RGBA", (w, h), (34, 38, 44, 255))
    draw = ImageDraw.Draw(sheet)

    cjk_font_path = resolve_font_path("cjk") or resolve_font_path("bold")
    font = ImageFont.truetype(cjk_font_path, 11) if cjk_font_path else ImageFont.load_default()
    title_font = ImageFont.truetype(cjk_font_path, 17) if cjk_font_path else font
    draw.text(
        (pad, 10),
        f"維也納公約 Minecraft 地圖繪交通標誌預覽（共 {len(items)} 張，128px 倍數）",
        fill=(235, 238, 242, 255),
        font=title_font,
    )

    for idx, (label, im) in enumerate(items):
        r, col = divmod(idx, cols)
        x0 = pad + col * cell_w
        y0 = pad + 34 + r * cell_h

        # Fit thumbnail preserving aspect ratio
        iw, ih = im.size
        ratio = min(thumb_max_w / iw, thumb_max_h / ih)
        tw, th = max(1, int(round(iw * ratio))), max(1, int(round(ih * ratio)))
        bx = x0 + (cell_w - tw) // 2
        by = y0 + (thumb_max_h - th) // 2 + 4

        # Checkerboard behind thumbnail
        for cy in range(0, th, 8):
            for cx in range(0, tw, 8):
                c = (58, 63, 70, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (46, 50, 56, 255)
                draw.rectangle((bx + cx, by + cy, min(bx + cx + 7, bx + tw - 1), min(by + cy + 7, by + th - 1)), fill=c)

        thumb = im.resize((tw, th), Image.Resampling.LANCZOS)
        sheet.alpha_composite(thumb, (bx, by))

        # Size tag + Chinese label
        short_label = label if len(label) <= 13 else label[:12] + "…"
        draw.text((x0 + cell_w // 2, y0 + 92), short_label, fill=(225, 230, 236, 255), font=font, anchor="mm")
        draw.text((x0 + cell_w // 2, y0 + 107), f"{iw}×{ih}", fill=(140, 150, 165, 255), font=font, anchor="mm")

    sheet.save(out_path)


# ---------------------------------------------------------------------------
# Main CLI
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Vienna Convention SVG & Minecraft image2map PNG traffic signs.")
    parser.add_argument("--config", default="signs_config.json", help="Path to signs_config.json")
    parser.add_argument("--size", type=int, default=None, help="Base map tile size in px (default 128)")
    parser.add_argument("--warning-bg", choices=["white", "yellow"], default=None, help="A-class warning sign background")
    parser.add_argument("--prohibitory-bg", choices=["white", "yellow"], default=None, help="C-class prohibitory sign background")
    parser.add_argument("--motorway-bg", choices=["green", "blue"], default=None, help="E05/G01 motorway sign background")
    parser.add_argument("--additional-align", choices=["top", "center", "bottom"], default=None, help="Vertical alignment for H-class panels")
    parser.add_argument("--svg", action="store_true", help="Also export SVG vector files (off by default)")
    parser.add_argument("--clean", action="store_true", help="Remove old SVG/PNG files in output directories before generating")
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent
    cfg_path = (base_dir / args.config).resolve()
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    pal: Dict[str, str] = cfg["palette"]
    opts: Dict[str, Any] = dict(cfg["options"])
    if args.size is not None:
        opts["size"] = args.size
    if args.warning_bg is not None:
        opts["warning_bg"] = args.warning_bg
    if args.prohibitory_bg is not None:
        opts["prohibitory_bg"] = args.prohibitory_bg
    if args.motorway_bg is not None:
        opts["motorway_bg"] = args.motorway_bg
    if args.additional_align is not None:
        opts["additional_align"] = args.additional_align

    tile_size = int(opts["size"])
    ss = int(opts.get("supersample", 4))
    thresh = int(opts.get("alpha_threshold", 128))

    if args.clean:
        for folder in ["A", "B", "C", "D", "E", "F", "G", "H", "backplates"]:
            root_d = base_dir / folder
            if root_d.exists():
                for f in root_d.iterdir():
                    if f.is_file() and f.suffix in (".svg", ".png"):
                        f.unlink()
            for sub in ("svg", "png"):
                d = root_d / sub
                if d.exists():
                    for f in d.iterdir():
                        if f.is_file() and f.suffix in (".svg", ".png"):
                            f.unlink()
                    if sub == "png" or (sub == "svg" and not args.svg):
                        try:
                            d.rmdir()
                        except OSError:
                            pass

    preview_items: List[Tuple[str, Image.Image]] = []
    count_by_cat: Dict[str, int] = {}

    for spec in cfg["signs"]:
        cat = spec["category"]
        fname = make_chinese_filename(spec)
        out_dir = base_dir / cat
        out_dir.mkdir(parents=True, exist_ok=True)

        canvas = build_sign(spec, pal, opts)
        if args.svg:
            svg_dir = out_dir / "svg"
            svg_dir.mkdir(parents=True, exist_ok=True)
            (svg_dir / f"{fname}.svg").write_text(canvas.to_svg(), encoding="utf-8")
        png_img = canvas.to_png(tile_size=tile_size, supersample=ss, alpha_threshold=thresh)
        png_img.save(out_dir / f"{fname}.png")

        preview_items.append((fname, png_img))
        count_by_cat[cat] = count_by_cat.get(cat, 0) + 1

    # Generate matching aluminum backplates
    backs = build_backplates(pal, opts)
    back_dir = base_dir / "backplates"
    back_dir.mkdir(parents=True, exist_ok=True)

    for bname, bcanvas in backs.items():
        if args.svg:
            back_svg_dir = back_dir / "svg"
            back_svg_dir.mkdir(parents=True, exist_ok=True)
            (back_svg_dir / f"{bname}.svg").write_text(bcanvas.to_svg(), encoding="utf-8")
        bimg = bcanvas.to_png(tile_size=tile_size, supersample=ss, alpha_threshold=thresh)
        bimg.save(back_dir / f"{bname}.png")
        preview_items.append((bname, bimg))

    preview_path = base_dir / "preview_sheet.png"
    build_preview_sheet(preview_items, preview_path, cols=8)

    total_signs = sum(count_by_cat.values())
    summary = ", ".join(f"{k}:{v}" for k, v in sorted(count_by_cat.items()))
    print(f"Generated {total_signs} signs ({summary}) + {len(backs)} backplates (base tile {tile_size}px).")
    print(f"Preview sheet saved to: {preview_path}")


if __name__ == "__main__":
    main()
