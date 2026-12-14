#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
restore_authentic_rotated_map.py
Restores authentic 1866 Western reload / Remastered CN map:
1. 100% Authentic Hand-drawn Geometry: exactly 5,492 vertices & 10,708 faces.
2. 180° Upright Rotation: x' = -x, y' = -y, z' = z.
3. Plateau White Snow Rendering -> Western Red Sandstone (mat 4 and mat 12 -> mat 1).
4. Restores module.ini camera boundaries to match authentic map bounds.
5. Re-renders high-definition 2D & 3D Hillshaded Topography & Gameplay PNGs.
6. Builds ModuleSystem to guarantee full synchronization.
"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import subprocess

REPO_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
GAME_MODULE_DIR = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"
SRC_MAP = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866 Wsetern reload/map.txt"
ARTIFACT_DIR = "/home/wxm/.gemini/antigravity/brain/74a46d3a-3905-4412-96ec-ed39724067cc"

# 1. Read authentic map.txt and apply 180° rotation & red sandstone substitution
print(f"Loading authentic map from {SRC_MAP}...")
with open(SRC_MAP, "r") as f:
    nv = int(f.readline().strip())
    new_verts = []
    for _ in range(nv):
        parts = f.readline().strip().split()
        x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
        # 180° rotation: -x, -y, z
        new_verts.append((-x, -y, z))

    nf = int(f.readline().strip())
    new_faces = []
    white_replaced_count = 0
    for _ in range(nf):
        p = f.readline().strip().split()
        mat, u1, u2, v0, v1, v2 = int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5])
        
        # Replace white snow/plateau rendering (mat 4 and mat 12) with Western Red Sandstone (mat 1)
        if mat in [4, 12]:
            mat = 1
            white_replaced_count += 1
            
        new_faces.append([mat, u1, u2, v0, v1, v2])

print(f"Processed authentic map: {nv} vertices, {nf} faces.")
print(f"Replaced {white_replaced_count} white snow/plateau faces with Western Red Sandstone (mat 1).")

# 2. Save map.txt to repo and game module
for dst_path in [os.path.join(REPO_DIR, "map.txt"), os.path.join(GAME_MODULE_DIR, "map.txt")]:
    with open(dst_path, "w") as f:
        f.write(f"{nv}\n")
        for v in new_verts:
            f.write(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f} \n")
        f.write(f"{nf}\n")
        for fc in new_faces:
            f.write(f"  {fc[0]} {fc[1]}  {fc[2]}  {fc[3]}  {fc[4]}  {fc[5]} \n")
    print(f"-> Saved authentic upright red-sandstone map to {dst_path}")

# 3. Update module.ini camera boundaries
for ini_path in [os.path.join(REPO_DIR, "module.ini"), os.path.join(GAME_MODULE_DIR, "module.ini")]:
    if os.path.exists(ini_path):
        with open(ini_path, "r") as f:
            content = f.read()
        import re
        content = re.sub(r'map_min_x\s*=\s*[-\d\.]+', 'map_min_x   = -240.000000', content)
        content = re.sub(r'map_max_x\s*=\s*[-\d\.]+', 'map_max_x   = 255.000000', content)
        content = re.sub(r'map_min_y\s*=\s*[-\d\.]+', 'map_min_y   = -275.000000', content)
        content = re.sub(r'map_max_y\s*=\s*[-\d\.]+', 'map_max_y   = 275.000000', content)
        with open(ini_path, "w") as f:
            f.write(content)
        print(f"-> Updated module.ini camera boundaries in {ini_path}")

# 4. Render High-Resolution PNG Maps
print("\n=== Rendering High-Resolution PNG Maps ===")
verts_arr = np.array(new_verts, dtype=np.float32)
min_x, max_x = verts_arr[:, 0].min(), verts_arr[:, 0].max()
min_y, max_y = verts_arr[:, 1].min(), verts_arr[:, 1].max()
min_z, max_z = verts_arr[:, 2].min(), verts_arr[:, 2].max()
print(f"Map Extent: X [{min_x:.2f}, {max_x:.2f}], Y [{min_y:.2f}, {max_y:.2f}], Elevation Z [{min_z:.2f}, {max_z:.2f}]")

