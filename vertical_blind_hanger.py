#!/usr/bin/env python3
"""
Vertical blind hanger - parametric replacement part
====================================================
Reverse-engineered replacement for a discontinued vertical blind hanger.
Dimensions verified with calipers against the original part; the geometry
generated with the default values below has been printed and tested.

Body and hook: fixed outline (organic shape taken from the original part).
Head, fork, pins and thickness: parametric, adjust the values below.

Requirements:  pip install numpy shapely trimesh manifold3d
Usage:         python3 vertical_blind_hanger.py
Output:        vertical-blind-hanger.stl (in the current folder)

Author: Andreas Leinweber - License: MIT
"""
import numpy as np
import trimesh
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union

# ================= PARAMETERS (mm) =================
L          = 51.35   # total length (hook end to arm tips)
T          = 4.6     # thickness (Z)
# Head / fork
HEAD_W     = 10.05   # head width (= FORK_GAP + 2 x arm width)
HEAD_LEN   = 13.5    # head length, from body shoulder to arm tips
FORK_GAP   = 6.45    # clear gap between the two arms
FORK_DEPTH = 10.0    # depth of the fork slot
TAPER_H    = 0.0     # height of chamfered shoulders head->body (0 = step, as printed)
# Pins (round, pointing inwards towards each other)
PIN_D      = 2.82    # pin diameter
PIN_GAP    = 3.23    # gap between the pin tips
PIN_BELOW  = 1.6     # pin centre below the start of the rounded arm tip
SECTIONS   = 64      # smoothness of round features
OUT_FILE   = "vertical-blind-hanger.stl"
# ===================================================

# Body + hook outline (x, y in mm), ends at y = BODY_TOP.
# Measured from the tested print; not parametric.
BODY_TOP = 37.85
BODY_OUTLINE = [
    (5.022, 37.850),
    (2.890, 37.823),
    (3.091, 14.031),
    (2.602, 13.163),
    (1.794, 13.042),
    (1.760, 13.116),
    (1.720, 13.158),
    (1.686, 13.179),
    (1.630, 13.197),
    (1.591, 13.200),
    (1.552, 13.195),
    (1.497, 13.173),
    (0.583, 12.519),
    (-0.023, 11.735),
    (-0.462, 10.233),
    (-0.674, 7.318),
    (-0.604, 3.472),
    (-0.596, 3.418),
    (-0.562, 3.353),
    (-0.280, 2.990),
    (-0.253, 2.961),
    (-0.201, 2.929),
    (-0.123, 2.912),
    (0.508, 2.911),
    (0.583, 2.934),
    (0.630, 2.969),
    (0.655, 2.999),
    (1.170, 3.961),
    (1.190, 4.018),
    (1.125, 7.431),
    (1.766, 7.973),
    (2.351, 7.973),
    (3.083, 7.657),
    (3.410, 6.984),
    (3.433, 6.953),
    (3.478, 6.916),
    (3.532, 6.894),
    (3.584, 6.888),
    (3.650, 2.821),
    (3.371, 1.736),
    (2.741, 0.940),
    (1.623, 0.217),
    (0.505, 0.000),
    (-0.475, 0.145),
    (-1.803, 0.940),
    (-2.922, 3.182),
    (-3.131, 11.210),
    (-2.992, 15.044),
    (-3.056, 37.823),
    (-5.023, 37.850)
]


def build():
    arm_w = (HEAD_W - FORK_GAP) / 2
    tip_r = arm_w / 2                      # radius of the rounded arm tips
    top = L
    head_base = top - HEAD_LEN

    # body: shift so that it meets the head base
    body = Polygon(BODY_OUTLINE).buffer(0)
    body = Polygon([(x, y + (head_base - BODY_TOP)) for x, y in body.exterior.coords])

    # head block with optional chamfered shoulders
    body_w = 6.0
    parts = [box(-HEAD_W / 2, head_base + TAPER_H - 0.05, HEAD_W / 2, top - FORK_DEPTH)]
    if TAPER_H > 0:
        parts.append(Polygon([(-body_w / 2, head_base - 0.05), (body_w / 2, head_base - 0.05),
                              (HEAD_W / 2, head_base + TAPER_H), (-HEAD_W / 2, head_base + TAPER_H)]))
    else:
        parts[0] = box(-HEAD_W / 2, head_base - 0.05, HEAD_W / 2, top - FORK_DEPTH)

    # two arms with rounded tips
    for s in (1, -1):
        x0, x1 = sorted((s * FORK_GAP / 2, s * HEAD_W / 2))
        parts.append(box(x0, top - FORK_DEPTH - 0.05, x1, top - tip_r))
        parts.append(Point((x0 + x1) / 2, top - tip_r).buffer(tip_r, SECTIONS))

    outline = unary_union([body] + parts).buffer(0)
    if outline.geom_type == "MultiPolygon":
        outline = max(outline.geoms, key=lambda g: g.area)

    outline = outline.simplify(0.002).buffer(0)
    solid = trimesh.creation.extrude_polygon(outline, height=T)
    solid.merge_vertices()
    solid.fix_normals()

    # pins
    pin_y = top - tip_r - PIN_BELOW
    pins = []
    for s in (1, -1):
        tip_x, base_x = s * PIN_GAP / 2, s * (FORK_GAP / 2 + 0.2)   # 0.2 mm into the arm
        c = trimesh.creation.cylinder(radius=PIN_D / 2, height=abs(base_x - tip_x), sections=SECTIONS)
        c.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
        c.apply_translation([(base_x + tip_x) / 2, pin_y, T / 2])
        pins.append(c)

    return trimesh.boolean.union([solid] + pins, engine="manifold")


if __name__ == "__main__":
    part = build()
    part.export(OUT_FILE)
    print(f"Saved {OUT_FILE} | watertight: {part.is_watertight} | "
          f"volume: {part.volume:.1f} mm3 | size: {np.round(part.extents, 2)} mm")
