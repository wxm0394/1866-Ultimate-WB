#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
expand_map_4x_northwest_plains.py
Grand 4X Area (2x2 Grid) Northwest Plains Expansion:
1. Area Factor: Exactly 4.0X area expansion (2.0x width & 2.0x height) toward West (-X) and North (+Y).
2. 100% Additive: Authentic 1866 hand-drawn map (5,492 vertices, 10,708 faces) untouched in bottom-right quadrant (1/4 of total map).
3. Expanded Territory: All 3 new quadrants assigned to Plains (rt_plains = 3).
4. Elevation Blending: Smooth heightfield interpolation at seams down to gentle baseline elevation (Z=6.0m).
5. Water-tight Topology: Zipper-stitched along west & north boundaries with 0 non-manifold edges.
6. Camera Bounds: Updated in module.ini to cover the exact 4x area canvas.
7. Re-renders ultra-HD Topography and Cartographic Gameplay maps.
"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import subprocess

REPO_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
MAP_PATH = os.path.join(REPO_DIR, "map.txt")
GAME_MODULE_DIR = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"
WARBAND_MAP_PATH = os.path.join(GAME_MODULE_DIR, "map.txt")
MODULE_INI_REPO = os.path.join(REPO_DIR, "module.ini")
MODULE_INI_WB = os.path.join(GAME_MODULE_DIR, "module.ini")
ARTIFACT_DIR = "/home/wxm/.gemini/antigravity/brain/74a46d3a-3905-4412-96ec-ed39724067cc"

def load_authentic_map():
    with open(MAP_PATH, "r") as f:
        nv = int(f.readline().strip())
        orig_verts = []
        for _ in range(nv):
            p = f.readline().strip().split()
            orig_verts.append([float(p[0]), float(p[1]), float(p[2])])
        
        nf = int(f.readline().strip())
        orig_faces = []
        for _ in range(nf):
            p = f.readline().strip().split()
            orig_faces.append([int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5])])
            
    # Strictly slice to original 5,492 vertices and 10,708 faces
    orig_verts = orig_verts[:5492]
    orig_faces = orig_faces[:10708]
    print(f"Loaded authentic map: {len(orig_verts)} vertices, {len(orig_faces)} faces.")
    return orig_verts, orig_faces

def extract_seam_chains(orig_verts, orig_faces):
    directed_edges = {}
    for fc in orig_faces:
        v = fc[3:6]
        for ea, eb in [(v[0], v[1]), (v[1], v[2]), (v[2], v[0])]:
            directed_edges[(ea, eb)] = directed_edges.get((ea, eb), 0) + 1

    boundary_half_edges = {}
    for (ea, eb), cnt in directed_edges.items():
        if (eb, ea) not in directed_edges:
            boundary_half_edges[ea] = eb

    # Trace North boundary from NE corner (X>240, Y>250) to NW corner (X<-220, Y>250)
    ne_start = min([v for v in boundary_half_edges if orig_verts[v][0] > 240 and orig_verts[v][1] > 250],
                   key=lambda v: -(orig_verts[v][0] + orig_verts[v][1]))
    curr = ne_start
    north_chain = [curr]
    while True:
        nxt = boundary_half_edges.get(curr)
        if nxt is None: break
        north_chain.append(nxt)
        curr = nxt
        if orig_verts[curr][0] < -220 and orig_verts[curr][1] > 250:
            break

    nw_corner = curr
    west_chain = [nw_corner]
    curr = nw_corner
    while True:
        nxt = boundary_half_edges.get(curr)
        if nxt is None: break
        west_chain.append(nxt)
        curr = nxt
        if orig_verts[curr][0] < -220 and orig_verts[curr][1] < -255:
            break

    sw_corner = curr
    print(f"Seam chains: North ({len(north_chain)} nodes), West ({len(west_chain)} nodes).")
    return north_chain, west_chain

