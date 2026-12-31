"""
Extended Vienna Convention Templates & Pictograms
=================================================
Modular library of additional Vienna Convention (1968) templates and symbols
covering A01–A32, C01–C20, D01–D10, E01–E18, F01–F18, G01–G21, and H01–H09.
"""

from __future__ import annotations

import math
from typing import Any, Dict


# ---------------------------------------------------------------------------
# Reusable miniature pictograms (drawn at arbitrary cx, cy, scale)
# ---------------------------------------------------------------------------
def draw_bicycle(c: Any, cx: float, cy: float, s: float, color: str, bg: str) -> None:
    """Clean geometric bicycle silhouette centered at (cx, cy)."""
    r = 8.5 * s
    lx, rx = cx - 13.0 * s, cx + 13.0 * s
    wy = cy + 6.5 * s
    # Wheels
    c.ring(lx, wy, r, r * 0.62, color, bg)
    c.ring(rx, wy, r, r * 0.62, color, bg)
    # Frame
    w = 2.6 * s
    seat = (cx - 5.5 * s, cy - 6.5 * s)
    bb = (cx - 1.5 * s, wy)
    head = (cx + 8.5 * s, cy - 6.5 * s)
    c.stroke_polyline([(lx, wy), seat, head, bb, (lx, wy)], color, w)
    c.stroke_polyline([(rx, wy), head], color, w)
    # Handlebars & saddle
    c.stroke_polyline([(head[0] - 2.5 * s, head[1] - 3.5 * s), (head[0] + 4.0 * s, head[1] - 3.5 * s)], color, w)
    c.stroke_polyline([(head[0], head[1]), (head[0] + 1.0 * s, head[1] - 3.5 * s)], color, w)
    c.stroke_polyline([(seat[0] - 4.0 * s, seat[1] - 2.2 * s), (seat[0] + 3.0 * s, seat[1] - 2.2 * s)], color, w * 1.1)


def draw_truck(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rounded_rect: Any) -> None:
    """Side-profile cargo truck centered at (cx, cy)."""
    # Cargo box (left)
    c.poly(rounded_rect(cx - 21.0 * s, cy - 11.0 * s, 26.0 * s, 18.0 * s, 1.8 * s), color)
    # Cab (right)
    c.poly(rounded_rect(cx + 6.5 * s, cy - 6.5 * s, 13.5 * s, 13.5 * s, 2.0 * s), color)
    # Cab window cutout
    c.poly(rounded_rect(cx + 11.0 * s, cy - 4.2 * s, 6.8 * s, 5.5 * s, 0.8 * s), bg)
    # Chassis bar
    c.poly(rounded_rect(cx - 21.0 * s, cy + 5.5 * s, 41.0 * s, 3.0 * s, 0.8 * s), color)
    # Wheels
    c.circle(cx - 12.0 * s, cy + 10.0 * s, 4.6 * s, color)
    c.circle(cx - 12.0 * s, cy + 10.0 * s, 1.8 * s, bg)
    c.circle(cx + 12.5 * s, cy + 10.0 * s, 4.6 * s, color)
    c.circle(cx + 12.5 * s, cy + 10.0 * s, 1.8 * s, bg)


def draw_pedestrian(c: Any, cx: float, cy: float, s: float, color: str) -> None:
    """Walking pedestrian silhouette centered at (cx, cy)."""
    c.circle(cx + 1.0 * s, cy - 15.0 * s, 4.2 * s, color)
    c.stroke_polyline([(cx + 0.5 * s, cy - 9.5 * s), (cx - 0.8 * s, cy + 3.0 * s)], color, 5.5 * s)
    c.stroke_polyline([(cx, cy - 7.5 * s), (cx - 7.5 * s, cy - 0.5 * s)], color, 3.6 * s)
    c.stroke_polyline([(cx, cy - 7.5 * s), (cx + 7.5 * s, cy - 1.0 * s)], color, 3.6 * s)
    c.stroke_polyline([(cx - 0.8 * s, cy + 3.0 * s), (cx - 7.5 * s, cy + 16.5 * s)], color, 4.2 * s)
    c.stroke_polyline([(cx - 0.8 * s, cy + 3.0 * s), (cx + 6.5 * s, cy + 16.5 * s)], color, 4.2 * s)


def draw_snowflake(c: Any, cx: float, cy: float, r: float, color: str) -> None:
    """Crisp 6-arm snowflake centered at (cx, cy)."""
    w = max(2.2, r * 0.16)
    for k in range(6):
        ang = math.radians(k * 60.0)
        ex, ey = cx + r * math.cos(ang), cy + r * math.sin(ang)
        c.stroke_polyline([(cx, cy), (ex, ey)], color, w)
        # Small barbs
        bx, by = cx + r * 0.62 * math.cos(ang), cy + r * 0.62 * math.sin(ang)
        for da in (-40.0, 40.0):
            ba = math.radians(k * 60.0 + da)
            c.stroke_polyline([(bx, by), (bx + r * 0.30 * math.cos(ba), by + r * 0.30 * math.sin(ba))], color, w * 0.8)


def draw_bus(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rounded_rect: Any) -> None:
    """Front/side clean bus silhouette centered at (cx, cy)."""
    c.poly(rounded_rect(cx - 21.0 * s, cy - 11.0 * s, 42.0 * s, 20.0 * s, 3.0 * s), color)
    for wx in (-17.5, -6.5, 4.5):
        c.poly(rounded_rect(cx + wx * s, cy - 7.5 * s, 9.0 * s, 7.5 * s, 1.0 * s), bg)
    c.poly(rounded_rect(cx + 15.0 * s, cy - 7.5 * s, 4.2 * s, 11.5 * s, 0.8 * s), bg)
    c.circle(cx - 11.5 * s, cy + 10.0 * s, 4.5 * s, color)
    c.circle(cx - 11.5 * s, cy + 10.0 * s, 1.8 * s, bg)
    c.circle(cx + 11.5 * s, cy + 10.0 * s, 4.5 * s, color)
    c.circle(cx + 11.5 * s, cy + 10.0 * s, 1.8 * s, bg)


def draw_tram(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rounded_rect: Any) -> None:
    """Front-view tram with pantograph centered at (cx, cy)."""
    # Pantograph
    c.stroke_polyline(
        [(cx - 7.0 * s, cy - 19.0 * s), (cx + 7.0 * s, cy - 19.0 * s)], color, 2.2 * s
    )
    c.stroke_polyline(
        [(cx, cy - 11.0 * s), (cx - 5.5 * s, cy - 15.0 * s), (cx, cy - 19.0 * s), (cx + 5.5 * s, cy - 15.0 * s), (cx, cy - 11.0 * s)],
        color,
        1.8 * s,
    )
    # Body
    c.poly(rounded_rect(cx - 12.0 * s, cy - 11.0 * s, 24.0 * s, 26.0 * s, 3.5 * s), color)
    c.poly(rounded_rect(cx - 8.5 * s, cy - 7.5 * s, 17.0 * s, 10.5 * s, 1.5 * s), bg)
    c.circle(cx - 6.0 * s, cy + 8.5 * s, 2.4 * s, bg)
    c.circle(cx + 6.0 * s, cy + 8.5 * s, 2.4 * s, bg)
    # Rails
    c.stroke_polyline([(cx - 9.0 * s, cy + 15.5 * s), (cx - 14.0 * s, cy + 21.0 * s)], color, 2.4 * s)
    c.stroke_polyline([(cx + 9.0 * s, cy + 15.5 * s), (cx + 14.0 * s, cy + 21.0 * s)], color, 2.4 * s)


def draw_tunnel_arch(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rounded_rect: Any) -> None:
    """Tunnel portal arch + road perspective."""
    c.poly(rounded_rect(cx - 22.0 * s, cy - 14.0 * s, 44.0 * s, 34.0 * s, 3.0 * s), color)
    # Arch cutout (semicircle + lower rect)
    c.circle(cx, cy + 2.0 * s, 13.5 * s, bg)
    c.poly(rounded_rect(cx - 13.5 * s, cy + 2.0 * s, 27.0 * s, 18.5 * s, 0.5 * s), bg)
    # Perspective road inside arch
    c.poly([(cx - 11.0 * s, cy + 20.0 * s), (cx - 3.5 * s, cy + 6.0 * s), (cx + 3.5 * s, cy + 6.0 * s), (cx + 11.0 * s, cy + 20.0 * s)], color)


def draw_airplane(c: Any, cx: float, cy: float, s: float, color: str, angle_deg: float = -30.0) -> None:
    """Clean top-down airplane rotated by angle_deg."""
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def rot(x: float, y: float) -> tuple[float, float]:
        return (cx + (x * ca - y * sa) * s, cy + (x * sa + y * ca) * s)

    pts = [
        rot(0, -18),
        rot(3.0, -13),
        rot(3.0, -4),
        rot(18.0, 2),
        rot(18.0, 6),
        rot(3.0, 3),
        rot(2.5, 12),
        rot(8.5, 15.5),
        rot(8.5, 18),
        rot(0, 15.5),
        rot(-8.5, 18),
        rot(-8.5, 15.5),
        rot(-2.5, 12),
        rot(-3.0, 3),
        rot(-18.0, 6),
        rot(-18.0, 2),
        rot(-3.0, -4),
        rot(-3.0, -13),
    ]
    c.poly(pts, color)


