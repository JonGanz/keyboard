"""Preview images of the case from its STL files (no OpenSCAD needed): painter's-algorithm SVG, then PNG via headless Chromium.

Usage: .venv/bin/python tools/case_preview.py build/case docs/img [--side left]
Reads {side}-top.stl and {side}-bottom.stl (+ the PCB outline slab from case/case.py is not needed: the STL pair is enough).
Writes case-fit-test (if fit-test-{side}.stl exists), case-top.svg/png (assembled, seen from above), case-bottom.svg/png (bottom plate from below and from above),
case-exploded.svg/png (top shell lifted, bottom plate lowered). SVG to PNG needs the Chromium of ~/.cache/ms-playwright.
"""
import glob
import math
import os
import struct
import subprocess
import sys

import numpy as np

COLORS = {"top": (0.30, 0.52, 0.80), "bottom": (0.85, 0.55, 0.20), "tray": (0.85, 0.55, 0.20), "plate": (0.30, 0.52, 0.80), "cover": (0.35, 0.70, 0.45)}
LIGHT = np.array([-0.4, -0.5, 0.75])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
PX_PER_MM = 6.0


def chromium():
    found = sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium_headless_shell-*/chrome-headless-shell-linux64/chrome-headless-shell")))
    if not found:
        raise SystemExit("headless Chromium not found under ~/.cache/ms-playwright")
    return found[-1]


def project(tris, azimuth, elevation, offset):
    """Triangles (n,3,3) to screen coordinates, depth and shading; back faces dropped."""
    az, el = math.radians(azimuth), math.radians(elevation)
    rot = np.array([[math.cos(az), -math.sin(az), 0], [math.sin(az), math.cos(az), 0], [0, 0, 1]])
    v = (tris + np.array(offset)) @ rot.T
    n = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
    norm = np.linalg.norm(n, axis=1)
    norm[norm == 0] = 1
    n = n / norm[:, None]
    look = np.array([0.0, math.cos(el), -math.sin(el)])  # viewer at -y, raised by el
    keep = n @ look < 0
    # light is fixed in view space, so tilt it with the camera
    shade = np.clip(n @ LIGHT, 0, 1) * 0.65 + 0.35
    sx = v[:, :, 0]
    sy = v[:, :, 1] * math.sin(el) + v[:, :, 2] * math.cos(el)
    depth = (v[:, :, 1] * math.cos(el) - v[:, :, 2] * math.sin(el)).mean(axis=1)
    return sx[keep], sy[keep], depth[keep], shade[keep]


def read_stl(path):
    with open(path, "rb") as f:
        f.read(80)
        count = struct.unpack("<I", f.read(4))[0]
        data = np.frombuffer(f.read(count * 50), dtype=np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")]))
    return data["v"].astype(float)


def svg_panel(items, azimuth, elevation, title):
    """items: [(triangles, colour, z_offset)]. Returns (svg body, width, height) in px."""
    polys = []
    for tris, color, dz in items:
        sx, sy, depth, shade = project(tris, azimuth, elevation, (0, 0, dz))
        polys.append((sx, sy, depth, shade, color))
    allx = np.concatenate([p[0].ravel() for p in polys])
    ally = np.concatenate([p[1].ravel() for p in polys])
    minx, maxx, miny, maxy = allx.min(), allx.max(), ally.min(), ally.max()
    pad = 8
    entries = []
    for sx, sy, depth, shade, color in polys:
        for i in range(len(depth)):
            entries.append((depth[i], sx[i], sy[i], shade[i], color))
    entries.sort(key=lambda e: -e[0])  # farthest first
    out = []
    for _, xs, ys, shade, color in entries:
        c = "#%02x%02x%02x" % tuple(int(255 * min(1, ch * shade)) for ch in color)
        pts = " ".join(f"{(x - minx + pad) * PX_PER_MM / 6 * 6:.1f},{(maxy - y + pad) * PX_PER_MM:.1f}" for x, y in zip(xs, ys))
        out.append(f'<polygon points="{pts}" fill="{c}" stroke="{c}" stroke-width="0.5"/>')
    w, h = (maxx - minx + 2 * pad) * PX_PER_MM, (maxy - miny + 2 * pad) * PX_PER_MM + 24
    body = f'<text x="8" y="16" font-size="14" font-family="Helvetica, Arial, sans-serif">{title}</text><g transform="translate(0,24)">{"".join(out)}</g>'
    return body, w, h


def write_png(svg_path, png_path, width, height):
    subprocess.run([chromium(), f"--screenshot={png_path}", f"--window-size={int(width)},{int(height)}", "--hide-scrollbars", "--no-sandbox",
                    "--default-background-color=FFFFFFFF", "file://" + os.path.abspath(svg_path)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def write_view(path, panels):
    """panels: [(items, azimuth, elevation, title)] side by side."""
    bodies, x, height = [], 0, 0
    for items, az, el, title in panels:
        body, w, h = svg_panel(items, az, el, title)
        bodies.append(f'<g transform="translate({x:.0f},0)">{body}</g>')
        x += w
        height = max(height, h)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{x:.0f}" height="{height:.0f}" viewBox="0 0 {x:.0f} {height:.0f}">'
           f'<rect width="100%" height="100%" fill="white"/>{"".join(bodies)}</svg>')
    with open(path + ".svg", "w") as f:
        f.write(svg)
    write_png(path + ".svg", path + ".png", x, height)


def main(stl_dir, img_dir, args):
    side = args[args.index("--side") + 1] if "--side" in args else "left"
    paths = {k: os.path.join(stl_dir, f"{side}-{k}.stl") for k in ("tray", "plate", "cover")}
    for path in paths.values():
        if not os.path.isfile(path):
            raise SystemExit(f"missing {path}; run case/case.py first")
    os.makedirs(img_dir, exist_ok=True)
    tray, plate, cover = (read_stl(paths[k]) for k in ("tray", "plate", "cover"))
    az = 20 if side == "left" else -20
    asm = lambda dz=(0, 0, 0): [(tray, COLORS["tray"], dz[0]), (plate, COLORS["plate"], dz[1]), (cover, COLORS["cover"], dz[2])]  # noqa: E731
    write_view(os.path.join(img_dir, "case-top"), [(asm(), az, 40, f"{side} case, assembled, from above")])
    write_view(os.path.join(img_dir, "case-bottom"), [
        ([(tray, COLORS["tray"], 0)], az, 45, "tray, inside (standoffs, battery ribs, rim)"),
        (asm(), az, -40, "assembled, from below")])
    write_view(os.path.join(img_dir, "case-exploded"), [(asm((-30, 12, 36)), az, 30, f"{side} case, exploded (tray, PCB gap, plate, cover)")])
    fits = [os.path.join(stl_dir, f"fit-test-{side}-{k}.stl") for k in ("tray", "plate", "cover")]
    if all(os.path.isfile(f) for f in fits):
        parts = [(read_stl(f), COLORS[k], z) for f, k, z in zip(fits, ("tray", "plate", "cover"), (-30, 12, 36))]
        write_view(os.path.join(img_dir, "case-fit-test"), [(parts, az + 160, 35, "fit test slices (tray, plate, cover), from the north-east"),
                                                            (parts, az, -45, "fit test slices, from below")])


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