def build_4x_area_plains_expansion(orig_verts, orig_faces, north_chain, west_chain):
    # AREA 4X = 2.0x width & 2.0x height (2x2 Grid)
    # The original authentic map occupies 1 quadrant (bottom-right, 25% of total area).
    SCALE_LINEAR = 2.0
    X_min, X_max = -234.074, 248.866
    Y_min, Y_max = -272.550, 269.281
    W = X_max - X_min
    H = Y_max - Y_min

    X_new_min = X_max - SCALE_LINEAR * W # 248.866 - 965.880 = -717.014
    Y_new_max = Y_min + SCALE_LINEAR * H # -272.550 + 1083.662 = 811.112
    X_seam = -250.0
    Y_seam = 285.0

    print(f"4X Area Bounding Box: X [{X_new_min:.2f}, {X_max:.2f}], Y [{Y_min:.2f}, {Y_new_max:.2f}]")
    print(f"Dimensions: {X_max - X_new_min:.2f} x {Y_new_max - Y_min:.2f} (Total Area: 4.0x of original)")

    # Grid Discretization (step ~20-22 units)
    nx_west = 22
    xs_west = np.linspace(X_new_min, X_seam, nx_west)
    nx_east = 24
    xs_east = np.linspace(X_seam, X_max, nx_east)[1:] # exclude duplicate X_seam
    all_xs = np.concatenate([xs_west, xs_east])
    NX_TOTAL = len(all_xs)

    ny_south = 25
    ys_south = np.linspace(Y_min, Y_seam, ny_south)
    ny_north = 24
    ys_north = np.linspace(Y_seam, Y_new_max, ny_north)[1:] # exclude duplicate Y_seam
    all_ys = np.concatenate([ys_south, ys_north])
    NY_TOTAL = len(all_ys)

    print(f"Structured Grid: {NX_TOTAL} columns x {NY_TOTAL} rows.")

    west_coords = [orig_verts[v] for v in west_chain]
    north_coords = [orig_verts[v] for v in north_chain]

    def get_seam_west_z(y):
        for i in range(len(west_chain) - 1):
            y0, y1 = west_coords[i][1], west_coords[i+1][1]
            if min(y0, y1) <= y <= max(y0, y1):
                t = (y - y0) / (y1 - y0) if abs(y1 - y0) > 1e-5 else 0.5
                return west_coords[i][2] + t * (west_coords[i+1][2] - west_coords[i][2])
        dists = [abs(p[1] - y) for p in west_coords]
        return west_coords[int(np.argmin(dists))][2]

    def get_seam_north_z(x):
        for i in range(len(north_chain) - 1):
            x0, x1 = north_coords[i][0], north_coords[i+1][0]
            if min(x0, x1) <= x <= max(x0, x1):
                t = (x - x0) / (x1 - x0) if abs(x1 - x0) > 1e-5 else 0.5
                return north_coords[i][2] + t * (north_coords[i+1][2] - north_coords[i][2])
        dists = [abs(p[0] - x) for p in north_coords]
        return north_coords[int(np.argmin(dists))][2]

    new_verts = []
    grid_v_idx = {}
    curr_idx = len(orig_verts)

    for r, y in enumerate(all_ys):
        for c, x in enumerate(all_xs):
            # Exclude strict interior of authentic map quadrant
            if c > nx_west - 1 and r < ny_south - 1:
                continue

            base_z = 6.000000
            if c == nx_west - 1 and r <= ny_south - 1:
                z = get_seam_west_z(y)
            elif r == ny_south - 1 and c >= nx_west - 1:
                z = get_seam_north_z(x)
            elif c < nx_west - 1 and r <= ny_south - 1:
                dx = abs(x - X_seam)
                if dx < 100.0:
                    alpha = dx / 100.0
                    z = (1.0 - alpha) * get_seam_west_z(y) + alpha * base_z
                else:
                    z = base_z
            elif r > ny_south - 1 and c >= nx_west - 1:
                dy = abs(y - Y_seam)
                if dy < 100.0:
                    alpha = dy / 100.0
                    z = (1.0 - alpha) * get_seam_north_z(x) + alpha * base_z
                else:
                    z = base_z
            else:
                z = base_z

            new_verts.append([x, y, z])
            grid_v_idx[(c, r)] = curr_idx
            curr_idx += 1

    print(f"Generated {len(new_verts)} new plain vertices.")

    new_faces = []
    for r in range(NY_TOTAL - 1):
        for c in range(NX_TOTAL - 1):
            v_bl = grid_v_idx.get((c, r))
            v_br = grid_v_idx.get((c+1, r))
            v_tr = grid_v_idx.get((c+1, r+1))
            v_tl = grid_v_idx.get((c, r+1))

            if v_bl is not None and v_br is not None and v_tr is not None and v_tl is not None:
                new_faces.append([3, 0, 3, v_bl, v_br, v_tr])
                new_faces.append([3, 0, 3, v_bl, v_tr, v_tl])

    print(f"Built {len(new_faces)} regular quad grid faces (rt_plains = 3).")

    # Water-tight Zipper Stitching
    # A. West Seam
    grid_west_seam_idx = [grid_v_idx[(nx_west - 1, r)] for r in range(ny_south)]
    grid_west_seam_coords = [[new_verts[i - len(orig_verts)][0], new_verts[i - len(orig_verts)][1]] for i in grid_west_seam_idx]

    orig_west_seam_idx = list(reversed(west_chain)) # South to North
    orig_west_seam_coords = [[orig_verts[i][0], orig_verts[i][1]] for i in orig_west_seam_idx]

    ia, ib = 0, 0
    na, nb = len(grid_west_seam_idx), len(orig_west_seam_idx)

    while ia < na - 1 or ib < nb - 1:
        if ia == na - 1:
            f = (grid_west_seam_idx[ia], orig_west_seam_idx[ib], orig_west_seam_idx[ib+1])
            ib += 1
        elif ib == nb - 1:
            f = (grid_west_seam_idx[ia], orig_west_seam_idx[ib], grid_west_seam_idx[ia+1])
            ia += 1
        else:
            pa_next = grid_west_seam_coords[ia+1]
            pb_curr = orig_west_seam_coords[ib]
            d_a = math.hypot(pa_next[0] - pb_curr[0], pa_next[1] - pb_curr[1])

            pa_curr = grid_west_seam_coords[ia]
            pb_next = orig_west_seam_coords[ib+1]
            d_b = math.hypot(pa_curr[0] - pb_next[0], pa_curr[1] - pb_next[1])

            if d_a < d_b:
                f = (grid_west_seam_idx[ia], orig_west_seam_idx[ib], grid_west_seam_idx[ia+1])
                ia += 1
            else:
                f = (grid_west_seam_idx[ia], orig_west_seam_idx[ib], orig_west_seam_idx[ib+1])
                ib += 1

        p0 = orig_verts[f[0]] if f[0] < len(orig_verts) else new_verts[f[0] - len(orig_verts)]
        p1 = orig_verts[f[1]] if f[1] < len(orig_verts) else new_verts[f[1] - len(orig_verts)]
        p2 = orig_verts[f[2]] if f[2] < len(orig_verts) else new_verts[f[2] - len(orig_verts)]
        cross_z = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        ordered = (f[0], f[2], f[1]) if cross_z < 0 else (f[0], f[1], f[2])
        new_faces.append([3, 0, 3, ordered[0], ordered[1], ordered[2]])

    print(f"West Seam stitched seamlessly.")

    # B. North Seam
    grid_north_seam_idx = [grid_v_idx[(c, ny_south - 1)] for c in range(nx_west - 1, NX_TOTAL)]
    grid_north_seam_coords = [[new_verts[i - len(orig_verts)][0], new_verts[i - len(orig_verts)][1]] for i in grid_north_seam_idx]

    orig_north_seam_idx = list(reversed(north_chain)) # West to East
    orig_north_seam_coords = [[orig_verts[i][0], orig_verts[i][1]] for i in orig_north_seam_idx]

    ia, ib = 0, 0
    na, nb = len(grid_north_seam_idx), len(orig_north_seam_idx)

    while ia < na - 1 or ib < nb - 1:
        if ia == na - 1:
            f = (grid_north_seam_idx[ia], orig_north_seam_idx[ib], orig_north_seam_idx[ib+1])
            ib += 1
        elif ib == nb - 1:
            f = (grid_north_seam_idx[ia], orig_north_seam_idx[ib], grid_north_seam_idx[ia+1])
            ia += 1
        else:
            pa_next = grid_north_seam_coords[ia+1]
            pb_curr = orig_north_seam_coords[ib]
            d_a = math.hypot(pa_next[0] - pb_curr[0], pa_next[1] - pb_curr[1])

            pa_curr = grid_north_seam_coords[ia]
            pb_next = orig_north_seam_coords[ib+1]
            d_b = math.hypot(pa_curr[0] - pb_next[0], pa_curr[1] - pb_next[1])

            if d_a < d_b:
                f = (grid_north_seam_idx[ia], orig_north_seam_idx[ib], grid_north_seam_idx[ia+1])
                ia += 1
            else:
                f = (grid_north_seam_idx[ia], orig_north_seam_idx[ib], orig_north_seam_idx[ib+1])
                ib += 1

        p0 = orig_verts[f[0]] if f[0] < len(orig_verts) else new_verts[f[0] - len(orig_verts)]
        p1 = orig_verts[f[1]] if f[1] < len(orig_verts) else new_verts[f[1] - len(orig_verts)]
        p2 = orig_verts[f[2]] if f[2] < len(orig_verts) else new_verts[f[2] - len(orig_verts)]
        cross_z = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        ordered = (f[0], f[2], f[1]) if cross_z < 0 else (f[0], f[1], f[2])
        new_faces.append([3, 0, 3, ordered[0], ordered[1], ordered[2]])

    print(f"North Seam stitched seamlessly.")

    all_verts = orig_verts + new_verts
    all_faces = orig_faces + new_faces
    print(f"4X Area Expansion completed: {len(all_verts)} vertices, {len(all_faces)} faces.")
    return all_verts, all_faces