def draw_wheelchair(c: Any, cx: float, cy: float, s: float, color: str, bg: str) -> None:
    """ISA accessibility wheelchair icon."""
    c.circle(cx - 2.0 * s, cy - 12.0 * s, 3.6 * s, color)
    c.stroke_polyline([(cx - 2.0 * s, cy - 7.0 * s), (cx - 2.0 * s, cy + 3.0 * s), (cx + 7.5 * s, cy + 3.0 * s), (cx + 11.5 * s, cy + 12.0 * s)], color, 3.4 * s)
    c.stroke_polyline([(cx - 2.0 * s, cy - 2.5 * s), (cx + 5.5 * s, cy - 2.5 * s)], color, 3.0 * s)
    c.ring(cx - 3.0 * s, cy + 6.5 * s, 8.2 * s, 5.2 * s, color, bg)


def draw_mc_horse_rider(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rr: Any) -> None:
    """Horse + rider silhouette for Minecraft mount signs."""
    c.poly(rr(cx - 16.0 * s, cy - 2.0 * s, 28.0 * s, 12.0 * s, 3.2 * s), color)
    c.stroke_polyline([(cx + 8.0 * s, cy + 1.0 * s), (cx + 16.0 * s, cy - 11.0 * s), (cx + 22.0 * s, cy - 8.0 * s)], color, 6.2 * s)
    c.stroke_polyline([(cx - 15.0 * s, cy + 1.0 * s), (cx - 20.0 * s, cy + 10.0 * s)], color, 3.0 * s)
    for lx in (-13.5, -7.5, 3.5, 9.0):
        c.stroke_polyline([(cx + lx * s, cy + 8.0 * s), (cx + lx * s, cy + 23.0 * s)], color, 3.6 * s)
    c.circle(cx - 3.0 * s, cy - 18.5 * s, 4.3 * s, color)
    c.stroke_polyline([(cx - 3.0 * s, cy - 13.0 * s), (cx - 3.0 * s, cy - 1.0 * s)], color, 5.8 * s)


def draw_mc_donkey_pack(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rr: Any) -> None:
    """Minecraft pack donkey/mule with long ears and iconic chest on its back."""
    c.poly(rr(cx - 17.0 * s, cy - 1.5 * s, 29.0 * s, 11.5 * s, 2.2 * s), color)
    c.stroke_polyline([(cx + 8.5 * s, cy + 1.0 * s), (cx + 15.5 * s, cy - 10.0 * s), (cx + 22.0 * s, cy - 7.0 * s)], color, 5.8 * s)
    # Long upright donkey ears
    c.stroke_polyline([(cx + 14.0 * s, cy - 11.0 * s), (cx + 11.5 * s, cy - 21.5 * s)], color, 2.8 * s)
    c.stroke_polyline([(cx + 16.5 * s, cy - 10.5 * s), (cx + 18.0 * s, cy - 20.5 * s)], color, 2.8 * s)
    # Pack chest on back with lid seam + latch cutout
    c.poly(rr(cx - 12.0 * s, cy - 15.0 * s, 16.5 * s, 14.5 * s, 1.5 * s), color)
    c.poly(rr(cx - 12.0 * s, cy - 9.2 * s, 16.5 * s, 1.8 * s, 0.3 * s), bg)
    c.poly(rr(cx - 5.2 * s, cy - 10.5 * s, 3.0 * s, 4.4 * s, 0.5 * s), bg)
    # Tail & 4 legs
    c.stroke_polyline([(cx - 16.0 * s, cy + 2.0 * s), (cx - 20.5 * s, cy + 10.5 * s)], color, 2.6 * s)
    for lx in (-14.0, -8.0, 3.5, 9.0):
        c.stroke_polyline([(cx + lx * s, cy + 8.5 * s), (cx + lx * s, cy + 22.0 * s)], color, 3.6 * s)


def draw_mc_camel(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rr: Any) -> None:
    """Minecraft camel with boxy hump, U-curved neck, and tall slender legs."""
    c.poly(rr(cx - 17.0 * s, cy - 5.0 * s, 27.5 * s, 10.5 * s, 2.0 * s), color)
    c.poly(rr(cx - 10.5 * s, cy - 12.5 * s, 14.5 * s, 8.5 * s, 2.0 * s), color)
    # U-shaped Minecraft camel neck & boxy snout
    c.stroke_polyline(
        [(cx + 8.5 * s, cy + 0.5 * s), (cx + 15.5 * s, cy + 0.5 * s), (cx + 17.5 * s, cy - 13.5 * s), (cx + 23.5 * s, cy - 13.5 * s)],
        color,
        5.5 * s,
    )
    c.poly(rr(cx + 15.0 * s, cy - 19.5 * s, 3.2 * s, 4.2 * s, 0.8 * s), color)
    c.stroke_polyline([(cx - 16.5 * s, cy - 1.0 * s), (cx - 20.5 * s, cy + 7.0 * s)], color, 2.5 * s)
    for lx in (-14.5, -9.0, 2.8, 8.2):
        c.stroke_polyline([(cx + lx * s, cy + 4.5 * s), (cx + lx * s, cy + 23.5 * s)], color, 3.2 * s)


def draw_mc_pig(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rr: Any) -> None:
    """Blocky Minecraft pig with protruding snout and saddle strap."""
    c.poly(rr(cx - 18.0 * s, cy - 5.5 * s, 26.5 * s, 15.5 * s, 2.2 * s), color)
    c.poly(rr(cx + 5.5 * s, cy - 10.5 * s, 13.5 * s, 13.5 * s, 2.0 * s), color)
    c.poly(rr(cx + 18.0 * s, cy - 4.0 * s, 4.8 * s, 6.2 * s, 1.0 * s), color)
    c.circle(cx + 14.5 * s, cy - 6.0 * s, 1.7 * s, bg)
    # Subtle saddle band on back
    c.poly(rr(cx - 8.5 * s, cy - 5.5 * s, 9.5 * s, 3.2 * s, 0.6 * s), bg)
    c.stroke_polyline([(cx - 17.5 * s, cy - 1.5 * s), (cx - 21.5 * s, cy - 4.5 * s)], color, 2.6 * s)
    for lx in (-14.5, -8.5, 1.0, 6.5):
        c.stroke_polyline([(cx + lx * s, cy + 9.0 * s), (cx + lx * s, cy + 19.0 * s)], color, 4.2 * s)


def draw_mc_llama(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rr: Any) -> None:
    """Minecraft llama with tall vertical neck, upright ears, and carpet blanket."""
    c.poly(rr(cx - 16.0 * s, cy - 1.5 * s, 25.5 * s, 12.0 * s, 2.0 * s), color)
    c.poly(rr(cx + 3.5 * s, cy - 19.5 * s, 8.2 * s, 20.5 * s, 1.5 * s), color)
    c.poly(rr(cx + 9.5 * s, cy - 18.0 * s, 8.5 * s, 7.2 * s, 1.5 * s), color)
    # Tall upright llama ears
    c.poly(rr(cx + 4.0 * s, cy - 26.0 * s, 3.0 * s, 7.5 * s, 0.8 * s), color)
    c.poly(rr(cx + 8.0 * s, cy - 26.0 * s, 3.0 * s, 7.5 * s, 0.8 * s), color)
    # Carpet blanket cutout
    c.poly(rr(cx - 10.5 * s, cy - 1.5 * s, 11.0 * s, 7.5 * s, 0.8 * s), bg)
    c.poly(rr(cx - 7.5 * s, cy + 0.2 * s, 5.0 * s, 4.0 * s, 0.6 * s), color)
    c.stroke_polyline([(cx - 15.5 * s, cy + 0.5 * s), (cx - 19.5 * s, cy + 6.5 * s)], color, 2.8 * s)
    for lx in (-13.5, -8.0, 2.2, 7.2):
        c.stroke_polyline([(cx + lx * s, cy + 9.5 * s), (cx + lx * s, cy + 23.0 * s)], color, 3.5 * s)


def draw_mc_nautilus(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rr: Any) -> None:
    """Minecraft nautilus with chambered spiral shell and trailing tentacles."""
    sx, sy = cx - 5.0 * s, cy - 1.5 * s
    c.circle(sx, sy, 16.0 * s, color)
    # Archimedean spiral channel cutout in bg
    spiral_pts = []
    for i in range(42):
        t = i / 41.0 * 3.1 * math.pi
        r_sp = (1.6 + 1.05 * t) * s
        spiral_pts.append((sx + r_sp * math.cos(t), sy + r_sp * math.sin(t)))
    c.stroke_polyline(spiral_pts, bg, 2.2 * s)
    # Head hood extending right
    c.poly(rr(cx + 5.5 * s, cy - 2.5 * s, 13.5 * s, 11.5 * s, 3.0 * s), color)
    c.circle(cx + 13.8 * s, cy + 1.8 * s, 2.2 * s, bg)
    # Trailing tentacles
    c.stroke_polyline([(cx + 17.5 * s, cy - 0.8 * s), (cx + 24.5 * s, cy - 3.0 * s)], color, 2.5 * s)
    c.stroke_polyline([(cx + 17.5 * s, cy + 2.5 * s), (cx + 25.5 * s, cy + 2.5 * s)], color, 2.5 * s)
    c.stroke_polyline([(cx + 17.5 * s, cy + 5.8 * s), (cx + 24.5 * s, cy + 8.0 * s)], color, 2.5 * s)
    c.stroke_polyline([(cx + 13.5 * s, cy + 8.0 * s), (cx + 20.5 * s, cy + 12.8 * s)], color, 2.5 * s)


