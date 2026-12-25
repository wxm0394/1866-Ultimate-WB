#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
historicize_se_settlements.py
Replaces the 46 original 1866 SE fictional settlements (8 towns, 12 forts, 26 villages)
plus their 9 companion hotels and 2 banks with authentic 1866 Southwest / Northern Mexico /
Apache / Comanche historical names and real-world GPS coordinates (projected via
sculpt_4x_american_west_map.lonlat_to_xy), while preserving faction regional orientations
and updating languages/cns/parties.csv in lockstep.
"""

import math
import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))
import sculpt_4x_american_west_map as sc

MP_PATH = os.path.join(REPO_ROOT, "ModuleSystem", "module_parties.py")
CNS_PATH = os.path.join(REPO_ROOT, "languages", "cns", "parties.csv")

# (party_id, en_name, cn_name, real_lon, real_lat)
HISTORIC_SE = [
    # --- USA Towns (fac_kingdom_1) ---
    ("town_1", "El Paso", "埃尔帕索", -106.49, 31.76),
    ("town_2", "Santa Fe", "圣菲", -105.94, 35.69),
    ("town_3", "Tucson", "图森", -110.97, 32.22),

    # --- Mexico Towns (fac_kingdom_2) ---
    ("town_4", "Hermosillo", "埃莫西约", -110.96, 29.07),
    ("town_5", "Chihuahua", "奇瓦瓦", -106.07, 28.63),
    ("town_6", "Piedras Negras", "彼德拉斯内格拉斯", -100.52, 28.70),

    # --- Comanche & Apache Towns (fac_kingdom_4, fac_kingdom_3) ---
    ("town_7", "Palo Duro Canyon", "帕洛杜罗峡谷", -101.66, 34.94),
    ("town_8", "Canyon de Chelly", "谢伊峡谷", -109.51, 36.15),

    # --- USA Forts (fac_kingdom_1) ---
    ("castle_1", "Fort Sumner", "萨姆纳堡", -104.24, 34.47),
    ("castle_2", "Fort Wingate", "温盖特堡", -108.54, 35.47),
    ("castle_3", "Fort Craig", "克雷格堡", -107.00, 33.63),
    ("castle_4", "Fort Davis", "戴维斯堡", -103.89, 30.60),

    # --- Mexico Forts / Presidios (fac_kingdom_2) ---
    ("castle_5", "Presidio de Carrizal", "卡里萨尔堡", -106.60, 30.48),
    ("castle_7", "Presidio de Janos", "哈诺斯堡", -108.19, 30.89),
    ("castle_8", "Presidio de San Vicente", "圣维森特堡", -103.03, 29.15),
    ("castle_12", "Presidio de Fronteras", "弗龙特拉斯堡", -109.56, 30.90),

    # --- Comanche Forts (fac_kingdom_4) ---
    ("castle_6", "Double Mountain Fork", "双山营寨", -101.18, 33.05),
    ("castle_11", "Tucumcari", "图库姆卡里", -103.73, 35.17),

    # --- Apache Forts (fac_kingdom_3) ---
    ("castle_9", "White Mountains Camp", "白山营寨", -109.76, 33.90),
    ("castle_10", "Mogollon Stronghold", "莫戈永要寨", -108.79, 33.40),

    # --- USA Villages (11) ---
    ("village_1", "Van Horn Wells", "范霍恩井", -104.83, 31.04),
    ("village_5", "Presidio", "普雷西迪奥", -104.37, 29.56),
    ("village_6", "Taos", "陶斯", -105.57, 36.41),
    ("village_7", "Mesilla", "梅西利亚", -106.80, 32.27),
    ("village_13", "Socorro", "索科罗", -106.89, 34.06),
    ("village_17", "Silver City", "银城", -108.28, 32.77),
    ("village_18", "Comanche Springs", "科曼奇泉", -102.88, 30.89),
    ("village_19", "St. Johns", "圣约翰斯", -109.36, 34.51),
    ("village_21", "Albuquerque", "阿尔伯克基", -106.65, 35.08),
    ("village_22", "Tubac", "图巴克", -111.05, 31.61),
    ("village_26", "Florence", "佛罗伦萨", -111.39, 33.03),  # script-locked to town_3b (Tucson)

    # --- Mexico Villages (9) ---
    ("village_3", "Magdalena de Kino", "马格达莱纳", -110.96, 30.63),
    ("village_4", "Coyame", "科亚梅", -105.09, 29.46),
    ("village_8", "Muzquiz", "穆斯基斯", -101.52, 28.88),
    ("village_9", "Casas Grandes", "卡萨斯格兰德斯", -107.95, 30.38),
    ("village_10", "Ocampo", "奥坎波", -102.39, 28.78),
    ("village_14", "Samalayuca", "萨马拉尤卡", -106.48, 31.34),
    ("village_15", "Zaragoza", "萨拉戈萨", -100.92, 28.49),
    ("village_16", "Ures", "乌雷斯", -110.39, 29.43),  # script-locked to town_4 (Hermosillo)
    ("village_20", "Altar", "阿尔塔尔", -111.84, 30.71),

    # --- Apache Villages (3) ---
    ("village_2", "Chaco Canyon", "查科峡谷", -107.96, 36.06),
    ("village_11", "Window Rock", "窗岩营地", -109.05, 35.68),
    ("village_25", "San Carlos", "圣卡洛斯营地", -110.45, 33.35),

    # --- Comanche Villages (3) ---
    ("village_12", "Yellow House Canyon", "黄屋峡谷", -101.85, 33.60),
    ("village_23", "Adobe Walls", "土坯墙营地", -101.16, 35.89),
    ("village_24", "Roswell Crossing", "罗斯韦尔渡口", -104.52, 33.39),
]

# Companion hotels & banks tethered cleanly beside their parent settlements
# (party_id, parent_id, en_name, cn_name, dx, dy)
COMPANIONS = [
    ("town_1b", "town_1", "El Paso Hotel", "埃尔帕索旅馆", -4.2, -3.6),
    ("town_2b", "town_2", "Santa Fe Hotel", "圣菲旅馆", -4.2, -3.6),
    ("town_3b", "town_3", "Tucson Hotel", "图森旅馆", -4.2, -3.6),
    ("town_4b", "town_4", "Hotel Hermosillo", "埃莫西约旅馆", 4.2, -3.6),
    ("town_5b", "town_5", "Hotel Chihuahua", "奇瓦瓦旅馆", 4.2, -3.6),
    ("town_6b", "town_6", "Hotel Piedras Negras", "彼德拉斯内格拉斯旅馆", 4.2, -3.6),
    ("village_7b", "village_7", "Mesilla Hotel", "梅西利亚旅馆", -3.8, -3.2),
    ("village_9b", "village_9", "Hotel Casas Grandes", "卡萨斯格兰德斯旅馆", 3.8, -3.2),
    ("village_17b", "village_17", "Silver City Hotel", "银城旅馆", -3.8, -3.2),
    ("bank_1", "town_1", "El Paso Bank", "埃尔帕索银行", 4.5, -3.2),
    ("bank_2", "town_5", "Chihuahua Bank", "奇瓦瓦银行", -4.5, -3.2),
]


def main():
    with open(MP_PATH, "r", encoding="utf-8") as f:
        mp = f.read()

    # Verify zero duplicate names with existing 96 frontier settlements
    frontier_names = set(
        m.group(2).lower()
        for m in re.finditer(r'^\s*\("((?:town|castle|village)_placeholder_\d+)"\s*,\s*"([^"]+)"', mp, re.M)
    )
    se_names = [en.lower() for _, en, _, _, _ in HISTORIC_SE]
    assert len(se_names) == len(set(se_names)), "Duplicate name inside HISTORIC_SE!"
    overlap = frontier_names.intersection(se_names)
    assert not overlap, f"Name collision with frontier settlements: {overlap}"

    # Compute projected (x, y) clamped safely inside playable camera bounds
    min_x, max_x = sc.PLAY_X_MIN + 14.0, sc.PLAY_X_MAX - 14.0
    min_y, max_y = sc.PLAY_Y_MIN + 14.0, sc.PLAY_Y_MAX - 14.0

    placed = {}
    for pid, en, cn, lon, lat in HISTORIC_SE:
        x, y = sc.lonlat_to_xy(lon, lat)
        x = max(min_x, min(max_x, x))
        y = max(min_y, min(max_y, y))
        placed[pid] = [x, y, en, cn, lon, lat]

    # Gentle local separation pass (only nudge pairs closer than 22u, preserving relative orientation)
    pids = list(placed.keys())
    for _ in range(12):
        moved = False
        for i in range(len(pids)):
            for j in range(i + 1, len(pids)):
                p1, p2 = placed[pids[i]], placed[pids[j]]
                dx, dy = p2[0] - p1[0], p2[1] - p1[1]
                d = math.hypot(dx, dy)
                if d < 22.0:
                    push = (22.0 - d) * 0.52
                    ux, uy = (dx / d, dy / d) if d > 1e-4 else (1.0, 0.0)
                    p1[0] = max(min_x, min(max_x, p1[0] - ux * push))
                    p1[1] = max(min_y, min(max_y, p1[1] - uy * push))
                    p2[0] = max(min_x, min(max_x, p2[0] + ux * push))
                    p2[1] = max(min_y, min(max_y, p2[1] + uy * push))
                    moved = True
        if not moved:
            break

    # Build final replacement map including companions
    updates = {}
    for pid, (x, y, en, cn, lon, lat) in placed.items():
        updates[pid] = (en, cn, x, y)
    for cid, parent_id, en, cn, dx, dy in COMPANIONS:
        px, py = placed[parent_id][0], placed[parent_id][1]
        cx = max(sc.PLAY_X_MIN + 8.0, min(sc.PLAY_X_MAX - 8.0, px + dx))
        cy = max(sc.PLAY_Y_MIN + 8.0, min(sc.PLAY_Y_MAX - 8.0, py + dy))
        updates[cid] = (en, cn, cx, cy)

    # Apply updates to ModuleSystem/module_parties.py
    replaced_count = 0
    for pid, (en, cn, x, y) in updates.items():
        pat = re.compile(
            rf'^(\s*\("{re.escape(pid)}"\s*,\s*)"[^"]*"(\s*,[^[]*\(\s*)[-0-9.]+(\s*,\s*)[-0-9.]+(\s*\))',
            re.M,
        )
        new_mp, n = pat.subn(rf'\g<1>"{en}"\g<2>{x:.2f}\g<3>{y:.2f}\g<4>', mp, count=1)
        assert n == 1, f"Failed to patch {pid} in module_parties.py (matched {n})"
        mp = new_mp
        replaced_count += 1

    with open(MP_PATH, "w", encoding="utf-8") as f:
        f.write(mp)
    print(f"Updated {replaced_count} parties in {MP_PATH}")

    # Apply updates to languages/cns/parties.csv
    with open(CNS_PATH, "r", encoding="utf-8-sig") as f:
        cns_lines = f.read().splitlines()

    cns_map = {f"p_{pid}": cn for pid, (_, cn, _, _) in updates.items()}
    seen = set()
    out_lines = []
    for line in cns_lines:
        if "|" in line:
            key = line.split("|", 1)[0].strip()
            if key in cns_map:
                out_lines.append(f"{key}|{cns_map[key]}")
                seen.add(key)
                continue
        out_lines.append(line)

    for key, cn in cns_map.items():
        if key not in seen:
            out_lines.append(f"{key}|{cn}")

    with open(CNS_PATH, "w", encoding="utf-8-sig") as f:
        f.write("\n".join(out_lines) + "\n")
    print(f"Updated {len(cns_map)} Chinese labels in {CNS_PATH}")

    # Print quick spacing audit
    dists = []
    for i in range(len(pids)):
        x1, y1 = placed[pids[i]][0], placed[pids[i]][1]
        md = min(math.hypot(x1 - placed[pids[j]][0], y1 - placed[pids[j]][1]) for j in range(len(pids)) if i != j)
        dists.append(md)
    print(f"SE 46 historic settlements NN spacing: min={min(dists):.1f}u, median={sorted(dists)[len(dists)//2]:.1f}u, max={max(dists):.1f}u")


if __name__ == "__main__":
    main()