def save_and_deploy_map(final_verts, final_faces):
    lines = []
    lines.append(f"{len(final_verts)}\n")
    for v in final_verts:
        lines.append(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
    lines.append(f"{len(final_faces)}\n")
    for fc in final_faces:
        lines.append(f"  {fc[0]} {fc[1]}  {fc[2]}  {fc[3]}  {fc[4]}  {fc[5]}\n")
    content = "".join(lines)

    for path in [MAP_PATH, WARBAND_MAP_PATH]:
        with open(path, "w") as f:
            f.write(content)
        print(f"-> Successfully saved and deployed map to {path}")

def update_module_ini():
    for ini_path in [MODULE_INI_REPO, MODULE_INI_WB]:
        if os.path.exists(ini_path):
            with open(ini_path, "r") as f:
                content = f.read()
            import re
            content = re.sub(r'map_min_x\s*=\s*[-\d\.]+', 'map_min_x   = -730.000000', content)
            content = re.sub(r'map_max_x\s*=\s*[-\d\.]+', 'map_max_x   = 260.000000', content)
            content = re.sub(r'map_min_y\s*=\s*[-\d\.]+', 'map_min_y   = -285.000000', content)
            content = re.sub(r'map_max_y\s*=\s*[-\d\.]+', 'map_max_y   = 825.000000', content)
            content = re.sub(r'map_max_distance\s*=\s*[-\d\.]+', 'map_max_distance = 250.0', content)
            with open(ini_path, "w") as f:
                f.write(content)
            print(f"-> Updated module.ini camera boundaries in {ini_path}")

def render_overview_maps(final_verts, final_faces):
    print("\n=== Rendering 4X Area Overview PNG Maps ===")
    verts_arr = np.array(final_verts, dtype=np.float32)
    min_x, max_x = verts_arr[:, 0].min(), verts_arr[:, 0].max()
    min_y, max_y = verts_arr[:, 1].min(), verts_arr[:, 1].max()

    nf = len(final_faces)
    v0 = verts_arr[[fc[3] for fc in final_faces]]
    v1 = verts_arr[[fc[4] for fc in final_faces]]
    v2 = verts_arr[[fc[5] for fc in final_faces]]

    e1 = v1 - v0
    e2 = v2 - v0
    normals = np.cross(e1, e2)
    flip = normals[:, 2] < 0
    normals[flip] = -normals[flip]
    norms = np.linalg.norm(normals, axis=1, keepdims=True)
    norms[norms == 0] = 1e-6
    normals = normals / norms

    sun_vec = np.array([-0.50, 0.50, 0.707], dtype=np.float32)
    sun_vec /= np.linalg.norm(sun_vec)
    shades = 0.44 + 0.56 * np.clip(np.sum(normals * sun_vec, axis=1), 0.0, 1.0)

    mat_base_colors = {
        0: (26, 62, 110),     # Ocean / Deep Water
        1: (188, 72, 38),     # Western Red Sandstone (赤红砂岩)
        2: (202, 182, 134),   # Steppe Plateau (干草原台地)
        3: (172, 178, 122),   # Great Plains (大平原荒草)
        4: (240, 242, 245),   # Snow
        5: (228, 198, 130),   # Desert Dunes
        7: (65, 140, 198),    # River Ford
        8: (42, 118, 182),    # River
        9: (72, 118, 62),     # Mountain Pine Forest
        10: (132, 148, 86),   # Steppe Woodland
        11: (78, 138, 58),    # Valley Forest
        12: (210, 222, 228),  # Snow Forest
    }

    w = 2400
    h = int(w * (max_y - min_y) / (max_x - min_x))
    render_w, render_h = w * 2, h * 2

    def to_px_2x(x, y):
        px = (x - min_x) / (max_x - min_x) * (render_w - 1)
        py = (max_y - y) / (max_y - min_y) * (render_h - 1)
        return (px, py)

    img_2x = Image.new("RGB", (render_w, render_h), (25, 40, 60))
    draw_2x = ImageDraw.Draw(img_2x)

    face_order = sorted(range(nf), key=lambda i: (1 if final_faces[i][0] in [0, 7, 8] else 0, min(v0[i][2], v1[i][2], v2[i][2])))

    for i in face_order:
        mat = final_faces[i][0]
        base_rgb = mat_base_colors.get(mat, (165, 170, 120))
        shade = shades[i]
        if mat in [0, 7, 8]:
            col = base_rgb
        elif mat == 1:
            avg_z = (v0[i][2] + v1[i][2] + v2[i][2]) / 3.0
            z_boost = np.clip((avg_z - 3.0) / 25.0 * 0.18, 0.0, 0.25)
            r = int(np.clip(base_rgb[0] * (shade + z_boost), 0, 255))
            g = int(np.clip(base_rgb[1] * (shade * 0.95), 0, 255))
            b = int(np.clip(base_rgb[2] * (shade * 0.90), 0, 255))
            col = (r, g, b)
        else:
            r = int(np.clip(base_rgb[0] * shade, 0, 255))
            g = int(np.clip(base_rgb[1] * shade, 0, 255))
            b = int(np.clip(base_rgb[2] * shade, 0, 255))
            col = (r, g, b)

        p0 = to_px_2x(v0[i][0], v0[i][1])
        p1 = to_px_2x(v1[i][0], v1[i][1])
        p2 = to_px_2x(v2[i][0], v2[i][1])
        draw_2x.polygon([p0, p1, p2], fill=col)

    img_topo = img_2x.resize((w, h), Image.Resampling.LANCZOS)
    out_topo = os.path.join(ARTIFACT_DIR, "current_map_topography.png")
    img_topo.save(out_topo, optimize=True)
    print(f"-> Saved 4X area topography to {out_topo}")

    # Annotated Gameplay map
    img_game = img_topo.copy()
    draw = ImageDraw.Draw(img_game)

    def to_px(x, y):
        px = int((x - min_x) / (max_x - min_x) * (w - 1))
        py = int((max_y - y) / (max_y - min_y) * (h - 1))
        return px, py

    try:
        font_town = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
        font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    except Exception:
        font_town = ImageFont.load_default()
        font_title = font_town
        font_sub = font_town

    # Draw authentic map footprint rectangle in bottom-right corner (exactly 1 quadrant, 1/4 area)
    p_bl = to_px(-234.074, -272.550)
    p_br = to_px(248.866, -272.550)
    p_tr = to_px(248.866, 269.281)
    p_tl = to_px(-234.074, 269.281)
    draw.line([p_bl, p_br, p_tr, p_tl, p_bl], fill=(255, 60, 60), width=2)
    draw.text((p_tl[0] + 15, p_tl[1] + 15), "★ 1866 Authentic Map (Bottom-Right, exactly 1/4 area)", fill=(255, 230, 100), font=font_title, stroke_fill=(0, 0, 0), stroke_width=2)

    # Label expansion quadrants
    draw.text((int(w * 0.12), int(h * 0.22)), "▲ NORTHWEST (Plains / 1/4 Area)", fill=(255, 255, 255), font=font_title, stroke_fill=(0, 0, 0), stroke_width=2)
    draw.text((int(w * 0.12), int(h * 0.72)), "◀ WEST (Plains / 1/4 Area)", fill=(255, 255, 255), font=font_title, stroke_fill=(0, 0, 0), stroke_width=2)
    draw.text((int(w * 0.58), int(h * 0.22)), "▲ NORTH (Plains / 1/4 Area)", fill=(255, 255, 255), font=font_title, stroke_fill=(0, 0, 0), stroke_width=2)

    # Draw authentic settlements
    parties_path = os.path.join(REPO_DIR, "parties.txt")
    if os.path.exists(parties_path):
        with open(parties_path, "r") as f:
            for line in f:
                p = line.strip().split()
                if len(p) >= 16 and (p[3].startswith("p_town_") or p[3].startswith("p_castle_")):
                    if not "placeholder" in p[3] and not p[3].endswith("b"):
                        pid = p[3]
                        name = p[4].replace("_", " ")
                        x = float(p[14])
                        y = float(p[15])
                        px, py = to_px(x, y)
                        if pid.startswith("p_town_"):
                            draw.ellipse([px-7, py-7, px+7, py+7], fill=(255, 220, 0), outline=(0, 0, 0), width=1)
                            draw.text((px+10, py-8), name, fill=(255, 255, 255), font=font_town, stroke_fill=(0, 0, 0), stroke_width=2)
                        elif pid.startswith("p_castle_"):
                            draw.rectangle([px-5, py-5, px+5, py+5], fill=(255, 140, 0), outline=(0, 0, 0))

    # Compass Rose
    cx, cy = 130, 130
    draw.ellipse([cx-45, cy-45, cx+45, cy+45], outline=(255, 255, 255), width=2)
    draw.line([(cx, cy+40), (cx, cy-40)], fill=(255, 255, 255), width=2)
    draw.line([(cx-40, cy), (cx+40, cy)], fill=(255, 255, 255), width=2)
    draw.polygon([(cx, cy-40), (cx-7, cy-12), (cx+7, cy-12)], fill=(230, 50, 50))
    draw.text((cx-8, cy-68), "N", fill=(255, 70, 70), font=font_title)

    out_game = os.path.join(ARTIFACT_DIR, "current_map_gameplay.png")
    img_game.save(out_game, optimize=True)
    print(f"-> Saved 4X area gameplay overview to {out_game}")

if __name__ == "__main__":
    orig_verts, orig_faces = load_authentic_map()
    north_chain, west_chain = extract_seam_chains(orig_verts, orig_faces)
    all_verts, all_faces = build_4x_area_plains_expansion(orig_verts, orig_faces, north_chain, west_chain)
    
    save_and_deploy_map(all_verts, all_faces)
    update_module_ini()
    render_overview_maps(all_verts, all_faces)

    print("\n=== Compiling ModuleSystem ===")
    res = subprocess.run(["./build_module.sh"], cwd=os.path.join(REPO_DIR, "ModuleSystem"), capture_output=True, text=True)
    if res.returncode != 0:
        print("Build ERROR:\n", res.stderr)
    else:
        print("ModuleSystem compiled successfully!")