def draw_mc_strider(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rr: Any) -> None:
    """Minecraft strider with wide blocky head, side hair bristles, and two tall legs."""
    c.poly(rr(cx - 16.5 * s, cy - 15.5 * s, 33.0 * s, 19.5 * s, 2.2 * s), color)
    # Side hair bristles
    for dy in (-11.5, -5.5, 0.5):
        c.stroke_polyline([(cx - 16.5 * s, cy + dy * s), (cx - 23.0 * s, cy + (dy + 2.2) * s)], color, 2.6 * s)
        c.stroke_polyline([(cx + 16.5 * s, cy + dy * s), (cx + 23.0 * s, cy + (dy + 2.2) * s)], color, 2.6 * s)
    # Two tall blocky legs
    c.poly(rr(cx - 11.2 * s, cy + 3.0 * s, 7.2 * s, 18.5 * s, 1.4 * s), color)
    c.poly(rr(cx + 4.0 * s, cy + 3.0 * s, 7.2 * s, 18.5 * s, 1.4 * s), color)
    # Blocky eyes cutout
    c.poly(rr(cx - 11.5 * s, cy - 6.5 * s, 4.8 * s, 4.8 * s, 0.6 * s), bg)
    c.poly(rr(cx + 6.7 * s, cy - 6.5 * s, 4.8 * s, 4.8 * s, 0.6 * s), bg)


def draw_mc_happy_ghast(c: Any, cx: float, cy: float, s: float, color: str, bg: str, rr: Any) -> None:
    """Minecraft Happy Ghast with aviator harness goggles, smile, and floating tentacles."""
    c.poly(rr(cx - 17.5 * s, cy - 18.5 * s, 35.0 * s, 25.0 * s, 2.5 * s), color)
    # Aviator goggles cutout
    c.poly(rr(cx - 13.0 * s, cy - 12.2 * s, 10.2 * s, 7.2 * s, 1.6 * s), bg)
    c.poly(rr(cx + 2.8 * s, cy - 12.2 * s, 10.2 * s, 7.2 * s, 1.6 * s), bg)
    c.poly(rr(cx - 3.2 * s, cy - 9.8 * s, 6.4 * s, 2.4 * s, 0.5 * s), bg)
    # Happy smile cutout
    c.stroke_polyline(
        [(cx - 6.2 * s, cy - 0.5 * s), (cx - 2.4 * s, cy + 2.4 * s), (cx + 2.4 * s, cy + 2.4 * s), (cx + 6.2 * s, cy - 0.5 * s)],
        bg,
        2.4 * s,
    )
    # Five hanging blocky tentacles
    for tx, tl in ((-13.8, 11.5), (-6.9, 15.5), (0.0, 12.5), (6.9, 15.5), (13.8, 11.5)):
        c.poly(rr(cx + (tx - 2.0) * s, cy + 5.8 * s, 4.0 * s, tl * s, 1.0 * s), color)


# ---------------------------------------------------------------------------
# Extended Templates
# ---------------------------------------------------------------------------
def draw_extended_template(
    c: Any,
    template: str,
    pal: Dict[str, str],
    opts: Dict[str, Any],
    rounded_rect: Any,
) -> bool:
    mway_bg = pal[opts.get("motorway_bg", "green")]

    if template == "fire_red_rect":
        c.poly(rounded_rect(3.0, 3.0, 94.0, 94.0, 7.0), pal["red"])
        c.poly(rounded_rect(6.5, 6.5, 87.0, 87.0, 5.0), pal["white"])
        c.poly(rounded_rect(9.0, 9.0, 82.0, 82.0, 3.5), pal["red"])
        return True

    if template == "living_street_2x1":
        c.poly(rounded_rect(2.0, 12.0, 196.0, 76.0, 7.0), pal["blue"])
        c.poly(rounded_rect(5.5, 15.5, 189.0, 69.0, 5.0), pal["white"])
        c.poly(rounded_rect(8.5, 18.5, 183.0, 63.0, 3.5), pal["blue"])
        return True

    if template == "gantry_exit_2x1":
        c.poly(rounded_rect(2.0, 6.0, 196.0, 88.0, 7.0), mway_bg)
        c.poly(rounded_rect(5.5, 9.5, 189.0, 81.0, 5.0), pal["white"])
        c.poly(rounded_rect(8.5, 12.5, 183.0, 75.0, 3.5), mway_bg)
        return True

    if template == "junction_diagram_2x1":
        c.poly(rounded_rect(2.0, 6.0, 196.0, 88.0, 7.0), pal["blue"])
        c.poly(rounded_rect(5.5, 9.5, 189.0, 81.0, 5.0), pal["white"])
        c.poly(rounded_rect(8.5, 12.5, 183.0, 75.0, 3.5), pal["blue"])
        return True

    if template == "river_sign_2x1":
        c.poly(rounded_rect(2.0, 16.0, 196.0, 68.0, 7.0), pal["black"])
        c.poly(rounded_rect(6.0, 20.0, 188.0, 60.0, 4.5), pal["white"])
        return True

    if template == "national_speed_limits":
        # 1x2 canvas (100x200) -> 128x256 border speed limits board
        c.poly(rounded_rect(3.0, 3.0, 94.0, 194.0, 7.0), pal["blue"])
        c.poly(rounded_rect(6.5, 6.5, 87.0, 187.0, 5.0), pal["white"])
        c.poly(rounded_rect(9.0, 9.0, 82.0, 182.0, 3.5), pal["blue"])
        return True

    return False


