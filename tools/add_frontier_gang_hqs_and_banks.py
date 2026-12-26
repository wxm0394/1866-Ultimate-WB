#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
add_frontier_gang_hqs_and_banks.py
Adds 19 terrain-matched Frontier Gang HQs (p_gang_hq_01..19) across the 13 non-Indian
frontier towns (STRICTLY 0 on any Apache/Comanche/Sioux town) plus 4 Frontier Banks
(p_bank_3..6: San Francisco, Denver, Salt Lake City, Omaha), utilizing previously unused
Old America (oa_*) and built-in Western scenes (salt_mine, mine_1, camp_scene, four_ways_inn).
"""

import os
import re
import sys

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MS_DIR = os.path.join(REPO_ROOT, "ModuleSystem")
sys.path.insert(0, os.path.join(REPO_ROOT, "tools"))
import sculpt_4x_american_west_map as sc

MP_PATH = os.path.join(MS_DIR, "module_parties.py")
IDP_PATH = os.path.join(MS_DIR, "ID_parties.py")
MC_PATH = os.path.join(MS_DIR, "module_constants.py")
MS_PATH = os.path.join(MS_DIR, "module_scripts.py")
CNS_PATH = os.path.join(REPO_ROOT, "languages", "cns", "parties.csv")
SCULPT_PATH = os.path.join(REPO_ROOT, "tools", "sculpt_4x_american_west_map.py")
VAL_PATH = os.path.join(REPO_ROOT, "tools", "validate_module.py")

# 19 Frontier Gang HQs strictly across the 13 NON-INDIAN frontier towns:
# (pid, en_name, cn_name, parent_town, icon, lon, lat,
#  scn_center, scn_castle, scn_prison, scn_tavern, scn_store, scn_arena, scn_alley)
GANG_HQS = [
    # 1-2. San Francisco (town_placeholder_02, USA)
    ("gang_hq_01", "Barbary Coast Saloon", "巴巴里海岸酒馆", "town_placeholder_02",
     "icon_usa_town_hotel", -122.05, 37.95,
     "scn_oa_gokiller_town", "scn_oa_town_10_tavern", "scn_oa_town_4_prison",
     "scn_oa_town_10_tavern", "scn_oa_town_10_store", "scn_oa_town_1_arena", "scn_oa_town_1_alley"),
    ("gang_hq_02", "SF Smuggler Wharf", "旧金山走私码头", "town_placeholder_02",
     "icon_cabin", -122.28, 37.48,
     "scn_oa_steamboat_beach", "scn_oa_town_1_store", "scn_oa_town_4_prison",
     "scn_oa_town_3_tavern", "scn_oa_town_1_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 3-4. Denver (town_placeholder_08, USA)
    ("gang_hq_03", "Denver Faro House", "丹佛法罗赌馆", "town_placeholder_08",
     "icon_usa_town_hotel", -104.78, 39.85,
     "scn_oa_town_19_castle", "scn_oa_town_19_tavern", "scn_oa_town_6_prison",
     "scn_oa_town_19_tavern", "scn_oa_town_17_store", "scn_oa_town_7_arena", "scn_oa_town_1_alley"),
    ("gang_hq_04", "Robbers Roost Canyon", "强盗栖木峡谷", "town_placeholder_08",
     "icon_camp", -105.55, 39.42,
     "scn_oa_canyon_town", "scn_oa_fort_interior", "scn_oa_town_6_prison",
     "scn_oa_town_14_tavern", "scn_oa_town_17_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 5-6. Salt Lake City (town_placeholder_07, Deseret)
    ("gang_hq_05", "Salt Lake Stagehouse", "盐湖城驿站客栈", "town_placeholder_07",
     "icon_usa_town_hotel", -111.72, 40.58,
     "scn_oa_town_20_castle", "scn_oa_town_20_tavern", "scn_oa_town_4_prison",
     "scn_oa_town_20_tavern", "scn_oa_town_18_store", "scn_oa_town_1_arena", "scn_oa_town_1_alley"),
    ("gang_hq_06", "Bonneville Salt Camp", "邦纳维尔盐矿营", "town_placeholder_07",
     "icon_mine_large", -113.25, 40.76,
     "scn_salt_mine", "scn_mine_1_interior", "scn_oa_town_4_prison",
     "scn_oa_town_15_tavern", "scn_oa_town_18_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 7-8. Virginia City (town_placeholder_13, Deseret)
    ("gang_hq_07", "Comstock Silver Camp", "康斯托克银矿黑市", "town_placeholder_13",
     "icon_mine_large", -119.42, 39.20,
     "scn_mine_1", "scn_mine_1_interior", "scn_oa_town_6_prison",
     "scn_oa_town_16_tavern", "scn_oa_town_5_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),
    ("gang_hq_08", "Great Basin Outlaw Lair", "大盆地恶地巢穴", "town_placeholder_13",
     "icon_camp", -118.45, 38.68,
     "scn_oa_lair_desert", "scn_oa_fort_interior", "scn_oa_town_6_prison",
     "scn_oa_town_17_tavern", "scn_oa_town_5_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 9-10. Omaha (town_placeholder_03, USA)
    ("gang_hq_09", "Hell on Wheels Camp", "铁道帐篷营", "town_placeholder_03",
     "icon_camp", -101.68, 41.32,
     "scn_camp_scene", "scn_oa_town_22_tavern", "scn_oa_town_4_prison",
     "scn_oa_town_22_tavern", "scn_oa_town_8_store", "scn_oa_town_7_arena", "scn_oa_town_1_alley"),
    ("gang_hq_10", "Platte Four-Ways Inn", "普拉特四岔路驿站", "town_placeholder_03",
     "icon_cabin", -101.05, 40.72,
     "scn_four_ways_inn", "scn_oa_town_4_tavern", "scn_oa_town_4_prison",
     "scn_oa_town_4_tavern", "scn_oa_town_8_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 11-12. Fort Vancouver (town_placeholder_09, British North America)
    ("gang_hq_11", "Columbia River Tavern", "哥伦比亚河酒馆", "town_placeholder_09",
     "icon_usa_town_hotel", -122.45, 45.45,
     "scn_oa_town_21_castle", "scn_oa_town_21_tavern", "scn_oa_town_6_prison",
     "scn_oa_town_21_tavern", "scn_oa_town_10_store", "scn_oa_town_1_arena", "scn_oa_town_1_alley"),
    ("gang_hq_12", "Abandoned River Post", "废弃河岸前哨", "town_placeholder_09",
     "icon_cabin", -121.85, 45.55,
     "scn_oa_abandoned_fort", "scn_oa_fort_interior", "scn_oa_town_6_prison",
     "scn_oa_town_7_tavern", "scn_oa_town_10_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 13. Sacramento (town_placeholder_06, USA)
    ("gang_hq_13", "Sacramento River Saloon", "萨克拉门托河畔酒馆", "town_placeholder_06",
     "icon_usa_town_hotel", -121.62, 38.34,
     "scn_oa_river_delta", "scn_oa_town_11_tavern", "scn_oa_town_4_prison",
     "scn_oa_town_11_tavern", "scn_oa_town_1_store", "scn_oa_town_1_arena", "scn_oa_town_1_alley"),

    # 14. Monterey (town_placeholder_01, French Empire)
    ("gang_hq_14", "Monterey Smuggler Cove", "蒙特雷走私湾", "town_placeholder_01",
     "icon_cabin", -121.65, 36.38,
     "scn_oa_lair_sea_raiders", "scn_oa_town_8_tavern", "scn_oa_town_4_prison",
     "scn_oa_town_8_tavern", "scn_oa_town_8_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 15. Santa Barbara (town_placeholder_12, French Empire)
    ("gang_hq_15", "Cantina Santa Barbara", "圣塔芭芭拉墨式酒馆", "town_placeholder_12",
     "icon_mexican_town_hotel", -119.50, 34.48,
     "scn_oa_coahuila", "scn_oa_town_13_tavern", "scn_oa_town_6_prison",
     "scn_oa_town_13_tavern", "scn_oa_town_5_store", "scn_oa_town_7_arena", "scn_oa_town_1_alley"),

    # 16. Austin NV (town_placeholder_15, Deseret)
    ("gang_hq_16", "Reese River Silver Camp", "里斯河银矿营", "town_placeholder_15",
     "icon_mine_small", -117.15, 39.72,
     "scn_oa_desert_outpost", "scn_mine_1_interior", "scn_oa_town_4_prison",
     "scn_oa_town_9_tavern", "scn_oa_town_18_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 17. Prescott (town_placeholder_16, USA)
    ("gang_hq_17", "Bradshaw Hidden Lair", "布拉德肖隐秘巢穴", "town_placeholder_16",
     "icon_cabin", -112.35, 34.18,
     "scn_oa_hidden_lair", "scn_oa_fort_interior", "scn_oa_town_6_prison",
     "scn_oa_town_14_tavern", "scn_oa_town_17_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 18. Helena (town_placeholder_14, USA)
    ("gang_hq_18", "Last Chance Gulch Camp", "最后机会峡金矿营", "town_placeholder_14",
     "icon_mine_large", -112.15, 45.42,
     "scn_oa_lair_mountain", "scn_mine_1_interior", "scn_oa_town_4_prison",
     "scn_oa_town_15_tavern", "scn_oa_town_10_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),

    # 19. Fort Walla Walla (town_placeholder_11, British North America)
    ("gang_hq_19", "Blue Mountains Hideout", "蓝山林地巢穴", "town_placeholder_11",
     "icon_camp", -118.08, 45.58,
     "scn_oa_lair_forest", "scn_oa_fort_interior", "scn_oa_town_6_prison",
     "scn_oa_town_16_tavern", "scn_oa_town_10_store", "scn_oa_duel_arena", "scn_oa_town_1_alley"),
]

# 4 Frontier Banks tucked beside SF, Denver, Salt Lake City, Omaha
# (pid, en_name, cn_name, parent_town, owner_hq, dx, dy)
FRONTIER_BANKS = [
    ("bank_3", "San Francisco Bank", "旧金山银行", "town_placeholder_02", "gang_hq_01", 4.6, -3.4),
    ("bank_4", "Denver Bank", "丹佛银行", "town_placeholder_08", "gang_hq_03", 4.6, -3.4),
    ("bank_5", "Salt Lake City Bank", "盐湖城银行", "town_placeholder_07", "gang_hq_05", 4.6, -3.4),
    ("bank_6", "Omaha Bank", "奥马哈银行", "town_placeholder_03", "gang_hq_09", 4.6, -3.4),
]

GANG_START = "  # === [1866-FRONTIER-GANG-HQS-START] ==="
GANG_END = "  # === [1866-FRONTIER-GANG-HQS-END] ==="
BANK_START = "  # === [1866-FRONTIER-BANKS-START] ==="
BANK_END = "  # === [1866-FRONTIER-BANKS-END] ==="


def strip_block(text, start_marker, end_marker):
    pat = re.compile(rf"\n?[ \t]*{re.escape(start_marker.strip())}.*?{re.escape(end_marker.strip())}[ \t]*\n?", re.S)
    return pat.sub("\n", text)


def main():
    # 1. Read module_parties.py and get parent town coordinates
    with open(MP_PATH, "r", encoding="utf-8") as f:
        mp = f.read()

    mp = strip_block(mp, GANG_START, GANG_END)
    mp = strip_block(mp, BANK_START, BANK_END)

    town_xy = {}
    for m in re.finditer(r'^\s*\("(town_placeholder_\d+)"\s*,\s*"[^"]+"\s*,[^[]*\(\s*([-0-9.]+)\s*,\s*([-0-9.]+)\s*\)', mp, re.M):
        town_xy[m.group(1)] = (float(m.group(2)), float(m.group(3)))

    min_x, max_x = sc.PLAY_X_MIN + 12.0, sc.PLAY_X_MAX - 12.0
    min_y, max_y = sc.PLAY_Y_MIN + 12.0, sc.PLAY_Y_MAX - 12.0

    # Build Gang HQ entries right after town_placeholder_18 (before castle_1)
    gang_lines = [GANG_START]
    for row in GANG_HQS:
        pid, en, _cn, _parent, icon, lon, lat = row[:7]
        x, y = sc.lonlat_to_xy(lon, lat)
        x = max(min_x, min(max_x, x))
        y = max(min_y, min(max_y, y))
        gang_lines.append(
            f'  ("{pid}", "{en}", {icon}|pf_is_static|pf_always_visible|pf_show_faction, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, ({x:.2f}, {y:.2f}), [], 170),'
        )
    gang_lines.append(GANG_END)

    anchor_t18 = re.search(r'^[^\n]*"town_placeholder_18"[^\n]*\n', mp, re.M)
    assert anchor_t18, "town_placeholder_18 not found in module_parties.py"
    mp = mp[:anchor_t18.end()] + "\n".join(gang_lines) + "\n" + mp[anchor_t18.end():]

    # Build Bank entries right after bank_2 (before village_placeholder_01)
    bank_lines = [BANK_START]
    for pid, en, _cn, parent, _hq, dx, dy in FRONTIER_BANKS:
        px, py = town_xy[parent]
        bx = max(min_x, min(max_x, px + dx))
        by = max(min_y, min(max_y, py + dy))
        bank_lines.append(
            f'  ("{pid}", "{en}", icon_usa_town_bank|pf_village, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, ({bx:.2f}, {by:.2f}), [], 220),'
        )
    bank_lines.append(BANK_END)

    anchor_b2 = re.search(r'^[^\n]*"bank_2"[^\n]*\n', mp, re.M)
    assert anchor_b2, "bank_2 not found in module_parties.py"
    mp = mp[:anchor_b2.end()] + "\n".join(bank_lines) + "\n" + mp[anchor_b2.end():]

    with open(MP_PATH, "w", encoding="utf-8") as f:
        f.write(mp)
    print(f"Patched {MP_PATH}: +19 Gang HQs & +4 Frontier Banks")

    # 2. Regenerate ID_parties.py 1:1 from module_parties.py
    party_ids = re.findall(r'^\s*\(\s*"([^"]+)"\s*,', mp, re.M)
    with open(IDP_PATH, "w", encoding="utf-8") as f:
        for idx, pid in enumerate(party_ids):
            f.write(f"p_{pid} = {idx}\n")
    print(f"Regenerated {IDP_PATH} ({len(party_ids)} parties)")

    # 3. Update module_constants.py: frontier_towns_end = "p_gang_hq_01"
    with open(MC_PATH, "r", encoding="utf-8") as f:
        mc = f.read()
    mc_new, n = re.subn(
        r'frontier_towns_end\s*=\s*"[^"]+"',
        'frontier_towns_end    = "p_gang_hq_01"',
        mc,
    )
    assert n >= 1, "frontier_towns_end not found in module_constants.py"
    with open(MC_PATH, "w", encoding="utf-8") as f:
        f.write(mc_new)
    print(f"Updated {MC_PATH}: frontier_towns_end = p_gang_hq_01")

    # 4. Patch module_scripts.py
    with open(MS_PATH, "r", encoding="utf-8") as f:
        ms = f.read()

    ms = strip_block(ms, "    # === [1866-FRONTIER-GANG-HQS-SCENES-START] ===", "    # === [1866-FRONTIER-GANG-HQS-SCENES-END] ===")
    ms = strip_block(ms, "    # === [1866-FRONTIER-BANKS-INIT-START] ===", "    # === [1866-FRONTIER-BANKS-INIT-END] ===")
    ms = strip_block(ms, "    # === [1866-FRONTIER-GANG-HQS-LINKS-START] ===", "    # === [1866-FRONTIER-GANG-HQS-LINKS-END] ===")

    # 4a. Bank type_2 = 1 right after p_bank_2
    bank_init = [
        "    # === [1866-FRONTIER-BANKS-INIT-START] ===",
        '    (troop_set_slot, "trp_party_type_2", "p_bank_3", 1),',
        '    (troop_set_slot, "trp_party_type_2", "p_bank_4", 1),',
        '    (troop_set_slot, "trp_party_type_2", "p_bank_5", 1),',
        '    (troop_set_slot, "trp_party_type_2", "p_bank_6", 1),',
        "    # === [1866-FRONTIER-BANKS-INIT-END] ===",
    ]
    anchor_bt2 = '    (troop_set_slot, "trp_party_type_2", "p_bank_2", 1),\n'
    assert anchor_bt2 in ms, "p_bank_2 type_2 anchor not found"
    ms = ms.replace(anchor_bt2, anchor_bt2 + "\n".join(bank_init) + "\n", 1)

    # 4b. Increase initial random gangs from 7..10 -> 15..18 to populate 28 Gang HQs across 21-slot pool
    ms = ms.replace(
        '(store_random_in_range, ":var3", 7, 10),',
        '(store_random_in_range, ":var3", 15, 18),',
        1,
    )

    # 4c. Scene & troop slots for p_gang_hq_01..19 right after p_town_placeholder_18 block
    scn_lines = ["    # === [1866-FRONTIER-GANG-HQS-SCENES-START] ==="]
    for row in GANG_HQS:
        pid = row[0]
        s_center, s_castle, s_prison, s_tavern, s_store, s_arena, s_alley = row[7:]
        scn_lines.extend([
            f'    (party_set_slot, "p_{pid}", 10, "{s_center}"),',
            f'    (party_set_slot, "p_{pid}", 11, "{s_castle}"),',
            f'    (party_set_slot, "p_{pid}", 12, "{s_prison}"),',
            f'    (party_set_slot, "p_{pid}", 13, "{s_tavern}"),',
            f'    (party_set_slot, "p_{pid}", 14, "{s_store}"),',
            f'    (party_set_slot, "p_{pid}", 16, "{s_arena}"),',
            f'    (party_set_slot, "p_{pid}", 17, "{s_alley}"),',
            f'    (party_set_slot, "p_{pid}", 18, "{s_center}"),',
            f'    (party_set_slot, "p_{pid}", 20, "trp_town_10_tavernkeeper"),',
            f'    (party_set_slot, "p_{pid}", 21, -1),',
            f'    (party_set_slot, "p_{pid}", 22, -1),',
            f'    (party_set_slot, "p_{pid}", 23, -1),',
            f'    (party_set_slot, "p_{pid}", 24, -1),',
            f'    (party_set_slot, "p_{pid}", 25, -1),',
        ])
    scn_lines.append("    # === [1866-FRONTIER-GANG-HQS-SCENES-END] ===")

    anchor_end = "    # === [1866-4KINGDOMS-END] ===\n"
    assert anchor_end in ms, "1866-4KINGDOMS-END anchor not found"
    ms = ms.replace(anchor_end, anchor_end + "\n".join(scn_lines) + "\n", 1)

    # 4d. Source-party links for Gang HQs & Frontier Banks right after p_village_17b source link
    link_lines = ["    # === [1866-FRONTIER-GANG-HQS-LINKS-START] ==="]
    for row in GANG_HQS:
        pid, parent = row[0], row[3]
        link_lines.append(f'    (troop_set_slot, "trp_party_source_party", "p_{pid}", "p_{parent}"),')
    for pid, _en, _cn, parent, owner_hq, _dx, _dy in FRONTIER_BANKS:
        link_lines.extend([
            f'    (party_set_slot, "p_{pid}", 120, "p_{owner_hq}"),',
            f'    (store_faction_of_party, ":var73", "p_{owner_hq}"),',
            f'    (call_script, "script_give_center_to_faction_aux", "p_{pid}", ":var73"),',
            f'    (troop_set_slot, "trp_party_source_party", "p_{pid}", "p_{parent}"),',
        ])
    link_lines.append("    # === [1866-FRONTIER-GANG-HQS-LINKS-END] ===")

    anchor_v17b = '    (troop_set_slot, "trp_party_source_party", "p_village_17b", "p_village_17"),\n'
    assert anchor_v17b in ms, "p_village_17b source anchor not found"
    ms = ms.replace(anchor_v17b, anchor_v17b + "\n".join(link_lines) + "\n", 1)

    with open(MS_PATH, "w", encoding="utf-8") as f:
        f.write(ms)
    print(f"Patched {MS_PATH}: scenes, bank bindings, source links & 15..17 initial gangs")

    # 5. Update languages/cns/parties.csv
    with open(CNS_PATH, "r", encoding="utf-8-sig") as f:
        cns_lines = f.read().splitlines()

    cns_map = {f"p_{row[0]}": row[2] for row in GANG_HQS}
    for pid, _en, cn, *_ in FRONTIER_BANKS:
        cns_map[f"p_{pid}"] = cn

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
    print(f"Updated {CNS_PATH}: +{len(cns_map)} Chinese party names")

    # 6. Update sculpt_4x_american_west_map.py so gang_hq_* and bank_* also get dry pads & validation
    with open(SCULPT_PATH, "r", encoding="utf-8") as f:
        sc_src = f.read()
    old_prefix = 'if pid.startswith(("town_", "castle_", "village_")):'
    new_prefix = 'if pid.startswith(("town_", "castle_", "village_", "gang_hq_", "bank_")):'
    if old_prefix in sc_src:
        sc_src = sc_src.replace(old_prefix, new_prefix, 1)
        with open(SCULPT_PATH, "w", encoding="utf-8") as f:
            f.write(sc_src)
        print(f"Updated {SCULPT_PATH}: dry-pad & bounds check now covers gang_hq_* and bank_*")

    # 7. Update validate_module.py for frontier_towns_end = "p_gang_hq_01"
    with open(VAL_PATH, "r", encoding="utf-8") as f:
        val_src = f.read()
    old_chk = 'frontier_towns_end    = "p_castle_1"'
    new_chk = 'frontier_towns_end    = "p_gang_hq_01"'
    if old_chk in val_src:
        val_src = val_src.replace(old_chk, new_chk, 1)
        with open(VAL_PATH, "w", encoding="utf-8") as f:
            f.write(val_src)
        print(f"Updated {VAL_PATH}: frontier_towns_end expectation aligned to p_gang_hq_01")


if __name__ == "__main__":
    main()
