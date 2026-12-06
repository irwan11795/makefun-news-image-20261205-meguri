#!/usr/bin/env python3
"""Simplify Natural Earth 50m land polygons into data/coast.json.

Reads the upstream ne_50m_land.geojson (public domain Natural Earth data),
runs Douglas-Peucker per ring, drops specks, writes compact polygons.
Deterministic: input order preserved, coordinates rounded to 2 decimals.
Usage: python3 tools/simplify_coast.py <in.geojson> <out.json>
"""
import json
import math
import sys


def _perp_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    n = dx * dx + dy * dy
    if n == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / n))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _douglas_peucker(pts, tol):
    if len(pts) <= 2:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]
        bx, by = pts[b]
        worst, worst_i = 0.0, -1
        for i in range(a + 1, b):
            d = _perp_dist(pts[i][0], pts[i][1], ax, ay, bx, by)
            if d > worst:
                worst, worst_i = d, i
        if worst > tol and worst_i > 0:
            keep[worst_i] = True
            stack.append((a, worst_i))
            stack.append((worst_i, b))
    return [p for p, k in zip(pts, keep) if k]


def _ring_area(ring):
    s = 0.0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def main():
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        gj = json.load(f)
    polys = []
    for feat in gj["features"]:
        geom = feat["geometry"]
        rings = []
        if geom["type"] == "Polygon":
            rings = [geom["coordinates"][0]]
        elif geom["type"] == "MultiPolygon":
            rings = [p[0] for p in geom["coordinates"]]
        for ring in rings:
            if _ring_area(ring) < 0.35:  # drop specks / tiny islands
                continue
            pts = [[round(x, 2), round(y, 2)] for x, y in ring]
            simp = _douglas_peucker(pts, 0.4)
            if len(simp) >= 4:
                polys.append(simp)
    polys.sort(key=lambda p: -_ring_area(p))
    with open(dst, "w", encoding="utf-8") as f:
        json.dump({"polys": polys}, f, separators=(",", ":"))
    print(f"{len(polys)} polygons -> {dst}")


if __name__ == "__main__":
    main()