# ---------------------------------------------------------------------------
# Extended Symbols
# ---------------------------------------------------------------------------
def draw_extended_symbol(
    c: Any,
    symbol: str,
    pal: Dict[str, str],
    spec: Dict[str, Any],
    opts: Dict[str, Any],
    helpers: Dict[str, Any],
) -> bool:
    bk = pal["black"]
    wh = pal["white"]
    rd = pal["red"]
    bl = pal["blue"]
    gn = pal["green"]
    gr = pal["grey_muted"]
    warn_bg = pal[opts.get("warning_bg", "white")]
    proh_bg = pal[opts.get("prohibitory_bg", "white")]
    align = spec.get("align", opts.get("additional_align", "top"))

    rr = helpers["rounded_rect_points"]
    arrow = helpers["arrow_polygon"]
    arc = helpers["arc_points"]
    ribbon = helpers["ribbon_polygon"]
    draw_car = helpers["draw_car_silhouette"]
    y_off = helpers["panel_y_offset"]
    circ_poly = helpers["circle_polygon"]
    clipped_slash = helpers["draw_clipped_slash"]

    # ==================== A: Warning symbols ====================
    if symbol == "double_bend_right":
        # Official UN Vienna Annex 3 A,1d: N-shaped double bend (exact horizontal mirror of A,1c)
        a1 = arc(45.3, 62.5, 4.3, 180.0, 305.0, steps=18)
        a2 = arc(54.7, 58.6, 4.3, 125.0, 0.0, steps=18)
        pts = [(41.0, 76.0)] + a1 + a2 + [(59.0, 44.5)]
        c.poly(ribbon(pts, width=7.2, tip_len=3.2, notch_len=3.2), bk)
        return True

    if symbol == "steep_descent_mc":
        # Minecraft stepped block slope (descending left -> right) + small "1/" & large denominator
        steps_poly = [
            (28.5, 59.5), (39.5, 59.5),
            (39.5, 64.0), (50.0, 64.0),
            (50.0, 68.5), (60.5, 68.5),
            (60.5, 73.0), (71.5, 73.0),
            (71.5, 76.5), (28.5, 76.5),
        ]
        c.poly(steps_poly, bk)
        denom = spec.get("text", "2")
        if len(denom) >= 3:
            c.text(43.5, 48.0, "1/", 8.2, bk, font_style="bold")
            c.text(55.5, 53.0, denom, 14.0, bk, font_style="narrow")
        else:
            c.text(45.5, 47.5, "1/", 8.5, bk, font_style="bold")
            c.text(55.0, 53.0, denom, 17.5, bk, font_style="bold")
        return True

    if symbol == "steep_ascent_mc":
        # Minecraft stepped block slope (ascending left -> right) + small "1/" & large denominator
        steps_poly = [
            (28.5, 73.0), (39.5, 73.0),
            (39.5, 68.5), (50.0, 68.5),
            (50.0, 64.0), (60.5, 64.0),
            (60.5, 59.5), (71.5, 59.5),
            (71.5, 76.5), (28.5, 76.5),
        ]
        c.poly(steps_poly, bk)
        denom = spec.get("text", "2")
        if len(denom) >= 3:
            c.text(39.5, 48.0, "1/", 8.2, bk, font_style="bold")
            c.text(51.5, 53.0, denom, 14.0, bk, font_style="narrow")
        else:
            c.text(41.5, 47.5, "1/", 8.5, bk, font_style="bold")
            c.text(51.0, 53.0, denom, 17.5, bk, font_style="bold")
        return True

    if symbol == "steep_descent":
        c.poly([(29.0, 55.0), (71.0, 76.0), (29.0, 76.0)], bk)
        c.text(56.0, 55.0, spec.get("text", "10%"), 15.0, bk, font_style="narrow")
        return True

    if symbol == "steep_ascent":
        c.poly([(71.0, 55.0), (71.0, 76.0), (29.0, 76.0)], bk)
        c.text(44.0, 55.0, spec.get("text", "10%"), 15.0, bk, font_style="narrow")
        return True

    if symbol == "road_narrows_right":
        c.stroke_polyline([(41.0, 77.0), (41.0, 40.0)], bk, 5.2, round_caps=False)
        c.stroke_polyline([(63.0, 77.0), (63.0, 62.0), (54.0, 52.0), (54.0, 40.0)], bk, 5.2, round_caps=False)
        return True

    if symbol == "road_narrows_left":
        c.stroke_polyline([(59.0, 77.0), (59.0, 40.0)], bk, 5.2, round_caps=False)
        c.stroke_polyline([(37.0, 77.0), (37.0, 62.0), (46.0, 52.0), (46.0, 40.0)], bk, 5.2, round_caps=False)
        return True

    if symbol == "swing_bridge":
        # Left quay + raised drawbridge leaf + water waves
        c.poly([(28.0, 76.0), (28.0, 63.0), (43.0, 63.0), (43.0, 76.0)], bk)
        c.poly([(63.0, 76.0), (63.0, 63.0), (72.0, 63.0), (72.0, 76.0)], bk)
        c.stroke_polyline([(42.0, 64.0), (59.0, 49.0)], bk, 5.5, round_caps=False)
        c.stroke_polyline([(44.0, 73.0), (49.0, 70.5), (54.0, 73.0), (59.0, 70.5), (62.5, 73.0)], bl, 2.5)
        return True

    if symbol == "quayside":
        # Quay block on left + car tilting forward into water
        c.poly([(28.0, 76.0), (28.0, 63.0), (48.0, 63.0), (48.0, 76.0)], bk)
        # Tilted car silhouette
        c.poly([(36.0, 57.0), (55.0, 64.0), (52.0, 70.5), (33.0, 63.5)], bk)
        c.poly([(41.0, 53.0), (51.0, 56.5), (53.0, 63.0), (39.0, 58.0)], bk)
        c.stroke_polyline([(50.0, 74.0), (55.0, 71.5), (60.0, 74.0), (65.0, 71.5), (71.0, 74.0)], bl, 2.8)
        return True

    if symbol == "speed_bump":
        pts = [(28.0, 75.0), (38.0, 75.0), (43.0, 64.0), (50.0, 60.0), (57.0, 64.0), (62.0, 75.0), (72.0, 75.0), (72.0, 77.5), (28.0, 77.5)]
        c.poly(pts, bk)
        return True

    if symbol == "road_dip":
        pts = [(28.0, 63.0), (39.0, 63.0), (45.0, 71.0), (50.0, 73.0), (55.0, 71.0), (61.0, 63.0), (72.0, 63.0), (72.0, 77.0), (28.0, 77.0)]
        c.poly(pts, bk)
        return True

    if symbol == "dangerous_shoulder":
        c.poly([(28.0, 76.0), (28.0, 65.0), (54.0, 65.0), (61.0, 72.0), (72.0, 72.0), (72.0, 76.0)], bk)
        c.poly([(38.0, 56.0), (58.0, 60.0), (56.5, 67.0), (36.5, 63.0)], bk)
        return True

    if symbol == "slippery_road":
        # Annex 3 A,9: slightly tilted car + crossing S-shaped skid marks
        ang = math.radians(12.0)
        ca, sa = math.cos(ang), math.sin(ang)
        def rot_car(pts):
            return [(50.5 + (x * ca - y * sa), 51.0 + (x * sa + y * ca)) for x, y in pts]
        c.poly(rot_car([(-10.5, -2.0), (10.5, -2.0), (10.5, 6.0), (-10.5, 6.0)]), bk)
        c.poly(rot_car([(-7.5, -1.8), (-4.8, -9.0), (4.8, -9.0), (7.5, -1.8)]), bk)
        c.poly(rot_car([(-5.2, -2.2), (-3.5, -7.0), (3.5, -7.0), (5.2, -2.2)]), warn_bg)
        c.poly(rot_car([(-9.2, 5.5), (-5.0, 5.5), (-5.0, 10.0), (-9.2, 10.0)]), bk)
        c.poly(rot_car([(5.0, 5.5), (9.2, 5.5), (9.2, 10.0), (5.0, 10.0)]), bk)
        # Crossing S-skid marks
        c.stroke_polyline([(41.0, 59.5), (36.0, 64.0), (46.0, 68.5), (56.5, 72.5), (52.0, 76.5)], bk, 2.6)
        c.stroke_polyline([(56.0, 61.5), (51.0, 65.5), (41.0, 69.5), (37.5, 73.5), (43.0, 76.5)], bk, 2.6)
        return True

    if symbol == "loose_gravel":
        draw_car(c, 43.0, 57.0, 0.78, bk)
        for gx, gy in [(59.0, 68.0), (63.5, 63.0), (66.5, 57.5), (61.5, 73.5), (67.5, 68.5)]:
            c.circle(gx, gy, 2.2, bk)
        return True

    if symbol == "falling_rocks":
        c.poly([(55.0, 43.0), (71.0, 76.0), (51.0, 76.0)], bk)
        for rx, ry, rr_ in [(47.0, 55.0, 3.0), (41.0, 63.0, 3.5), (46.0, 70.0, 2.8), (35.0, 73.0, 3.2)]:
            c.circle(rx, ry, rr_, bk)
        return True

    if symbol == "children_warn":
        # Two running figures (larger + smaller child)
        draw_pedestrian(c, 43.0, 58.0, 0.78, bk)
        draw_pedestrian(c, 58.5, 63.0, 0.62, bk)
        return True

    if symbol == "cyclists_warn":
        draw_bicycle(c, 50.0, 62.0, 0.92, bk, warn_bg)
        return True

    if symbol == "domestic_animals":
        # Stylized cow silhouette inside triangle
        c.poly(rr(39.0, 55.0, 22.0, 11.5, 3.0), bk)
        c.poly(rr(32.5, 50.0, 9.0, 7.5, 2.0), bk)
        for lx in (40.5, 45.5, 53.5, 58.0):
            c.poly(rr(lx, 65.0, 3.0, 10.5, 0.8), bk)
        c.stroke_polyline([(61.0, 57.0), (64.5, 64.0)], bk, 2.2)
        return True

    if symbol == "wild_animals":
        # Stylized leaping deer silhouette centered inside inner triangle
        c.poly([(34.5, 62.5), (52.5, 57.5), (55.0, 63.5), (37.5, 68.0)], bk)
        c.stroke_polyline([(51.5, 59.0), (56.0, 51.0), (60.0, 51.5)], bk, 3.8)
        # Antlers
        c.stroke_polyline([(55.5, 50.0), (53.0, 45.0)], bk, 1.9)
        c.stroke_polyline([(56.5, 49.5), (58.5, 44.5)], bk, 1.9)
        # Legs
        c.stroke_polyline([(38.0, 66.0), (31.5, 74.5)], bk, 2.8)
        c.stroke_polyline([(41.5, 66.5), (39.0, 75.5)], bk, 2.8)
        c.stroke_polyline([(51.5, 62.0), (56.0, 72.0)], bk, 2.8)
        c.stroke_polyline([(54.0, 61.0), (61.0, 68.5)], bk, 2.8)
        return True

    if symbol == "y_junction":
        c.stroke_polyline([(50.0, 77.0), (50.0, 59.0), (39.0, 46.0)], bk, 6.2)
        c.stroke_polyline([(50.0, 59.0), (61.0, 46.0)], bk, 6.2)
        return True

    if symbol == "tramway_warn":
        draw_tram(c, 50.0, 59.0, 0.85, bk, warn_bg, rr)
        return True

    if symbol == "low_aircraft":
        draw_airplane(c, 50.0, 61.0, 0.95, bk, angle_deg=-35.0)
        return True

    if symbol == "side_winds":
        # Mast + striped windsock
        c.stroke_polyline([(37.0, 76.0), (37.0, 46.0)], bk, 3.5)
        c.poly([(39.0, 47.0), (66.0, 53.0), (64.0, 60.0), (39.0, 57.0)], rd)
        c.poly([(47.0, 48.8), (53.0, 50.1), (52.0, 58.6), (46.5, 57.9)], wh)
        return True

    if symbol == "traffic_queues":
        # Official Annex 3 A,24: 3 cars staggered diagonally side-by-side
        for cx, cy, sc in [(41.0, 57.5, 0.56), (49.5, 62.5, 0.60), (58.0, 67.5, 0.64)]:
            draw_car(c, cx, cy, sc * 1.16, warn_bg)
            draw_car(c, cx, cy, sc, bk)
        return True

    if symbol == "level_crossing_barrier":
        # Official Annex 3 A,25: picket fence with pointed tops
        c.poly(rr(31.0, 57.0, 38.0, 4.2, 0.8), bk)
        c.poly(rr(31.0, 67.5, 38.0, 4.2, 0.8), bk)
        for px in (33.5, 40.5, 47.5, 54.5, 61.5):
            c.poly([(px, 75.5), (px, 54.0), (px + 2.2, 49.5), (px + 4.4, 54.0), (px + 4.4, 75.5)], bk)
        return True

    if symbol == "level_crossing_train":
        # Steam locomotive silhouette with clean triangle margin
        c.poly(rr(33.0, 60.5, 30.0, 11.0, 2.0), bk)
        c.poly(rr(51.0, 53.5, 12.0, 10.0, 1.5), bk)
        c.poly(rr(37.0, 51.5, 5.0, 10.0, 1.0), bk)
        # Smoke puffs
        c.circle(41.5, 47.5, 3.0, bk)
        c.circle(47.0, 45.0, 3.3, bk)
        for wx in (37.5, 45.5, 53.5, 60.5):
            c.circle(wx, 73.5, 3.2, bk)
        return True

    if symbol == "tunnel_warn":
        draw_tunnel_arch(c, 50.0, 61.0, 0.78, bk, warn_bg, rr)
        return True

    if symbol == "ice_snow_warn":
        draw_snowflake(c, 50.0, 61.0, 14.5, bk)
        return True

    # ==================== C: Prohibitory symbols ====================
    if symbol == "no_cars":
        clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circ_poly(50.0, 50.0, 39.5))
        draw_car(c, 50.0, 50.0, 1.38, bk)
        return True

    if symbol == "no_motorcycles":
        clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circ_poly(50.0, 50.0, 39.5))
        c.ring(35.0, 58.0, 9.0, 5.5, bk, proh_bg)
        c.ring(65.0, 58.0, 9.0, 5.5, bk, proh_bg)
        c.stroke_polyline([(35.0, 58.0), (47.0, 48.0), (61.0, 48.0), (65.0, 58.0)], bk, 5.0)
        c.circle(51.0, 33.0, 4.8, bk)
        c.stroke_polyline([(50.0, 39.0), (45.0, 48.0)], bk, 6.0)
        c.stroke_polyline([(50.0, 40.0), (59.0, 44.0)], bk, 3.8)
        return True

    if symbol == "no_bicycles":
        clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circ_poly(50.0, 50.0, 39.5))
        draw_bicycle(c, 50.0, 50.0, 1.25, bk, proh_bg)
        return True

    if symbol == "no_trucks":
        clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circ_poly(50.0, 50.0, 39.5))
        draw_truck(c, 50.0, 50.0, 1.22, bk, proh_bg, rr)
        return True

    if symbol == "no_pedestrians":
        clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circ_poly(50.0, 50.0, 39.5))
        draw_pedestrian(c, 50.0, 50.0, 1.25, bk)
        return True

    if symbol == "no_hazmat":
        # Official Annex 3 C,3h: red slash behind rear-view orange tank + black axle
        clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circ_poly(50.0, 50.0, 39.5))
        c.poly(rr(34.0, 24.0, 32.0, 31.0, 4.0), bk)
        c.poly(rr(36.0, 26.0, 28.0, 27.0, 2.8), pal["amber"])
        c.poly(rr(34.0, 56.5, 32.0, 3.2, 0.8), bk)
        c.poly(rr(35.0, 61.5, 30.0, 3.2, 0.8), bk)
        c.circle(50.0, 63.1, 3.4, bk)
        c.poly(rr(33.0, 59.0, 5.5, 11.5, 1.2), bk)
        c.poly(rr(61.5, 59.0, 5.5, 11.5, 1.2), bk)
        return True

    if symbol == "no_motor_all":
        clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circ_poly(50.0, 50.0, 39.5))
        draw_car(c, 50.0, 37.0, 0.90, bk)
        c.ring(40.0, 67.0, 6.2, 3.6, bk, proh_bg)
        c.ring(60.0, 67.0, 6.2, 3.6, bk, proh_bg)
        c.stroke_polyline([(40.0, 67.0), (50.0, 60.0), (60.0, 67.0)], bk, 4.0)
        return True

    if symbol == "width_limit":
        c.poly([(13.5, 41.0), (13.5, 59.0), (26.5, 50.0)], bk)
        c.poly([(86.5, 41.0), (86.5, 59.0), (73.5, 50.0)], bk)
        c.text(50.0, 50.5, spec.get("text", "2.5m"), 24.5, bk, font_style="narrow")
        return True

    if symbol == "weight_limit":
        c.text(50.0, 50.5, spec.get("text", "5t"), 35.0, bk, font_style="bold")
        return True

    if symbol == "axle_weight_limit":
        c.text(50.0, 42.0, spec.get("text", "2t"), 28.0, bk, font_style="bold")
        # Axle diagram below
        c.poly(rr(30.0, 62.0, 40.0, 4.0, 1.0), bk)
        c.poly(rr(29.0, 56.0, 7.0, 16.0, 1.5), bk)
        c.poly(rr(64.0, 56.0, 7.0, 16.0, 1.5), bk)
        return True

    if symbol == "length_limit":
        draw_truck(c, 50.0, 42.0, 1.0, bk, proh_bg, rr)
        # Cleanly split dimension arrows on left/right of the length text (no overlap)
        c.poly(arrow((34.0, 67.5), (20.0, 67.5), 3.2, 9.5, 7.5), bk)
        c.poly(arrow((66.0, 67.5), (80.0, 67.5), 3.2, 9.5, 7.5), bk)
        c.text(50.0, 67.5, spec.get("text", "10m"), 15.5, bk, font_style="narrow")
        return True

    if symbol == "min_distance":
        # Official Annex 3 C,10: distance text on top + two opposing half-cars at bottom
        c.text(50.0, 36.5, spec.get("text", "70m"), 21.0, bk, font_style="bold")
        # Left car rear half (emerging from left inner rim)
        c.poly([(14.0, 58.0), (31.0, 58.0), (36.0, 66.0), (14.0, 66.0)], bk)
        c.poly([(14.0, 51.0), (24.0, 51.0), (29.5, 58.0), (14.0, 58.0)], bk)
        c.poly([(16.0, 53.0), (22.5, 53.0), (26.0, 57.5), (16.0, 57.5)], proh_bg)
        c.circle(26.5, 66.5, 4.5, bk)
        c.circle(26.5, 66.5, 1.8, proh_bg)
        # Right car front half (emerging from right inner rim)
        c.poly([(86.0, 58.0), (69.0, 58.0), (64.0, 66.0), (86.0, 66.0)], bk)
        c.poly([(86.0, 51.0), (76.0, 51.0), (70.5, 58.0), (86.0, 58.0)], bk)
        c.poly([(84.0, 53.0), (77.5, 53.0), (74.0, 57.5), (84.0, 57.5)], proh_bg)
        c.circle(73.5, 66.5, 4.5, bk)
        c.circle(73.5, 66.5, 1.8, proh_bg)
        return True

    if symbol == "no_truck_overtaking":
        # Left red truck front + right black car front
        c.poly(rr(25.0, 36.0, 22.0, 25.0, 2.5), rd)
        c.poly(rr(28.0, 40.0, 16.0, 9.0, 1.0), proh_bg)
        c.poly(rr(27.0, 60.0, 5.5, 6.0, 1.0), rd)
        c.poly(rr(39.5, 60.0, 5.5, 6.0, 1.0), rd)
        draw_car(c, 65.0, 52.0, 0.92, bk)
        return True

    if symbol == "derestrict_truck_overtaking":
        c.poly(rr(25.0, 36.0, 22.0, 25.0, 2.5), gr)
        c.poly(rr(28.0, 40.0, 16.0, 9.0, 1.0), wh)
        c.poly(rr(27.0, 60.0, 5.5, 6.0, 1.0), gr)
        c.poly(rr(39.5, 60.0, 5.5, 6.0, 1.0), gr)
        draw_car(c, 65.0, 52.0, 0.92, gr)
        clip_c = circ_poly(50.0, 50.0, 45.4)
        for off in (-8.5, -3.0, 2.5, 8.0):
            clipped_slash(c, (0.0 + off, 100.0 + off), (100.0 + off, 0.0 + off), 3.0, bk, clip_c)
        return True

    if symbol == "no_horn":
        # Official Annex 3 C,15: trumpet bell on LEFT, squeeze bulb on RIGHT + red slash
        clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circ_poly(50.0, 50.0, 39.5))
        c.poly([(23.0, 37.0), (42.0, 46.5), (62.0, 48.0), (62.0, 52.5), (42.0, 53.5), (23.0, 63.0)], bk)
        c.circle(68.5, 50.2, 7.5, bk)
        c.ring(48.0, 57.0, 6.2, 3.4, bk, proh_bg)
        return True

    if symbol == "toll_customs":
        c.poly(rr(14.0, 47.0, 72.0, 6.0, 1.5), bk)
        c.text(50.0, 34.0, "TOLL", 18.0, bk, font_style="narrow")
        c.text(50.0, 66.0, "STOP", 18.0, bk, font_style="narrow")
        return True

    if symbol == "no_parking_odd":
        c.poly(rr(46.5, 31.0, 7.0, 38.0, 1.0), wh)
        c.stroke_polyline([(21.0, 21.0), (79.0, 79.0)], rd, 9.5, round_caps=False)
        return True

    if symbol == "no_parking_even":
        c.poly(rr(39.0, 31.0, 7.0, 38.0, 1.0), wh)
        c.poly(rr(54.0, 31.0, 7.0, 38.0, 1.0), wh)
        c.stroke_polyline([(21.0, 21.0), (79.0, 79.0)], rd, 9.5, round_caps=False)
        return True

    # ==================== D: Mandatory symbols ====================
    if symbol == "arrow_straight_right":
        c.poly(arrow((42.0, 80.0), (42.0, 19.0), 9.5, 24.0, 18.0), wh)
        c.poly(arrow((42.0, 54.0), (79.0, 54.0), 9.5, 24.0, 18.0), wh)
        return True

    if symbol == "arrow_straight_left":
        c.poly(arrow((58.0, 80.0), (58.0, 19.0), 9.5, 24.0, 18.0), wh)
        c.poly(arrow((58.0, 54.0), (21.0, 54.0), 9.5, 24.0, 18.0), wh)
        return True

    if symbol == "arrow_left_right":
        c.poly(rr(45.0, 48.0, 10.0, 32.0, 1.5), wh)
        c.poly(arrow((50.0, 50.0), (19.0, 50.0), 9.5, 24.0, 17.0), wh)
        c.poly(arrow((50.0, 50.0), (81.0, 50.0), 9.5, 24.0, 17.0), wh)
        return True

    if symbol == "arrow_down_left_white":
        c.poly(arrow((71.0, 29.0), (27.0, 73.0), 11.5, 30.0, 22.0), wh)
        return True

    if symbol == "pass_either_side":
        c.poly(arrow((50.0, 28.0), (24.0, 70.0), 9.0, 22.0, 16.0), wh)
        c.poly(arrow((50.0, 28.0), (76.0, 70.0), 9.0, 22.0, 16.0), wh)
        return True

    if symbol == "cycle_track":
        draw_bicycle(c, 50.0, 50.0, 1.38, wh, bl)
        return True

    if symbol == "footpath":
        draw_pedestrian(c, 50.0, 50.0, 1.45, wh)
        return True

    if symbol == "bridle_path":
        # Stylized horse + rider silhouette
        c.poly(rr(34.0, 48.0, 28.0, 12.0, 3.5), wh)
        c.stroke_polyline([(58.0, 51.0), (66.0, 39.0), (72.0, 42.0)], wh, 6.5)
        for lx in (36.5, 42.5, 53.5, 59.0):
            c.stroke_polyline([(lx, 58.0), (lx, 74.0)], wh, 3.8)
        c.circle(47.0, 31.0, 4.5, wh)
        c.stroke_polyline([(47.0, 37.0), (47.0, 49.0)], wh, 6.0)
        return True

    if symbol == "end_min_speed":
        txt = spec.get("text", "40")
        c.text(50.0, 51.0, txt, 40.0 if len(txt) <= 2 else 35.0, wh, font_style="bold" if len(txt) <= 2 else "narrow")
        clip_m = circ_poly(50.0, 50.0, 43.6)
        clipped_slash(c, (0.0, 100.0), (100.0, 0.0), 8.5, rd, clip_m)
        return True

    if symbol == "snow_chains":
        # Official Annex 3 D,9: upright car tire with wrapped diamond snow chains
        def ellipse_pts(cx, cy, rx, ry, steps=40):
            return [(cx + rx * math.cos(2 * math.pi * i / steps), cy + ry * math.sin(2 * math.pi * i / steps)) for i in range(steps)]
        # Outer white tire profile
        c.poly(ellipse_pts(50.0, 50.0, 24.5, 33.5), wh)
        # Inner rim hole (blue)
        c.poly(ellipse_pts(54.0, 50.0, 10.5, 19.5), bl)
        c.poly(ellipse_pts(54.0, 50.0, 6.0, 12.0), wh)
        c.poly(ellipse_pts(54.0, 50.0, 3.2, 6.5), bl)
        # Crisp diagonal chain zig-zag along the left tread face
        for y0 in (24.0, 35.0, 46.0, 57.0, 68.0):
            c.stroke_polyline([(28.5, y0), (41.5, y0 + 5.5), (28.5, y0 + 11.0)], bl, 2.6, round_caps=False)
        return True

    if symbol == "headlights":
        # Dipped beam headlight icon
        c.circle(58.0, 50.0, 15.0, wh)
        c.poly(rr(40.0, 34.0, 18.0, 32.0, 0.5), bl)
        c.poly(rr(53.0, 35.0, 5.0, 30.0, 1.0), wh)
        for dy in (-10.0, 0.0, 10.0):
            c.stroke_polyline([(46.0, 50.0 + dy), (24.0, 56.0 + dy)], wh, 4.0)
        return True

    # ==================== E: Special regulation symbols ====================
    if symbol == "lanes_2_straight":
        c.poly(arrow((33.0, 82.0), (33.0, 18.0), 8.5, 22.0, 16.0), wh)
        c.poly(arrow((67.0, 82.0), (67.0, 18.0), 8.5, 22.0, 16.0), wh)
        for dy in (22.0, 44.0, 66.0):
            c.poly(rr(48.5, dy, 3.0, 12.0, 1.0), wh)
        return True

    if symbol == "lane_merge_left":
        c.poly(arrow((34.0, 82.0), (34.0, 18.0), 8.5, 22.0, 16.0), wh)
        c.stroke_polyline([(68.0, 82.0), (68.0, 56.0), (52.0, 38.0)], wh, 8.0)
        c.poly(arrow((58.0, 45.0), (45.0, 30.0), 1.0, 20.0, 14.0), wh)
        return True

    if symbol == "one_way_left":
        c.poly(arrow((84.0, 50.0), (16.0, 50.0), 11.5, 28.0, 21.0), wh)
        return True

    if symbol == "zone_pedestrian":
        c.text(50.0, 19.0, "ZONE", 18.0, bk, font_style="narrow")
        c.circle(50.0, 58.0, 26.5, bl)
        draw_pedestrian(c, 50.0, 58.0, 0.95, wh)
        return True

    if symbol in ("tunnel_e11", "tunnel_e11_end"):
        draw_tunnel_arch(c, 50.0, 50.0, 1.35, wh, bl, rr)
        if symbol == "tunnel_e11_end":
            clip_sq = rr(8.8, 8.8, 82.4, 82.4, 3.5)
            clipped_slash(c, (0.0, 100.0), (100.0, 0.0), 9.5, rd, clip_sq)
        return True

    if symbol == "underground_crossing":
        draw_pedestrian(c, 36.0, 37.0, 0.78, wh)
        # Staircase going down right
        pts = [(22.0, 54.0), (42.0, 54.0), (42.0, 62.0), (52.0, 62.0), (52.0, 70.0), (62.0, 70.0), (62.0, 78.0), (78.0, 78.0), (78.0, 83.0), (22.0, 83.0)]
        c.poly(pts, wh)
        return True

    if symbol == "bus_stop":
        c.poly(rr(18.0, 18.0, 64.0, 64.0, 4.0), wh)
        draw_bus(c, 50.0, 50.0, 1.25, bk, wh, rr)
        return True

    if symbol == "tram_stop":
        c.poly(rr(18.0, 18.0, 64.0, 64.0, 4.0), wh)
        draw_tram(c, 50.0, 50.0, 1.25, bk, wh, rr)
        return True

    if symbol in ("living_street", "living_street_end"):
        # 2x1 (200x100): house + playing pedestrian + car
        c.poly([(24.0, 74.0), (24.0, 44.0), (46.0, 26.0), (68.0, 44.0), (68.0, 74.0)], wh)
        c.poly(rr(39.0, 54.0, 14.0, 20.0, 1.5), bl)
        draw_pedestrian(c, 102.0, 55.0, 1.05, wh)
        draw_car(c, 154.0, 57.0, 1.25, wh)
        if symbol == "living_street_end":
            clip_ls = rr(8.3, 18.3, 183.4, 63.4, 3.5)
            clipped_slash(c, (0.0, 86.0), (200.0, 14.0), 9.0, rd, clip_ls)
        return True

    if symbol == "emergency_layby":
        c.text(38.0, 52.0, "P", 48.0, wh, font_style="bold")
        c.text(72.0, 32.0, "SOS", 15.0, wh, font_style="narrow")
        # Mini phone receiver
        c.stroke_polyline([(67.0, 48.0), (64.0, 58.0), (69.0, 70.0), (76.0, 72.0)], wh, 5.0)
        return True

    # ==================== F: Facilities symbols ====================
    if symbol == "breakdown_wrench":
        c.stroke_polyline([(35.0, 55.0), (65.0, 25.0)], bk, 8.0)
        c.circle(65.0, 25.0, 9.5, bk)
        c.poly([(64.0, 25.0), (75.0, 14.0), (79.0, 22.0), (68.0, 30.0)], wh)
        c.circle(35.0, 55.0, 7.5, bk)
        c.circle(35.0, 55.0, 3.2, wh)
        return True

    if symbol == "hotel_bed":
        c.poly(rr(28.0, 28.0, 5.0, 30.0, 1.0), bk)
        c.poly(rr(28.0, 45.0, 44.0, 6.0, 1.0), bk)
        c.poly(rr(67.0, 40.0, 5.0, 18.0, 1.0), bk)
        c.circle(38.5, 38.5, 4.8, bk)
        c.poly(rr(45.0, 36.0, 21.0, 8.0, 3.0), bk)
        return True

    if symbol == "restaurant_cutlery":
        # Fork (left)
        c.poly(rr(38.0, 37.0, 4.5, 24.0, 1.0), bk)
        c.poly(rr(34.0, 20.0, 12.5, 19.0, 2.0), bk)
        c.poly(rr(36.8, 19.0, 2.2, 13.0, 0.5), wh)
        c.poly(rr(41.5, 19.0, 2.2, 13.0, 0.5), wh)
        # Knife (right)
        c.poly(rr(57.5, 38.0, 4.5, 23.0, 1.0), bk)
        c.poly([(56.0, 20.0), (62.0, 20.0), (62.0, 41.0), (54.0, 38.0)], bk)
        return True

    if symbol == "coffee_cup":
        c.poly(rr(34.0, 30.0, 26.0, 23.0, 4.0), bk)
        c.ring(61.0, 40.0, 6.5, 3.5, bk, wh)
        c.poly(rr(30.0, 55.0, 36.0, 4.0, 1.5), bk)
        return True

    if symbol == "camping_tent":
        c.poly([(50.0, 20.0), (72.0, 58.0), (28.0, 58.0)], bk)
        c.poly([(50.0, 38.0), (59.0, 58.0), (41.0, 58.0)], wh)
        return True

    if symbol == "caravan":
        c.poly(rr(30.0, 27.0, 36.0, 22.0, 5.0), bk)
        c.poly(rr(36.0, 32.0, 12.0, 8.0, 1.5), wh)
        c.poly(rr(52.0, 32.0, 9.0, 14.0, 1.0), wh)
        c.poly(rr(65.0, 46.0, 9.0, 3.0, 1.0), bk)
        c.circle(46.0, 51.0, 5.5, bk)
        c.circle(46.0, 51.0, 2.2, wh)
        return True

    if symbol == "picnic_site":
        # Picnic table + pine tree
        c.poly(rr(30.0, 42.0, 24.0, 4.0, 1.0), bk)
        c.poly(rr(27.0, 49.0, 30.0, 3.5, 1.0), bk)
        c.stroke_polyline([(36.0, 44.0), (32.0, 58.0)], bk, 3.5)
        c.stroke_polyline([(48.0, 44.0), (52.0, 58.0)], bk, 3.5)
        c.poly([(64.0, 20.0), (74.0, 44.0), (54.0, 44.0)], gn)
        c.poly(rr(62.0, 44.0, 4.0, 14.0, 0.8), bk)
        return True

    if symbol == "telephone":
        c.stroke_polyline([(40.0, 22.0), (35.0, 34.0), (38.0, 48.0), (48.0, 58.0), (58.0, 55.0)], bk, 7.5)
        c.poly(rr(38.0, 19.0, 9.0, 11.0, 2.5), bk)
        c.poly(rr(52.0, 49.0, 11.0, 9.0, 2.5), bk)
        return True

    if symbol == "info_i":
        c.circle(50.0, 24.0, 5.2, bk)
        c.poly(rr(45.5, 34.0, 9.0, 25.0, 2.0), bk)
        return True

    if symbol == "wc_toilet":
        c.text(50.0, 41.0, "WC", 28.0, bk, font_style="bold")
        return True

    if symbol == "fire_extinguisher":
        c.poly(rr(40.0, 35.0, 20.0, 43.0, 5.0), wh)
        c.poly(rr(45.0, 25.0, 10.0, 12.0, 2.0), wh)
        c.stroke_polyline([(47.0, 25.0), (64.0, 21.0)], wh, 4.5)
        c.stroke_polyline([(42.0, 31.0), (30.0, 43.0), (30.0, 62.0)], wh, 4.5)
        return True

    if symbol == "airport_plane":
        draw_airplane(c, 50.0, 40.0, 1.15, bk, angle_deg=-45.0)
        return True

    if symbol == "ferry_boat":
        c.poly([(28.0, 44.0), (72.0, 44.0), (64.0, 56.0), (36.0, 56.0)], bk)
        c.poly(rr(36.0, 34.0, 28.0, 11.0, 2.0), bk)
        c.poly(rr(44.0, 25.0, 12.0, 10.0, 1.5), bk)
        c.stroke_polyline([(28.0, 60.0), (36.0, 57.5), (44.0, 60.0), (52.0, 57.5), (60.0, 60.0), (72.0, 58.0)], bl, 2.8)
        return True

    # ==================== G: Direction / Indication symbols ====================
    if symbol == "exit_advance_2x1":
        # 2x1 (200x100): straight lane + right exit fork + text
        c.poly(arrow((52.0, 80.0), (52.0, 20.0), 10.0, 24.0, 17.0), wh)
        c.stroke_polyline([(52.0, 64.0), (78.0, 46.0)], wh, 8.0)
        c.poly(arrow((66.0, 54.0), (88.0, 38.0), 1.0, 20.0, 14.0), wh)
        c.text(142.0, 34.0, "EXIT 12", 21.0, wh, font_style="bold")
        c.text(142.0, 64.0, "500 m", 20.0, wh, font_style="narrow")
        return True

    if symbol == "junction_diagram_2x1":
        # 2x1 (200x100): crossroads diagram + labels
        c.poly(arrow((100.0, 78.0), (100.0, 22.0), 8.0, 20.0, 14.0), wh)
        c.poly(arrow((100.0, 52.0), (58.0, 52.0), 7.0, 17.0, 12.0), wh)
        c.poly(arrow((100.0, 52.0), (142.0, 52.0), 7.0, 17.0, 12.0), wh)
        c.text(36.0, 52.0, "WEST", 15.0, wh, font_style="narrow")
        c.text(164.0, 52.0, "EAST", 15.0, wh, font_style="narrow")
        return True

    if symbol == "national_speed_limits":
        # 1x2 (100x200): 3 rows: urban 50, rural 90, motorway 130
        c.text(50.0, 24.0, "SPEED", 16.0, wh, font_style="narrow")
        rows = [(60.0, "50", "urban"), (110.0, "90", "rural"), (160.0, "130", "mway")]
        for ry, spd, kind in rows:
            # Left icon
            if kind == "urban":
                c.poly([(18.0, ry + 12), (18.0, ry - 2), (28.0, ry - 11), (38.0, ry - 2), (38.0, ry + 12)], wh)
            elif kind == "rural":
                c.poly([(18.0, ry + 12), (24.0, ry - 10), (32.0, ry - 10), (38.0, ry + 12)], wh)
            else:
                c.poly(rr(16.0, ry - 12, 24.0, 24.0, 3.0), gn)
                c.poly([(20.0, ry + 9), (25.0, ry - 8), (27.0, ry - 8), (26.0, ry + 9)], wh)
                c.poly([(36.0, ry + 9), (31.0, ry - 8), (29.0, ry - 8), (30.0, ry + 9)], wh)
                c.poly(rr(18.0, ry - 2, 20.0, 3.5, 0.5), wh)
            # Right speed circle
            c.ring(68.0, ry, 18.0, 14.0, rd, wh)
            c.text(68.0, ry + 0.5, spd, 14.0 if len(spd) >= 3 else 16.0, bk, font_style="narrow" if len(spd) >= 3 else "bold")
        return True

    if symbol == "river_sign":
        c.text(100.0, 42.0, spec.get("text", "RIVER"), 26.0, bk, font_style="bold")
        pts = [(24.0 + i * 16.0, 66.0 + (4.5 if i % 2 == 0 else -4.5)) for i in range(10)]
        c.stroke_polyline(pts, bl, 4.0)
        return True

    if symbol == "no_through_right":
        c.poly(rr(34.0, 18.0, 13.0, 64.0, 1.5), wh)
        c.poly(rr(44.0, 43.5, 24.0, 13.0, 1.5), wh)
        c.poly(rr(68.0, 32.0, 13.0, 36.0, 2.0), rd)
        return True

    if symbol == "bus_lane":
        c.poly(arrow((32.0, 82.0), (32.0, 20.0), 8.5, 22.0, 16.0), wh)
        draw_bus(c, 66.0, 52.0, 0.82, wh, bl, rr)
        return True

    if symbol == "end_advisory_speed":
        txt = spec.get("text", "60")
        c.text(50.0, 51.0, txt, 38.0 if len(txt) >= 3 else 46.0, wh, font_style="narrow" if len(txt) >= 3 else "bold")
        clip_sq = rr(8.8, 8.8, 82.4, 82.4, 3.5)
        clipped_slash(c, (0.0, 100.0), (100.0, 0.0), 9.5, rd, clip_sq)
        return True

    # ==================== H: Additional panel symbols ====================
    if symbol == "panel_ice":
        cy = y_off(align, h=52.0, pad=2.0) + 26.0
        draw_snowflake(c, 50.0, cy, 15.0, bk)
        return True

    if symbol == "panel_truck":
        cy = y_off(align, h=52.0, pad=2.0) + 26.0
        draw_truck(c, 50.0, cy, 1.05, bk, wh, rr)
        return True

    if symbol == "panel_car":
        cy = y_off(align, h=52.0, pad=2.0) + 26.0
        draw_car(c, 50.0, cy, 1.05, bk)
        return True

    if symbol == "panel_disabled":
        cy = y_off(align, h=52.0, pad=2.0) + 26.0
        draw_wheelchair(c, 50.0, cy, 1.05, bk, wh)
        return True

    if symbol == "panel_bicycle":
        cy = y_off(align, h=52.0, pad=2.0) + 26.0
        draw_bicycle(c, 50.0, cy, 1.05, bk, wh)
        return True

    if symbol == "panel_rain":
        cy = y_off(align, h=52.0, pad=2.0) + 26.0
        # Cloud + rain streaks
        c.circle(40.0, cy - 4.0, 8.5, bk)
        c.circle(50.0, cy - 8.0, 10.0, bk)
        c.circle(61.0, cy - 4.0, 8.0, bk)
        c.poly(rr(38.0, cy - 5.0, 24.0, 9.5, 2.0), bk)
        for rx in (38.0, 48.0, 58.0):
            c.stroke_polyline([(rx, cy + 7.5), (rx - 4.0, cy + 16.0)], bk, 3.0)
        return True

    # ==================== Gap-fill symbols (A21, E04, G05-G10, G19) ====================
    if symbol == "staggered_junction":
        # Bold tapered main road with V-notch tail + staggered left/right side stubs
        c.poly([(45.5, 76.5), (45.5, 46.5), (50.0, 39.5), (54.5, 46.5), (54.5, 76.5), (50.0, 72.5)], bk)
        c.poly(rr(34.5, 62.0, 15.5, 5.2, 0.6), bk)
        c.poly(rr(50.0, 52.0, 15.5, 5.2, 0.6), bk)
        return True

    if symbol == "lane_preselect_3":
        # E04: 3-lane pre-selection (left, straight, right) on blue square
        c.poly(arrow((29.0, 78.0), (29.0, 28.0), 6.2, 14.5, 11.5), wh)
        c.poly(arrow((29.0, 56.0), (14.5, 56.0), 6.0, 13.5, 9.5), wh)
        c.poly(arrow((50.0, 78.0), (50.0, 20.0), 7.0, 17.5, 13.0), wh)
        c.poly(arrow((71.0, 78.0), (71.0, 28.0), 6.2, 14.5, 11.5), wh)
        c.poly(arrow((71.0, 56.0), (85.5, 56.0), 6.0, 13.5, 9.5), wh)
        return True

    if symbol == "confirm_distance_2x1":
        # G05: 2x1 route confirmation board with distances
        c.text(72.0, 36.0, "CITY", 20.0, wh, font_style="bold")
        c.text(152.0, 36.0, "12 km", 18.5, wh, font_style="narrow")
        c.text(72.0, 65.0, "PORT", 20.0, wh, font_style="bold")
        c.text(152.0, 65.0, "28 km", 18.5, wh, font_style="narrow")
        return True

    if symbol == "dir_airport_2x1":
        # G06: 2x1 white direction board with airplane + label + right arrow
        draw_airplane(c, 34.0, 50.0, 0.92, bk, angle_deg=0.0)
        c.text(106.0, 50.5, "AIRPORT", 20.0, bk, font_style="narrow")
        c.poly(arrow((152.0, 50.0), (182.0, 50.0), 7.0, 19.0, 13.0), bk)
        return True

    if symbol == "dir_camping_2x1":
        # G07: 2x1 white direction board with tent icon + label + right arrow
        c.poly([(34.0, 32.0), (50.0, 62.0), (18.0, 62.0)], bk)
        c.poly([(34.0, 46.0), (41.0, 62.0), (27.0, 62.0)], wh)
        c.text(106.0, 50.5, "CAMPING", 19.5, bk, font_style="narrow")
        c.poly(arrow((152.0, 50.0), (182.0, 50.0), 7.0, 19.0, 13.0), bk)
        return True

    if symbol == "dir_hostel_2x1":
        # G08: 2x1 white direction board with bed icon + label + right arrow
        c.poly(rr(18.0, 38.0, 4.0, 24.0, 0.8), bk)
        c.poly(rr(18.0, 51.0, 34.0, 5.0, 0.8), bk)
        c.poly(rr(48.0, 47.0, 4.0, 15.0, 0.8), bk)
        c.circle(26.5, 45.5, 3.8, bk)
        c.poly(rr(32.0, 43.5, 15.0, 6.5, 2.0), bk)
        c.text(106.0, 50.5, "HOSTEL", 20.0, bk, font_style="narrow")
        c.poly(arrow((152.0, 50.0), (182.0, 50.0), 7.0, 19.0, 13.0), bk)
        return True

    if symbol == "dir_detour_2x1":
        # G09: 2x1 yellow detour board with bold label + right arrow
        c.text(88.0, 50.5, "DETOUR", 24.0, bk, font_style="bold")
        c.poly(arrow((148.0, 50.0), (182.0, 50.0), 7.5, 20.0, 14.0), bk)
        return True

    if symbol == "dir_straight_green_2x1":
        # G10: 2x1 green straight direction board
        c.poly(arrow((38.0, 72.0), (38.0, 28.0), 7.5, 20.0, 14.0), wh)
        c.text(118.0, 50.5, "HIGHWAY", 22.0, wh, font_style="bold")
        return True

    if symbol == "mountain_pass_open":
        # G19: white square with mountain silhouette + green OPEN banner
        c.poly([(16.0, 56.0), (42.0, 22.0), (58.0, 44.0), (68.0, 32.0), (84.0, 56.0)], bk)
        c.poly([(34.5, 30.8), (42.0, 20.8), (49.5, 30.8), (44.0, 33.0), (41.0, 30.0)], wh)
        c.poly(rr(14.0, 62.0, 72.0, 22.0, 4.0), gn)
        c.text(50.0, 73.5, "OPEN", 17.5, wh, font_style="bold")
        return True

    # ==================== Minecraft Mount Expansion (_mc) ====================
    if symbol == "mc_happy_ghast_warn":
        draw_mc_happy_ghast(c, 50.0, 60.5, 0.72, bk, warn_bg, rr)
        return True

    if symbol == "mc_ghast_port":
        draw_mc_happy_ghast(c, 50.0, 40.5, 0.92, bk, wh, rr)
        return True

    # ==================== Transit Hub Extensions (F19–F22) ====================
    if symbol == "railway_station":
        # Front-view train + diverging railway tracks & sleepers
        c.poly(rr(43.0, 19.0, 14.0, 3.2, 1.0), bk)
        c.poly(rr(35.5, 22.0, 29.0, 29.0, 4.5), bk)
        c.poly(rr(39.5, 26.0, 21.0, 11.0, 2.0), wh)
        c.circle(42.2, 44.5, 2.6, wh)
        c.circle(57.8, 44.5, 2.6, wh)
        c.stroke_polyline([(42.0, 51.5), (34.0, 61.0)], bk, 3.0)
        c.stroke_polyline([(58.0, 51.5), (66.0, 61.0)], bk, 3.0)
        c.stroke_polyline([(37.5, 55.5), (62.5, 55.5)], bk, 2.4)
        c.stroke_polyline([(34.5, 59.5), (65.5, 59.5)], bk, 2.4)
        return True

    if symbol == "hsr_station":
        # Aerodynamic side-profile bullet train (HSR) over track
        c.poly([(24.0, 30.5), (50.0, 30.5), (63.5, 34.5), (74.5, 41.5), (76.0, 45.5), (73.5, 48.5), (24.0, 48.5)], bk)
        c.poly([(51.0, 34.0), (61.5, 37.2), (66.2, 40.6), (51.0, 40.6)], wh)
        c.poly(rr(26.5, 34.4, 21.5, 6.2, 1.4), wh)
        c.poly(rr(24.0, 43.2, 46.5, 2.0, 0.6), wh)
        c.poly(rr(24.0, 52.0, 52.0, 3.8, 1.0), bk)
        return True

    if symbol == "metro_station":
        # Subway / MRT train framed inside a circular tunnel ring
        c.ring(50.0, 40.0, 21.5, 17.5, bk, wh)
        c.poly(rr(39.5, 28.0, 21.0, 21.5, 4.0), bk)
        c.poly(rr(42.5, 31.5, 15.0, 8.5, 1.8), wh)
        c.circle(44.2, 44.8, 2.0, wh)
        c.circle(55.8, 44.8, 2.0, wh)
        c.stroke_polyline([(44.5, 50.0), (40.5, 56.2)], bk, 2.6)
        c.stroke_polyline([(55.5, 50.0), (59.5, 56.2)], bk, 2.6)
        return True

    if symbol == "cable_car":
        # Diagonal overhead cable + pulley hanger + gondola cabin
        c.stroke_polyline([(24.0, 29.0), (76.0, 19.0)], bk, 3.2)
        c.stroke_polyline([(43.0, 25.4), (57.0, 22.7)], bk, 5.2)
        c.stroke_polyline([(50.0, 24.5), (50.0, 35.5)], bk, 3.2)
        c.poly(rr(34.0, 35.0, 32.0, 23.0, 5.0), bk)
        c.poly(rr(37.5, 38.5, 11.2, 10.0, 1.8), wh)
        c.poly(rr(51.3, 38.5, 11.2, 10.0, 1.8), wh)
        return True

    mc_prohib = {
        "mc_no_horse": (draw_mc_horse_rider, 1.05),
        "mc_no_donkey": (draw_mc_donkey_pack, 1.05),
        "mc_no_camel": (draw_mc_camel, 1.02),
        "mc_no_pig": (draw_mc_pig, 1.12),
        "mc_no_llama": (draw_mc_llama, 1.00),
        "mc_no_nautilus": (draw_mc_nautilus, 1.08),
        "mc_no_strider": (draw_mc_strider, 1.05),
        "mc_no_happy_ghast": (draw_mc_happy_ghast, 1.02),
    }
    if symbol in mc_prohib:
        fn, sc = mc_prohib[symbol]
        clipped_slash(c, (15.0, 15.0), (85.0, 85.0), 8.2, rd, circ_poly(50.0, 50.0, 39.5))
        fn(c, 50.0, 50.5, sc, bk, proh_bg, rr)
        return True

    mc_mandatory = {
        "mc_donkey_path": (draw_mc_donkey_pack, 1.14),
        "mc_camel_path": (draw_mc_camel, 1.10),
        "mc_pig_path": (draw_mc_pig, 1.22),
        "mc_llama_path": (draw_mc_llama, 1.08),
        "mc_nautilus_path": (draw_mc_nautilus, 1.16),
        "mc_strider_path": (draw_mc_strider, 1.14),
    }
    if symbol in mc_mandatory:
        fn, sc = mc_mandatory[symbol]
        fn(c, 50.0, 50.5, sc, wh, bl, rr)
        return True

    return False