v0 = verts_arr[[fc[3] for fc in new_faces]]
v1 = verts_arr[[fc[4] for fc in new_faces]]
v2 = verts_arr[[fc[5] for fc in new_faces]]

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
shades = 0.42 + 0.58 * np.clip(np.sum(normals * sun_vec, axis=1), 0.0, 1.0)

mat_base_colors = {
    0: (26, 62, 110),     # Ocean / Deep Water
    1: (188, 72, 38),     # Western Red Sandstone (赤红砂岩)
    2: (202, 182, 134),   # Steppe Plateau (干草原台地)
    3: (188, 168, 116),   # Great Plains (大平原荒草)
    4: (240, 242, 245),   # Snow (Future North)
    5: (228, 198, 130),   # Desert Dunes (索诺拉沙漠沙丘)
    7: (65, 140, 198),    # River Ford (浅滩涉水渡口)
    8: (42, 118, 182),    # River Channels (格兰德河/佩科斯河)
    9: (72, 118, 62),     # Mountain Pine Forest (高山针叶林)
    10: (132, 148, 86),   # Steppe Woodland (干草原疏林)
    11: (78, 138, 58),    # Valley Forest (河谷绿洲林地)
    12: (210, 222, 228),  # Snow Forest (Future North)
}

# Image dimensions: 2400 width with 2x supersampling
w = 2400
h = int(w * (max_y - min_y) / (max_x - min_x))
render_w, render_h = w * 2, h * 2

def to_px_2x(x, y):
    px = (x - min_x) / (max_x - min_x) * (render_w - 1)
    py = (max_y - y) / (max_y - min_y) * (render_h - 1)
    return (px, py)

img_2x = Image.new("RGB", (render_w, render_h), (25, 40, 60))
draw_2x = ImageDraw.Draw(img_2x)

# Sort faces: ground first, water, then mountains
face_order = sorted(range(nf), key=lambda i: (1 if new_faces[i][0] in [0, 7, 8] else 0, min(v0[i][2], v1[i][2], v2[i][2])))

for i in face_order:
    mat = new_faces[i][0]
    base_rgb = mat_base_colors.get(mat, (160, 150, 130))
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

print("Downsampling 2x buffer with Lanczos filter to 1x...")
img_topo = img_2x.resize((w, h), Image.Resampling.LANCZOS)

# Save pure topography
out_topo_1 = os.path.join(ARTIFACT_DIR, "authentic_map_topography.png")
out_topo_2 = os.path.join(ARTIFACT_DIR, "current_map_topography.png")
img_topo.save(out_topo_1, optimize=True)
img_topo.save(out_topo_2, optimize=True)
print(f"-> Saved pure topography to {out_topo_1}")

# 5. Render Cartographic Gameplay Map with Settlements & Compass
print("Rendering annotated gameplay map...")
img_game = img_topo.copy()
draw = ImageDraw.Draw(img_game)

def to_px(x, y):
    px = int((x - min_x) / (max_x - min_x) * (w - 1))
    py = int((max_y - y) / (max_y - min_y) * (h - 1))
    return px, py

# Load font
try:
    font_town = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    font_castle = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
    font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
    font_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except Exception:
    font_town = ImageFont.load_default()
    font_castle = font_town
    font_title = font_town
    font_sub = font_town

# Parse parties.txt for actual settlement positions
parties_path = os.path.join(REPO_DIR, "parties.txt")
settlements = []
if os.path.exists(parties_path):
    with open(parties_path, "r") as f:
        for line in f:
            p = line.strip().split()
            if len(p) >= 15 and (p[3].startswith("p_town_") or p[3].startswith("p_castle_") or p[3].startswith("p_village_") or "bridge" in p[3]):
                pid = p[3]
                name = p[4].replace("_", " ")
                x = float(p[14])
                y = float(p[15])
                settlements.append({"id": pid, "name": name, "x": x, "y": y})

