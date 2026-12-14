#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
rotate_authentic_handcrafted_map.py
1. Takes the 100% authentic hand-drawn map.txt (5492 verts, 10708 faces) from 1866 Western reload.
2. Rotates 180° around (0, 0) so that:
   - Real North is Up (+Y)
   - Real South is Down (-Y)
   - Real West is Left (-X)
   - Real East is Right (+X)
3. Converts legacy Calradia snow patches in this southern region (Texas/Chihuahua/New Mexico)
   into natural surrounding terrain (plains, steppe, forest, mountain) so no snowfields appear here,
   while preserving the real snow textures/system intact for future northern territories.
4. Updates module_parties.py (reversing coordinates (-x, -y) and rotating angles (+180°)).
5. Compiles ModuleSystem into 1866_Ultimate_WB.
6. Renders a verification preview image.
"""

import os
import re
import shutil
import subprocess
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

REPO_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
GAME_MODULE_DIR = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"
SRC_MAP = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866 Wsetern reload/map.txt"
ARTIFACT_DIR = "/home/wxm/.gemini/antigravity/brain/74a46d3a-3905-4412-96ec-ed39724067cc"

# 1. Rotate and Clean Hand-drawn map.txt
print("=== 1. Rotating and cleaning authentic hand-drawn map.txt ===")
with open(SRC_MAP, "r") as f:
    v_count = int(f.readline().strip())
    new_verts = []
    for _ in range(v_count):
        parts = f.readline().strip().split()
        x, y, z = float(parts[0]), float(parts[1]), float(parts[2])
        new_verts.append((-x, -y, z))
    
    f_count = int(f.readline().strip())
    faces = []
    faces_parsed = []
    for _ in range(f_count):
        raw_line = f.readline().strip()
        p = raw_line.split()
        faces_parsed.append([int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5])])

# Relax snow faces (mat 4 and 12) in this southern map area
v_to_faces = {}
for i, fc in enumerate(faces_parsed):
    for v in fc[3:6]:
        v_to_faces.setdefault(v, []).append(i)

new_mats = {i: faces_parsed[i][0] for i in range(f_count)}
for iteration in range(5):
    for i in range(f_count):
        if new_mats[i] in [4, 12]:
            orig_m = faces_parsed[i][0]
            counts = {}
            for v in faces_parsed[i][3:6]:
                for n_idx in v_to_faces[v]:
                    if n_idx != i:
                        m = new_mats[n_idx]
                        if m not in [4, 12]:
                            counts[m] = counts.get(m, 0) + 1
            if counts:
                best_m = max(counts.items(), key=lambda x: x[1])[0]
                if orig_m == 12:
                    target = 10 if best_m in [2, 10] else (9 if best_m in [1, 9] else 11)
                else:
                    target = best_m
                new_mats[i] = target

for i in range(f_count):
    faces_parsed[i][0] = new_mats[i]

for dst in [os.path.join(REPO_DIR, "map.txt"), os.path.join(GAME_MODULE_DIR, "map.txt")]:
    with open(dst, "w") as f:
        f.write(f"{v_count}\n")
        for v in new_verts:
            f.write(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f} \n")
        f.write(f"{f_count}\n")
        for fc in faces_parsed:
            f.write(f"  {fc[0]} {fc[1]}  {fc[2]}  {fc[3]}  {fc[4]}  {fc[5]} \n")
    print(f"-> Saved rotated snow-free map ({v_count} verts, {f_count} faces) to {dst}")

# 2. Update module_parties.py from git HEAD
print("\n=== 2. Updating module_parties.py with 180° rotation ===")
parties_path = os.path.join(REPO_DIR, "ModuleSystem/module_parties.py")
subprocess.run(["git", "checkout", "ModuleSystem/module_parties.py"], cwd=REPO_DIR, check=True)

with open(parties_path, "r") as f:
    orig_lines = f.readlines()

def fmt_num(v):
    if abs(v) < 1e-6:
        return "0"
    s = f"{v:.2f}"
    if s.endswith(".00"):
        return s[:-3]
    return s.rstrip("0").rstrip(".")

pattern = re.compile(r'^(.*?\(\s*)(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)(\s*,\s*\[[^\]]*\])(?:\s*,\s*(-?\d+(?:\.\d+)?))?(\s*\),.*)$')

new_lines = []
settlements = []
in_parties = False
rotated_count = 0

for line in orig_lines:
    if "parties = [" in line:
        in_parties = True
        new_lines.append(line)
        continue
    if in_parties:
        if line.strip().startswith("]"):
            in_parties = False
            new_lines.append(line)
            continue
        m = pattern.match(line)
        if m:
            prefix = m.group(1)
            old_x = float(m.group(2))
            old_y = float(m.group(3))
            middle = m.group(4)
            old_ang = m.group(5)
            suffix = m.group(6)
            
            new_x = -old_x
            new_y = -old_y
            
            if old_ang is not None:
                ang_val = float(old_ang)
                new_ang = (ang_val + 180.0) % 360.0
                new_line = f"{prefix}{fmt_num(new_x)}, {fmt_num(new_y)}){middle}, {fmt_num(new_ang)}{suffix}\n"
            else:
                new_line = f"{prefix}{fmt_num(new_x)}, {fmt_num(new_y)}){middle}{suffix}\n"
            
            new_lines.append(new_line)
            rotated_count += 1
            
            m_info = re.search(r'\(\s*"([^"]+)"\s*,\s*"([^"]+)"', line)
            if m_info:
                pid, name = m_info.group(1), m_info.group(2)
                settlements.append({
                    "id": pid,
                    "name": name,
                    "x": new_x,
                    "y": new_y,
                    "angle": ((float(old_ang) + 180.0) % 360.0) if old_ang else 0.0
                })
        else:
            new_lines.append(line)
    else:
        new_lines.append(line)

with open(parties_path, "w") as f:
    f.writelines(new_lines)
print(f"-> Successfully rotated {rotated_count} parties in module_parties.py.")

# 3. Compile ModuleSystem
print("\n=== 3. Compiling ModuleSystem ===")
res = subprocess.run(["./build_module.sh"], cwd=os.path.join(REPO_DIR, "ModuleSystem"), capture_output=True, text=True)
if res.returncode != 0:
    print("Build ERROR:", res.stderr)
else:
    print("ModuleSystem compiled successfully!")

# 4. Render Hand-crafted Rotated Map Preview
print("\n=== 4. Rendering Full Hand-drawn Map Preview ===")
min_x = min(v[0] for v in new_verts)
max_x = max(v[0] for v in new_verts)
min_y = min(v[1] for v in new_verts)
max_y = max(v[1] for v in new_verts)

img_w = 2000
img_h = int(img_w * (max_y - min_y) / (max_x - min_x))
img = Image.new("RGB", (img_w, img_h), (35, 45, 60))
draw = ImageDraw.Draw(img)

def to_px(x, y):
    px = int((x - min_x) / (max_x - min_x) * (img_w - 1))
    py = int((max_y - y) / (max_y - min_y) * (img_h - 1))
    return px, py

# Western color palette
mat_colors = {
    0: (30, 70, 140),     # Ocean / Deep Water
    1: (180, 75, 45),     # Western Red Sandstone (赤红砂岩)
    2: (195, 175, 125),   # Steppe Plateau
    3: (185, 160, 110),   # Plains Scrub
    4: (240, 240, 245),   # Genuine Snow (Future North)
    5: (225, 200, 135),   # Desert Dunes
    7: (50, 130, 200),    # River Crossing / Ford
    8: (40, 120, 185),    # River / Stream
    9: (100, 145, 75),    # Mountain Forest / Pine
    10: (160, 140, 85),   # Steppe Forest
    11: (120, 155, 80),   # Valley Forest
    12: (210, 220, 225),  # Snowy Forest (Future North)
}

# Draw triangles
for fc in faces_parsed:
    mat = fc[0]
    p0 = to_px(new_verts[fc[3]][0], new_verts[fc[3]][1])
    p1 = to_px(new_verts[fc[4]][0], new_verts[fc[4]][1])
    p2 = to_px(new_verts[fc[5]][0], new_verts[fc[5]][1])
    col = mat_colors.get(mat, (160, 150, 130))
    draw.polygon([p0, p1, p2], fill=col)

# Fonts
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    font_large = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 26)
except Exception:
    font = ImageFont.load_default()
    font_large = font

# Draw bridges
for s in settlements:
    if "bridge_" in s["id"]:
        px, py = to_px(s["x"], s["y"])
        draw.ellipse([px-5, py-5, px+5, py+5], fill=(255, 255, 0), outline=(0, 0, 0))

# Draw settlements
for s in settlements:
    pid = s["id"]
    name = s["name"]
    px, py = to_px(s["x"], s["y"])
    
    if "town_" in pid and not pid.endswith("b") and not "placeholder" in pid:
        if any(x in pid for x in ["town_1", "town_2", "town_3", "town_9"]): # USA
            draw.ellipse([px-9, py-9, px+9, py+9], fill=(0, 100, 255), outline=(255, 255, 255), width=2)
            draw.text((px+12, py-9), f"[USA] {name}", fill=(255, 255, 255), font=font)
        elif any(x in pid for x in ["town_4", "town_5", "town_6"]): # Mexico
            draw.ellipse([px-9, py-9, px+9, py+9], fill=(0, 180, 50), outline=(255, 255, 255), width=2)
            draw.text((px+12, py-9), f"[MEX] {name}", fill=(180, 255, 180), font=font)
        elif any(x in pid for x in ["town_7", "town_8"]): # Native
            draw.ellipse([px-9, py-9, px+9, py+9], fill=(255, 50, 0), outline=(255, 255, 255), width=2)
            draw.text((px+12, py-9), f"[IND] {name}", fill=(255, 200, 150), font=font)
        else:
            draw.ellipse([px-8, py-8, px+8, py+8], fill=(200, 200, 200), outline=(0, 0, 0))
            draw.text((px+10, py-8), name, fill=(240, 240, 240), font=font)
            
    elif "castle_" in pid and not "placeholder" in pid:
        draw.rectangle([px-6, py-6, px+6, py+6], fill=(255, 200, 0), outline=(0, 0, 0), width=2)
        draw.text((px+9, py-6), name, fill=(255, 240, 180), font=font)

    elif "village_" in pid and not pid.endswith("b") and not "placeholder" in pid:
        draw.ellipse([px-4, py-4, px+4, py+4], fill=(240, 240, 240), outline=(0, 0, 0))

# Cardinal & Regional Annotations
annotations = [
    ("NORTH (+Y): USA / COLORADO / NEW MEXICO (ROCKIES EXPANSION)", int(img_w * 0.18), 40, (180, 220, 255)),
    ("SOUTH (-Y): MEXICO / CHIHUAHUA / RIO GRANDE", int(img_w * 0.25), img_h - 70, (255, 230, 150)),
    ("WEST (-X): APACHE / ARIZONA / SONORA", 30, int(img_h * 0.5), (255, 180, 150)),
    ("EAST (+X): TEXAS / COMANCHE / GULF", img_w - 420, int(img_h * 0.5), (200, 255, 180)),
]

for text, ax, ay, col in annotations:
    draw.text((ax, ay), text, fill=col, font=font_large)

# Compass rose indicator in corner
cx, cy = 120, 120
draw.ellipse([cx-40, cy-40, cx+40, cy+40], outline=(255, 255, 255), width=2)
draw.line([(cx, cy+35), (cx, cy-35)], fill=(255, 255, 255), width=2)
draw.line([(cx-35, cy), (cx+35, cy)], fill=(255, 255, 255), width=2)
draw.polygon([(cx, cy-35), (cx-6, cy-10), (cx+6, cy-10)], fill=(255, 60, 60))
draw.text((cx-6, cy-60), "N", fill=(255, 80, 80), font=font_large)
draw.text((cx-6, cy+42), "S", fill=(255, 255, 255), font=font)
draw.text((cx-60, cy-8), "W", fill=(255, 255, 255), font=font)
draw.text((cx+45, cy-8), "E", fill=(255, 255, 255), font=font)

out_preview = os.path.join(ARTIFACT_DIR, "authentic_1866_handcrafted_upright_map.png")
img.save(out_preview)
print(f"-> Full handcrafted upright preview saved to {out_preview}")

