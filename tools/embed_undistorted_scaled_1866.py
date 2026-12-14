#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
embed_undistorted_scaled_1866.py
1. Takes the user's cropped 1866 map (media_1793519303147_029afd95.png).
2. Performs STRICTLY UNIFORM scaling (1:1 aspect ratio, ZERO shear, ZERO distortion).
3. Scales to realistic regional size (spanning 2.5 US states and 1.5 Mexican states).
4. Aligns with the Rio Grande (flowing past El Paso along the US-Mexico border).
5. Also renders the Full 1866 map context reaching the Pacific / Gulf of California coast.
"""

import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import distance_transform_edt

ARTIFACT_DIR = "/home/wxm/.gemini/antigravity/brain/74a46d3a-3905-4412-96ec-ed39724067cc"
USER_CROP = os.path.join(ARTIFACT_DIR, ".user_uploaded/media_1793519303147_029afd95.png")
USER_BG = os.path.join(ARTIFACT_DIR, ".user_uploaded/media_1793519310196_001559ca.png")
FULL_MAP = os.path.join(ARTIFACT_DIR, "current_map_gameplay.png")

# Load images
im_crop = Image.open(USER_CROP).convert("RGBA")
im_bg = Image.open(USER_BG).convert("RGBA")

print(f"Loaded User Crop: {im_crop.size}, User BG: {im_bg.size}")

# 4x HD background for sharp rendering
scale_hd = 4
bg_hd = im_bg.resize((im_bg.width * scale_hd, im_bg.height * scale_hd), Image.Resampling.LANCZOS)
bw_hd, bh_hd = bg_hd.size

# ==========================================
# 1. Undistorted Uniform Scaling of Crop
# ==========================================
# In Image 2 (1x): El Paso is at (205, 290) -> in HD: (820, 1160)
# In User Crop: El Paso is at (235, 342)
# Scale factor s_1x = 0.165 (spanning AZ to TX across 2.5 US states + 1.5 Mexican states)
s_1x = 0.165
crop_w_hd = int(im_crop.width * s_1x * scale_hd)
crop_h_hd = int(im_crop.height * s_1x * scale_hd)

# Strict 1:1 aspect ratio resize with Lanczos
crop_resized = im_crop.resize((crop_w_hd, crop_h_hd), Image.Resampling.LANCZOS)

# Position so El Paso aligns with (820, 1160)
tx_crop = int(820 - 235 * s_1x * scale_hd)
ty_crop = int(1160 - 342 * s_1x * scale_hd)

print(f"Crop placed at ({tx_crop}, {ty_crop}), size ({crop_w_hd}, {crop_h_hd}) in HD")

# Feathered edge for smooth blending into relief
alpha_mask = np.array(crop_resized.split()[3])
binary_mask = (alpha_mask > 20).astype(np.float32)
dist = distance_transform_edt(binary_mask)
feather_mask = np.clip(dist / 10.0, 0.0, 1.0)
feather_img = Image.fromarray((feather_mask * 255).astype(np.uint8))

comp_crop_hd = bg_hd.copy()
comp_crop_hd.paste(crop_resized, (tx_crop, ty_crop), feather_img)

# Save HD result
out_crop_hd = os.path.join(ARTIFACT_DIR, "embedded_1866_undistorted_scaled_hd.png")
comp_crop_hd.save(out_crop_hd, optimize=True)
print(f"-> Saved HD crop embed: {out_crop_hd}")

# Save 1x result
out_crop_1x = os.path.join(ARTIFACT_DIR, "embedded_1866_undistorted_scaled_1x.png")
comp_crop_1x = comp_crop_hd.resize(im_bg.size, Image.Resampling.LANCZOS)
comp_crop_1x.save(out_crop_1x, optimize=True)
print(f"-> Saved 1x crop embed: {out_crop_1x}")

# ==========================================
# 2. Full 1866 Map Continental Projection
# ==========================================
# Shows the Full 1866 Map (2400 x 2692) at the same scale
# Demonstrating that the full map's southwest corner reaches the Pacific / Gulf of California!
im_full = Image.open(FULL_MAP).convert("RGBA")

# Full map El Paso is at (924.3, 1257.9)
full_w_hd = int(im_full.width * s_1x * scale_hd)
full_h_hd = int(im_full.height * s_1x * scale_hd)
full_resized = im_full.resize((full_w_hd, full_h_hd), Image.Resampling.LANCZOS)

tx_full = int(820 - 924.3 * s_1x * scale_hd)
ty_full = int(1160 - 1257.9 * s_1x * scale_hd)

print(f"Full map placed at ({tx_full}, {ty_full}), size ({full_w_hd}, {full_h_hd}) in HD")
print(f"Full map X range in HD: [{tx_full}, {tx_full + full_w_hd}] -> in 1x: [{tx_full/4:.1f}, {(tx_full + full_w_hd)/4:.1f}]")

# Feathered edge for full map
alpha_full = np.array(full_resized.split()[3])
bin_full = (alpha_full > 20).astype(np.float32)
dist_full = distance_transform_edt(bin_full)
feather_full = np.clip(dist_full / 14.0, 0.0, 0.88) # 88% opacity
feather_full_img = Image.fromarray((feather_full * 255).astype(np.uint8))

comp_full_hd = bg_hd.copy()
comp_full_hd.paste(full_resized, (tx_full, ty_full), feather_full_img)

# Annotate continental projection
draw = ImageDraw.Draw(comp_full_hd)
try:
    font_large = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", 24)
    font_sub = ImageFont.truetype("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", 18)
except Exception:
    font_large = ImageFont.load_default()
    font_sub = font_large

# Highlight southwest corner reaching Gulf of California / Pacific
sw_x = tx_full
sw_y = ty_full + full_h_hd
draw.ellipse([sw_x-12, sw_y-12, sw_x+12, sw_y+12], fill=(0, 220, 255), outline=(255, 255, 255), width=3)
draw.text((sw_x - 140, sw_y + 15), "★ 西南角直达太平洋/加利福尼亚湾", fill=(0, 240, 255), font=font_sub, stroke_width=3, stroke_fill=(10, 20, 40))

# Outline the user's crop region within the full map
crop_box_x1 = tx_full + int(714 * s_1x * scale_hd)
crop_box_y1 = ty_full + int(944 * s_1x * scale_hd)
crop_box_x2 = crop_box_x1 + crop_w_hd
crop_box_y2 = crop_box_y1 + crop_h_hd
draw.rectangle([crop_box_x1, crop_box_y1, crop_box_x2, crop_box_y2], outline=(255, 50, 50), width=4)
draw.text((crop_box_x1 + 15, crop_box_y1 + 15), "用户剪裁核心区 (红框格兰德河走廊)", fill=(255, 240, 100), font=font_sub, stroke_width=3, stroke_fill=(60, 20, 10))

# Title banner
draw.rectangle([40, 40, 780, 130], fill=(20, 30, 45, 230), outline=(180, 150, 100), width=3)
draw.text((60, 50), "1866 西部大地图大陆跨度还原图", fill=(255, 220, 120), font=font_large)
draw.text((60, 88), "跨美西2.5州(亚利桑那/新墨西哥/德克萨斯)与墨北1.5州(索诺拉/奇瓦瓦)", fill=(220, 220, 220), font=font_sub)

out_full_hd = os.path.join(ARTIFACT_DIR, "full_1866_continental_extent.png")
comp_full_hd.save(out_full_hd, optimize=True)
print(f"-> Saved Continental Extent Projection: {out_full_hd}")