# Draw settlements
for s in settlements:
    pid = s["id"]
    name = s["name"]
    px, py = to_px(s["x"], s["y"])
    
    if "bridge" in pid:
        draw.ellipse([px-4, py-4, px+4, py+4], fill=(255, 230, 40), outline=(0, 0, 0))
    elif pid.startswith("p_town_") and not pid.endswith("b") and not "placeholder" in pid:
        if any(x in pid for x in ["town_1", "town_2", "town_3", "town_9"]): # USA
            draw.ellipse([px-10, py-10, px+10, py+10], fill=(20, 110, 240), outline=(255, 255, 255), width=2)
            draw.text((px+14, py-10), f"★ {name} (USA)", fill=(255, 255, 255), font=font_town, stroke_fill=(0, 0, 0), stroke_width=2)
        elif any(x in pid for x in ["town_4", "town_5", "town_6"]): # Mexico
            draw.ellipse([px-10, py-10, px+10, py+10], fill=(30, 180, 60), outline=(255, 255, 255), width=2)
            draw.text((px+14, py-10), f"★ {name} (MEX)", fill=(180, 255, 180), font=font_town, stroke_fill=(0, 0, 0), stroke_width=2)
        elif any(x in pid for x in ["town_7", "town_8"]): # Native Indian
            draw.ellipse([px-10, py-10, px+10, py+10], fill=(230, 60, 40), outline=(255, 255, 255), width=2)
            draw.text((px+14, py-10), f"▲ {name} (IND)", fill=(255, 210, 160), font=font_town, stroke_fill=(0, 0, 0), stroke_width=2)
        else:
            draw.ellipse([px-8, py-8, px+8, py+8], fill=(220, 220, 220), outline=(0, 0, 0), width=2)
            draw.text((px+12, py-9), name, fill=(240, 240, 240), font=font_town, stroke_fill=(0, 0, 0), stroke_width=2)
    elif pid.startswith("p_castle_") and not "placeholder" in pid:
        draw.rectangle([px-7, py-7, px+7, py+7], fill=(245, 190, 40), outline=(0, 0, 0), width=2)
        draw.text((px+11, py-7), name, fill=(255, 245, 190), font=font_castle, stroke_fill=(0, 0, 0), stroke_width=2)
    elif pid.startswith("p_village_") and not pid.endswith("b") and not "placeholder" in pid:
        draw.ellipse([px-4, py-4, px+4, py+4], fill=(255, 255, 255), outline=(0, 0, 0))

# Compass indicator
cx, cy = 130, 130
draw.ellipse([cx-45, cy-45, cx+45, cy+45], outline=(255, 255, 255), width=2)
draw.line([(cx, cy+40), (cx, cy-40)], fill=(255, 255, 255), width=2)
draw.line([(cx-40, cy), (cx+40, cy)], fill=(255, 255, 255), width=2)
draw.polygon([(cx, cy-40), (cx-7, cy-12), (cx+7, cy-12)], fill=(230, 50, 50))
draw.text((cx-8, cy-68), "N", fill=(255, 70, 70), font=font_title)
draw.text((cx-7, cy+46), "S", fill=(255, 255, 255), font=font_sub)
draw.text((cx-68, cy-10), "W", fill=(255, 255, 255), font=font_sub)
draw.text((cx+50, cy-10), "E", fill=(255, 255, 255), font=font_sub)

# Title banner
draw.text((w // 2 - 420, 30), "1866: Western Reloaded — Authentic Handcrafted Map", fill=(255, 235, 180), font=font_title, stroke_fill=(0, 0, 0), stroke_width=2)
draw.text((w // 2 - 320, 70), "180° Upright Direction | Red Sandstone Mountain Rendering | 5,492 Vertices", fill=(200, 220, 240), font=font_sub, stroke_fill=(0, 0, 0), stroke_width=1)

out_game_1 = os.path.join(ARTIFACT_DIR, "authentic_map_gameplay.png")
out_game_2 = os.path.join(ARTIFACT_DIR, "current_map_gameplay.png")
img_game.save(out_game_1, optimize=True)
img_game.save(out_game_2, optimize=True)
print(f"-> Saved annotated gameplay map to {out_game_1}")

# 6. Compile ModuleSystem
print("\n=== Compiling ModuleSystem ===")
res = subprocess.run(["./build_module.sh"], cwd=os.path.join(REPO_DIR, "ModuleSystem"), capture_output=True, text=True)
if res.returncode != 0:
    print("Build ERROR:\n", res.stderr)
else:
    print("ModuleSystem compiled successfully!")
