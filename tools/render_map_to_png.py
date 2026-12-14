#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
render_map_to_png.py
Renders current map.txt into high-resolution PNG images:
1. current_map_topography.png: Pure 3D hillshaded terrain topography.
2. current_map_gameplay.png: Terrain + settlements, forts, bridges & regional annotations.
"""

import os
import re
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
MAP_PATH = os.path.join(REPO_DIR, "map.txt")
PARTIES_PATH = os.path.join(REPO_DIR, "ModuleSystem/module_parties.py")
ARTIFACT_DIR = "/home/wxm/.gemini/antigravity/brain/74a46d3a-3905-4412-96ec-ed39724067cc"

# 1. Load map.txt
with open(MAP_PATH, "r") as f:
    nv = int(f.readline().strip())
    verts = []
    for _ in range(nv):
        p = f.readline().strip().split()
        verts.append([float(p[0]), float(p[1]), float(p[2])])
    
    nf = int(f.readline().strip())
    faces = []
    for _ in range(nf):
        p = f.readline().strip().split()
        faces.append([int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5])])

verts = np.array(verts, dtype=np.float32)
print(f"Loaded map.txt: {nv} vertices, {nf} faces.")

# Bounding box
min_x, max_x = verts[:, 0].min(), verts[:, 0].max()
min_y, max_y = verts[:, 1].min(), verts[:, 1].max()
min_z, max_z = verts[:, 2].min(), verts[:, 2].max()
print(f"Bounding Box: X [{min_x:.2f}, {max_x:.2f}], Y [{min_y:.2f}, {max_y:.2f}], Z [{min_z:.2f}, {max_z:.2f}]")

# 2. Compute 3D Face Normals and Hillshading Illumination
v0 = verts[[fc[3] for fc in faces]]
v1 = verts[[fc[4] for fc in faces]]
v2 = verts[[fc[5] for fc in faces]]

e1 = v1 - v0
e2 = v2 - v0
normals = np.cross(e1, e2)
# Ensure outward / upward pointing normals
flip = normals[:, 2] < 0
normals[flip] = -normals[flip]

norms = np.linalg.norm(normals, axis=1, keepdims=True)
norms[norms == 0] = 1e-6
normals = normals / norms

# Sun illumination from North-West (Azimuth 315°, altitude 48°)
# In upright coordinate system: -X is West, +Y is North, +Z is Up
sun_vec = np.array([-0.50, 0.50, 0.707], dtype=np.float32)
sun_vec /= np.linalg.norm(sun_vec)

sun_dots = np.sum(normals * sun_vec, axis=1)
# Shading factor: ambient (0.42) + diffuse (0.58)
# Water faces have flat lighting
shades = 0.42 + 0.58 * np.clip(sun_dots, 0.0, 1.0)

# Western Color Palette (RGB)
mat_base_colors = {
    0: (26, 62, 110),     # Deep Water / Ocean
    1: (188, 72, 38),     # Western Red Sandstone (赤红砂岩)
    2: (202, 182, 134),   # Steppe Plateau (干草原台地)
    3: (188, 168, 116),   # Great Plains (大平原荒草)
    4: (240, 242, 245),   # Snow (雪原)
    5: (228, 198, 130),   # Desert Dunes (索诺拉沙漠沙丘)
    7: (65, 140, 198),    # River Ford (浅滩涉水渡口)
    8: (42, 118, 182),    # River Channels (格兰德河/佩科斯河)
    9: (72, 118, 62),     # Mountain Pine Forest (高山针叶林)
    10: (132, 148, 86),   # Steppe Woodland (干草原疏林)
    11: (78, 138, 58),    # Valley Forest (河谷绿洲林地)
    12: (210, 222, 228),  # Snow Forest (雪林)
}

# Image dimensions
# Render at 2400 width with 2x supersampling for antialiased crisp edges
w = 2400
h = int(w * (max_y - min_y) / (max_x - min_x))
render_w = w * 2
render_h = h * 2

def to_px_2x(x, y):
    px = (x - min_x) / (max_x - min_x) * (render_w - 1)
    py = (max_y - y) / (max_y - min_y) * (render_h - 1)
    return (px, py)

# 3. Render Topography
print(f"Rendering 2x buffer ({render_w} x {render_h})...")
img_2x = Image.new("RGB", (render_w, render_h), (25, 40, 60))
draw_2x = ImageDraw.Draw(img_2x)

# Sort faces by material: ground first, water, then mountains so ridges are sharp
# Sort by min Z so lower valleys are drawn before higher peaks
face_order = sorted(range(nf), key=lambda i: (1 if faces[i][0] in [0, 7, 8] else 0, min(v0[i][2], v1[i][2], v2[i][2])))

for i in face_order:
    mat = faces[i][0]
    base_rgb = mat_base_colors.get(mat, (160, 150, 130))
    shade = shades[i]
    if mat in [0, 7, 8]:
        # Subtle water specular
        col = base_rgb
    elif mat == 1:
        # Elevation enhancement for red mountains
        avg_z = (v0[i][2] + v1[i][2] + v2[i][2]) / 3.0
        z_boost = np.clip((avg_z - 5.0) / 25.0 * 0.18, 0.0, 0.25)
        # Deep terracotta shading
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

# Save pure topographic map
topo_out = os.path.join(ARTIFACT_DIR, "current_map_topography.png")
img_topo.save(topo_out, optimize=True)
print(f"-> Saved pure topography to {topo_out}")

# 4. Render Cartographic Gameplay Map
print("Generating annotated gameplay map...")
img_game = img_topo.copy()
draw = ImageDraw.Draw(img_game)

def to_px(x, y):
    px = int((x - min_x) / (max_x - min_x) * (w - 1))
    py = int((max_y - y) / (max_y - min_y) * (h - 1))
    return px, py

# Load parties
with open(PARTIES_PATH, "r") as f:
    parties_text = f.read()

pattern = re.compile(r'\(\s*"([a-zA-Z0-9_-]+)"\s*,\s*"([^"]*)"\s*,.*?\(\s*(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)\s*\)(?:\s*,\s*\[[^\]]*\](?:\s*,\s*(-?\d+\.?\d*))?)?')
parties = pattern.findall(parties_text)

try:
    font_town = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", 22)
    font_fort = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", 17)
    font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
    font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 42)
    font_subtitle = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
except Exception:
    font_town = ImageFont.load_default()
    font_fort = font_town
    font_large = font_town
    font_title = font_town
    font_subtitle = font_town

# Draw Bridges
for pid, name, xs, ys, ang in parties:
    if "bridge_" in pid:
        px, py = to_px(float(xs), float(ys))
        draw.ellipse([px-7, py-7, px+7, py+7], fill=(255, 230, 40), outline=(0, 0, 0), width=2)
        # Small bridge plank line
        draw.line([(px-5, py), (px+5, py)], fill=(60, 40, 20), width=2)

# Draw Settlements
for pid, name, xs, ys, ang in parties:
    if not any(k in pid for k in ["town_", "castle_", "village_"]):
        continue
    if pid.endswith("b") or "placeholder" in pid:
        continue
    
    px, py = to_px(float(xs), float(ys))
    
    if "town_" in pid:
        if any(x in pid for x in ["town_1", "town_2", "town_3", "town_9"]): # USA
            draw.ellipse([px-12, py-12, px+12, py+12], fill=(20, 110, 255), outline=(255, 255, 255), width=3)
            draw.ellipse([px-5, py-5, px+5, py+5], fill=(255, 255, 255))
            draw.text((px+16, py-14), f"★ {name} (USA)", fill=(255, 255, 255), font=font_town, stroke_width=3, stroke_fill=(10, 30, 80))
        elif any(x in pid for x in ["town_4", "town_5", "town_6"]): # Mexico
            draw.ellipse([px-12, py-12, px+12, py+12], fill=(0, 190, 60), outline=(255, 255, 255), width=3)
            draw.ellipse([px-5, py-5, px+5, py+5], fill=(255, 255, 255))
            draw.text((px+16, py-14), f"★ {name} (MEX)", fill=(200, 255, 200), font=font_town, stroke_width=3, stroke_fill=(10, 60, 20))
        elif any(x in pid for x in ["town_7", "town_8"]): # Indian
            draw.ellipse([px-12, py-12, px+12, py+12], fill=(255, 60, 20), outline=(255, 255, 255), width=3)
            draw.ellipse([px-5, py-5, px+5, py+5], fill=(255, 255, 255))
            draw.text((px+16, py-14), f"▲ {name} (IND)", fill=(255, 220, 180), font=font_town, stroke_width=3, stroke_fill=(80, 20, 10))
        else:
            draw.ellipse([px-10, py-10, px+10, py+10], fill=(220, 220, 220), outline=(0, 0, 0), width=2)
            draw.text((px+14, py-12), name, fill=(255, 255, 255), font=font_town, stroke_width=2, stroke_fill=(0, 0, 0))
            
    elif "castle_" in pid:
        draw.rectangle([px-8, py-8, px+8, py+8], fill=(255, 195, 30), outline=(0, 0, 0), width=2)
        draw.text((px+12, py-10), name, fill=(255, 245, 200), font=font_fort, stroke_width=2, stroke_fill=(50, 40, 10))

    elif "village_" in pid:
        draw.ellipse([px-5, py-5, px+5, py+5], fill=(240, 240, 240), outline=(50, 50, 50), width=1)

# Title Banner
banner_box = [40, 40, 850, 155]
draw.rectangle(banner_box, fill=(20, 30, 45, 220), outline=(180, 150, 100), width=3)
draw.text((60, 55), "1866: WESTERN FRONTIER", fill=(255, 220, 120), font=font_title)
draw.text((60, 110), f"Handcrafted Map (180° Upright) | 5,492 Vertices, 10,708 Faces", fill=(220, 220, 220), font=font_subtitle)

# Legend Box
leg_x1, leg_y1 = 40, h - 310
leg_x2, leg_y2 = 420, h - 40
draw.rectangle([leg_x1, leg_y1, leg_x2, leg_y2], fill=(20, 30, 45), outline=(180, 150, 100), width=2)
draw.text((leg_x1 + 20, leg_y1 + 15), "MAP LEGEND (图例)", fill=(255, 220, 120), font=font_large)

legend_items = [
    ((188, 72, 38), "Red Sandstone Mesa (赤红山脉)"),
    ((202, 182, 134), "Plateau Steppe (干草原/高台)"),
    ((188, 168, 116), "Great Plains (西部大荒原)"),
    ((228, 198, 130), "Desert Dunes (索诺拉沙漠)"),
    ((42, 118, 182), "River / Water (格兰德河/水网)"),
    ((78, 138, 58), "Valley Forests (河谷森林/林地)"),
]

for idx, (lcol, ltext) in enumerate(legend_items):
    iy = leg_y1 + 65 + idx * 32
    draw.rectangle([leg_x1 + 25, iy, leg_x1 + 55, iy + 20], fill=lcol, outline=(255, 255, 255))
    draw.text((leg_x1 + 68, iy), ltext, fill=(230, 230, 230), font=font_fort)

# Compass Rose in Top-Right
cx, cy = w - 150, 150
draw.ellipse([cx-55, cy-55, cx+55, cy+55], fill=(20, 30, 45), outline=(200, 180, 120), width=3)
draw.line([(cx, cy+50), (cx, cy-50)], fill=(220, 220, 220), width=2)
draw.line([(cx-50, cy), (cx+50, cy)], fill=(220, 220, 220), width=2)
draw.polygon([(cx, cy-50), (cx-9, cy-12), (cx+9, cy-12)], fill=(230, 50, 40)) # Red North
draw.polygon([(cx, cy+50), (cx-9, cy+12), (cx+9, cy+12)], fill=(120, 120, 120))
draw.text((cx-10, cy-88), "N", fill=(240, 60, 60), font=font_large)
draw.text((cx-8, cy+55), "S", fill=(220, 220, 220), font=font_large)
draw.text((cx-85, cy-18), "W", fill=(220, 220, 220), font=font_large)
draw.text((cx+62, cy-18), "E", fill=(220, 220, 220), font=font_large)

# Regional Labels
reg_labels = [
    ("NORTH (+Y): COLORADO / NEW MEXICO / USA", w * 0.38, 70, (200, 230, 255)),
    ("SOUTH (-Y): CHIHUAHUA / COAHUILA / MEXICO", w * 0.38, h - 60, (255, 235, 160)),
    ("WEST (-X): ARIZONA / SONORA", 30, h * 0.52, (255, 200, 160)),
    ("EAST (+X): TEXAS / GULF COAST", w - 360, h * 0.52, (200, 255, 180)),
]

for ltext, lx, ly, lcol in reg_labels:
    draw.text((lx, ly), ltext, fill=lcol, font=font_large, stroke_width=3, stroke_fill=(20, 25, 35))

game_out = os.path.join(ARTIFACT_DIR, "current_map_gameplay.png")
img_game.save(game_out, optimize=True)
print(f"-> Saved annotated gameplay map to {game_out}")

