#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
add_frontier_settlements_batch2.py
Adds Batch 2 (+20 historically authentic 1866 Western frontier settlements)
across the 4x American West map without adding new factions:
  - 4 New Frontier Towns:   town_placeholder_11..14  (dedicated merchants town_29..32)
  - 6 New Frontier Forts:   castle_placeholder_11..16 (6 previously unused castle scene sets)
  - 10 New Frontier Villages: village_placeholder_21..30 (auto-bound to nearest town/fort)

Total Frontier Settlements: 40 -> 60 (14 towns + 16 forts + 30 villages).
"""

import os
import re

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MS_DIR = os.path.join(REPO_ROOT, "ModuleSystem")
CNS_DIR = os.path.join(REPO_ROOT, "languages", "cns")

MARKER_START = "# === [1866-BATCH2-SETTLEMENTS-START] ==="
MARKER_END = "# === [1866-BATCH2-SETTLEMENTS-END] ==="

# 4 New Frontier Towns: (pid, en_name, cn_name, icon, x, y, scene_base, merchant_num, lord_trp, fac_reinforce_prefix, mayor_en, mayor_cn)
NEW_TOWNS = [
    (
        "town_placeholder_11", "Fort Walla Walla", "瓦拉瓦拉堡",
        "icon_usa_town_a|pf_town", -489.23, 803.89,
        "of1755_town_pickawillany", 29, "trp_lord_k5_1", "pt_kingdom_8_reinforcements",
        "Fort Walla Walla Factor", "瓦拉瓦拉堡商站长"
    ),
    (
        "town_placeholder_12", "Santa Barbara", "圣巴巴拉",
        "icon_mexican_town_a|pf_town", -543.96, 117.57,
        "town_4", 30, "trp_lord_k6_1", "pt_kingdom_9_reinforcements",
        "Santa Barbara Alcalde", "圣巴巴拉市长"
    ),
    (
        "town_placeholder_13", "Virginia City", "弗吉尼亚城",
        "icon_usa_town_a|pf_town", -541.95, 408.35,
        "town_2", 31, "trp_lord_k8_1", "pt_kingdom_11_reinforcements",
        "Virginia City Mayor", "弗吉尼亚城市长"
    ),
    (
        "town_placeholder_14", "Helena", "海伦娜",
        "icon_usa_town_a|pf_town", -235.28, 800.28,
        "town_3", 32, "trp_knight_1_8", None,
        "Helena Mayor", "海伦娜市长"
    ),
]

# 6 New Frontier Forts: (pid, en_name, cn_name, icon, x, y, castle_scene_base, faction_id)
NEW_CASTLES = [
    ("castle_placeholder_11", "Fort Astoria",     "阿斯托里亚堡", "icon_fort|pf_castle", -698.90, 803.89, "of1755_castle_chicafaw",     "fac_kingdom_5"),
    ("castle_placeholder_12", "Fort San Luis",    "圣路易斯要塞", "icon_castle_d|pf_castle", -582.60, 166.94, "of1755_castle_cowachitow",   "fac_kingdom_6"),
    ("castle_placeholder_13", "Fort Fillmore",    "菲尔莫尔堡",   "icon_fort|pf_castle", -247.35, 387.88, "of1755_castle_etowah",       "fac_kingdom_8"),
    ("castle_placeholder_14", "Fort Phil Kearny", "菲尔·卡尼堡",  "icon_teepee_town|pf_castle", -26.41, 723.21, "of1755_castle_shawnoah",  "fac_kingdom_7"),
    ("castle_placeholder_15", "Fort Garland",     "加兰堡",       "icon_fort|pf_castle",   30.34, 300.59, "of1755_castle_thronateeska", "fac_kingdom_1"),
    ("castle_placeholder_16", "Fort Wallace",     "华莱士堡",     "icon_teepee_town|pf_castle", 184.88, 384.27, "of1755_castle_tourima",   "fac_kingdom_4"),
]

# 10 New Frontier Villages: (pid, en_name, cn_name, icon, x, y, village_scene_num, elder_num)
NEW_VILLAGES = [
    ("village_placeholder_21", "The Dalles",      "达尔斯渡口",     "icon_usa_village|pf_village", -603.52,  784.02, 21, 21),
    ("village_placeholder_22", "Pendleton",       "彭德尔顿",       "icon_usa_village|pf_village", -507.34,  778.00, 22, 22),
    ("village_placeholder_23", "Carson City",     "卡森城",         "icon_usa_village|pf_village", -546.78,  386.68, 23, 23),
    ("village_placeholder_24", "Provo",           "普罗沃",         "icon_usa_village|pf_village", -220.39,  463.74, 24, 24),
    ("village_placeholder_25", "Bakersfield",     "贝克斯菲尔德",   "icon_usa_village|pf_village", -516.59,  171.15, 25, 25),
    ("village_placeholder_26", "Ensenada",        "恩塞纳达",       "icon_mexican_village|pf_village", -415.98,  -40.16, 26, 26),
    ("village_placeholder_27", "Leadville",       "莱德维尔",       "icon_usa_village|pf_village",   -4.28,  404.74,  1,  1),
    ("village_placeholder_28", "Casper Crossing", "卡斯珀渡口",     "icon_usa_village|pf_village",   -5.08,  621.47,  2,  2),
    ("village_placeholder_29", "North Platte",    "北普拉特",       "icon_usa_village|pf_village",  144.23,  518.52,  3,  3),
    ("village_placeholder_30", "San Ignacio",     "圣伊格纳西奥",   "icon_mexican_village|pf_village", -316.58, -188.27,  4,  4),
]

NEW_TRADE_ROUTES = [
    ("p_town_placeholder_11", "p_town_placeholder_09"),  # Fort Walla Walla <-> Fort Vancouver
    ("p_town_placeholder_11", "p_town_placeholder_14"),  # Fort Walla Walla <-> Helena
    ("p_town_placeholder_12", "p_town_placeholder_01"),  # Santa Barbara <-> Monterey
    ("p_town_placeholder_12", "p_town_placeholder_02"),  # Santa Barbara <-> San Francisco
    ("p_town_placeholder_13", "p_town_placeholder_06"),  # Virginia City <-> Sacramento
    ("p_town_placeholder_13", "p_town_placeholder_07"),  # Virginia City <-> Salt Lake City
    ("p_town_placeholder_14", "p_town_placeholder_10"),  # Helena <-> Bozeman
    ("p_town_placeholder_14", "p_town_placeholder_07"),  # Helena <-> Salt Lake City
]


def patch_module_parties():
    path = os.path.join(MS_DIR, "module_parties.py")
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()

    if "town_placeholder_11" in txt:
        print("module_parties.py already contains Batch 2 settlements; skipping.")
        return

    town_lines = "\n".join(
        f'  ("{pid}", "{en}", {icon}, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, ({x:.2f}, {y:.2f}), [], 170),'
        for pid, en, _cn, icon, x, y, *_ in NEW_TOWNS
    )
    castle_lines = "\n".join(
        f'  ("{pid}", "{en}", {icon}, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, ({x:.2f}, {y:.2f}), [], 170),'
        for pid, en, _cn, icon, x, y, *_ in NEW_CASTLES
    )
    village_lines = "\n".join(
        f'  ("{pid}", "{en}", {icon}, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, ({x:.2f}, {y:.2f}), [], 100),'
        for pid, en, _cn, icon, x, y, *_ in NEW_VILLAGES
    )

    txt, n1 = re.subn(
        r'(^\s*\("town_placeholder_10",[^\n]+\n)',
        r'\1' + f"  {MARKER_START}\n{town_lines}\n  {MARKER_END}\n",
        txt, count=1, flags=re.M
    )
    txt, n2 = re.subn(
        r'(^\s*\("castle_placeholder_10",[^\n]+\n)',
        r'\1' + f"  {MARKER_START}\n{castle_lines}\n  {MARKER_END}\n",
        txt, count=1, flags=re.M
    )
    txt, n3 = re.subn(
        r'(^\s*\("village_placeholder_20",[^\n]+\n)',
        r'\1' + f"  {MARKER_START}\n{village_lines}\n  {MARKER_END}\n",
        txt, count=1, flags=re.M
    )
    assert n1 == 1 and n2 == 1 and n3 == 1, f"Anchor mismatch in module_parties.py: {n1}, {n2}, {n3}"

    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)
    print("Updated module_parties.py (+4 towns, +6 forts, +10 villages -> 60 frontier settlements).")


def patch_module_troops():
    path = os.path.join(MS_DIR, "module_troops.py")
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()

    if "town_29_armorer" in txt:
        print("module_troops.py already contains town_29..32 merchants; skipping.")
        return

    kinds = ["armorer", "weaponsmith", "tavernkeeper", "merchant", "horse_merchant", "mayor"]
    for kind in kinds:
        # Grab the 3-line block for town_27_<kind> as our clean Western settler template
        pat_tpl = re.compile(rf'(^\s*\["town_27_{kind}",[^\n]+\n[^\n]+\n[^\n]+\n)', flags=re.M)
        m = pat_tpl.search(txt)
        assert m, f"Could not find town_27_{kind} template in module_troops.py"
        tpl = m.group(1)

        # Find end of town_28_<kind> block
        pat_end = re.compile(rf'(^\s*\["town_28_{kind}",[^\n]+\n[^\n]+\n[^\n]+\n)', flags=re.M)
        assert pat_end.search(txt), f"Could not find town_28_{kind} anchor in module_troops.py"

        additions = []
        for _pid, _en, _cn, _icon, _x, _y, scn_base, mnum, _lord, _rein, mayor_en, _mayor_cn in NEW_TOWNS:
            block = tpl.replace(f'"town_27_{kind}"', f'"town_{mnum}_{kind}"')
            if kind == "tavernkeeper":
                block = re.sub(r'scn_[^|]+\|entry\(9\)', f'scn_{scn_base}_tavern|entry(9)', block)
            elif kind == "merchant":
                block = re.sub(r'scn_[^|]+\|entry\(9\)', f'scn_{scn_base}_store|entry(9)', block)
            elif kind == "mayor":
                block = re.sub(r'(\["town_\d+_mayor",\s*)"[^"]+"', rf'\1"{mayor_en}"', block)
            additions.append(block)

        joined = "".join(additions)
        txt, cnt = pat_end.subn(lambda mo: mo.group(1) + joined, txt, count=1)
        assert cnt == 1, f"Failed to insert town_29..32_{kind}"

    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)
    print("Updated module_troops.py (+24 contiguous merchants: town_29..32 x 6 kinds).")


def patch_module_scripts():
    path = os.path.join(MS_DIR, "module_scripts.py")
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()

    if "town_placeholder_11" in txt:
        print("module_scripts.py already contains Batch 2 settlements; skipping.")
        return

    # 1. Town scene & NPC slots right after town_placeholder_10 slot 25
    town_slot_lines = [f"    {MARKER_START}"]
    for pid, _en, _cn, _icon, _x, _y, scn_base, mnum, *_ in NEW_TOWNS:
        town_slot_lines.extend([
            f'    (party_set_slot, "p_{pid}", 10, "scn_{scn_base}_center"),',
            f'    (party_set_slot, "p_{pid}", 11, "scn_{scn_base}_castle"),',
            f'    (party_set_slot, "p_{pid}", 12, "scn_{scn_base}_prison"),',
            f'    (party_set_slot, "p_{pid}", 13, "scn_{scn_base}_tavern"),',
            f'    (party_set_slot, "p_{pid}", 14, "scn_{scn_base}_store"),',
            f'    (party_set_slot, "p_{pid}", 16, "scn_{scn_base}_arena"),',
            f'    (party_set_slot, "p_{pid}", 17, "scn_{scn_base}_alley"),',
            f'    (party_set_slot, "p_{pid}", 18, "scn_{scn_base}_walls"),',
            f'    (party_set_slot, "p_{pid}", 20, "trp_town_{mnum}_tavernkeeper"),',
            f'    (party_set_slot, "p_{pid}", 21, "trp_town_{mnum}_weaponsmith"),',
            f'    (party_set_slot, "p_{pid}", 22, "trp_town_{mnum}_armorer"),',
            f'    (party_set_slot, "p_{pid}", 23, "trp_town_{mnum}_merchant"),',
            f'    (party_set_slot, "p_{pid}", 24, "trp_town_{mnum}_horse_merchant"),',
            f'    (party_set_slot, "p_{pid}", 25, "trp_town_{mnum}_mayor"),',
        ])
    town_slot_lines.append(f"    {MARKER_END}")
    txt, n1 = re.subn(
        r'(^\s*\(party_set_slot, "p_town_placeholder_10", 25, "trp_town_28_mayor"\),\n)',
        r'\1' + "\n".join(town_slot_lines) + "\n",
        txt, count=1, flags=re.M
    )
    assert n1 == 1, "Could not find town_placeholder_10 slot 25 anchor"

    # 2. Castle scene slots right after castle_placeholder_10 slot 12
    castle_slot_lines = [f"    {MARKER_START}"]
    for pid, _en, _cn, _icon, _x, _y, scn_base, _fac in NEW_CASTLES:
        castle_slot_lines.extend([
            f'    (party_set_slot, "p_{pid}", 10, "scn_{scn_base}_exterior"),',
            f'    (party_set_slot, "p_{pid}", 11, "scn_{scn_base}_interior"),',
            f'    (party_set_slot, "p_{pid}", 12, "scn_{scn_base}_prison"),',
        ])
    castle_slot_lines.append(f"    {MARKER_END}")
    txt, n2 = re.subn(
        r'(^\s*\(party_set_slot, "p_castle_placeholder_10", 12, "[^"]+"\),\n)',
        r'\1' + "\n".join(castle_slot_lines) + "\n",
        txt, count=1, flags=re.M
    )
    assert n2 == 1, "Could not find castle_placeholder_10 slot 12 anchor"

    # 3. Village scene & elder slots right after village_placeholder_20 slot 25
    village_slot_lines = [f"    {MARKER_START}"]
    for pid, _en, _cn, _icon, _x, _y, vscn, velder in NEW_VILLAGES:
        village_slot_lines.extend([
            f'    (party_set_slot, "p_{pid}", 10, "scn_village_{vscn}"),' ,
            f'    (party_set_slot, "p_{pid}", 25, "trp_village_{velder}_elder"),',
        ])
    village_slot_lines.append(f"    {MARKER_END}")
    txt, n3 = re.subn(
        r'(^\s*\(party_set_slot, "p_village_placeholder_20", 25, "[^"]+"\),\n)',
        r'\1' + "\n".join(village_slot_lines) + "\n",
        txt, count=1, flags=re.M
    )
    assert n3 == 1, "Could not find village_placeholder_20 slot 25 anchor"

    # 4. Town/Castle ownership, garrisons, and trade routes right before # === [1866-4KINGDOMS-END] ===
    own_lines = [f"    {MARKER_START}"]
    for pid, en, _cn, _icon, _x, _y, _scn, _mnum, lord, rein, *_ in NEW_TOWNS:
        own_lines.append(f'    (call_script, "script_give_center_to_lord", "p_{pid}", "{lord}", 0),')
        own_lines.append(f'    (party_set_slot, "p_{pid}", 50, 65),')
        if rein:
            own_lines.append(f'    (party_add_template, "p_{pid}", "{rein}_a"),')
            own_lines.append(f'    (party_add_template, "p_{pid}", "{rein}_b"),')
            own_lines.append(f'    (party_add_template, "p_{pid}", "{rein}_c"),')
    for pid, en, _cn, _icon, _x, _y, _scn, fac in NEW_CASTLES:
        own_lines.append(f'    (call_script, "script_give_center_to_faction_aux", "p_{pid}", "{fac}"),  # {en}')
    for a, b in NEW_TRADE_ROUTES:
        own_lines.append(f'    (call_script, "script_set_trade_route_between_centers", "{a}", "{b}"),')
    own_lines.append(f"    {MARKER_END}")

    txt, n4 = re.subn(
        r'(^\s*\(call_script, "script_set_trade_route_between_centers", "p_town_placeholder_08", "p_town_1"\),\n)',
        r'\1' + "\n".join(own_lines) + "\n",
        txt, count=1, flags=re.M
    )
    assert n4 == 1, "Could not find trade route anchor in module_scripts.py"

    with open(path, "w", encoding="utf-8") as f:
        f.write(txt)
    print("Updated module_scripts.py (+56 town slots, +18 fort slots, +20 village slots, ownership & 8 trade routes).")


def regenerate_id_files():
    # Regenerate ID_parties.py
    with open(os.path.join(MS_DIR, "module_parties.py"), "r", encoding="utf-8") as f:
        ptxt = f.read()
    # Extract top-level party IDs inside parties = [ ... ]
    m = re.search(r'^parties\s*=\s*\[', ptxt, re.M)
    assert m
    party_ids = re.findall(r'^\s*\("([^"]+)"\s*,', ptxt[m.start():], re.M)
    with open(os.path.join(MS_DIR, "ID_parties.py"), "w", encoding="utf-8") as f:
        for i, pid in enumerate(party_ids):
            f.write(f"p_{pid} = {i}\n")
    print(f"Pre-regenerated ID_parties.py ({len(party_ids)} parties).")

    # Regenerate ID_troops.py
    with open(os.path.join(MS_DIR, "module_troops.py"), "r", encoding="utf-8") as f:
        ttxt = f.read()
    m = re.search(r'^troops\s*=\s*\[', ttxt, re.M)
    assert m
    troop_ids = re.findall(r'^\s*\["([^"]+)"\s*,', ttxt[m.start():], re.M)
    with open(os.path.join(MS_DIR, "ID_troops.py"), "w", encoding="utf-8") as f:
        for i, tid in enumerate(troop_ids):
            f.write(f"trp_{tid} = {i}\n")
    print(f"Pre-regenerated ID_troops.py ({len(troop_ids)} troops).")


def upsert_csv(csv_path, entries):
    existing = {}
    order = []
    if os.path.exists(csv_path):
        with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
            for line in f:
                line = line.rstrip("\r\n")
                if "|" in line:
                    k, v = line.split("|", 1)
                    if k not in existing:
                        order.append(k)
                    existing[k] = v
    added = 0
    for k, v in entries:
        if k not in existing:
            order.append(k)
            added += 1
        existing[k] = v
    with open(csv_path, "w", encoding="utf-8") as f:
        for k in order:
            f.write(f"{k}|{existing[k]}\n")
    print(f"Updated {csv_path} ({len(entries)} entries upserted, {added} newly added).")


def update_cns_translations():
    party_entries = []
    for pid, _en, cn, *_ in NEW_TOWNS:
        party_entries.append((f"p_{pid}", cn))
    for pid, _en, cn, *_ in NEW_CASTLES:
        party_entries.append((f"p_{pid}", cn))
    for pid, _en, cn, *_ in NEW_VILLAGES:
        party_entries.append((f"p_{pid}", cn))
    upsert_csv(os.path.join(CNS_DIR, "parties.csv"), party_entries)

    troop_entries = []
    kind_cn = {
        "armorer": "服装商",
        "weaponsmith": "枪械商",
        "tavernkeeper": "酒馆老板",
        "merchant": "杂货商",
        "horse_merchant": "马匹商人",
    }
    for _pid, _en, cn, _icon, _x, _y, _scn, mnum, _lord, _rein, _mayor_en, mayor_cn in NEW_TOWNS:
        for kind, label in kind_cn.items():
            troop_entries.append((f"trp_town_{mnum}_{kind}", f"{cn}{label}"))
            troop_entries.append((f"trp_town_{mnum}_{kind}_pl", f"{cn}{label}"))
        troop_entries.append((f"trp_town_{mnum}_mayor", mayor_cn))
        troop_entries.append((f"trp_town_{mnum}_mayor_pl", mayor_cn))
    upsert_csv(os.path.join(CNS_DIR, "troops.csv"), troop_entries)


def main():
    patch_module_parties()
    patch_module_troops()
    patch_module_scripts()
    regenerate_id_files()
    update_cns_translations()
    print("SUCCESS! Batch 2 (+20 frontier settlements -> 60 total) applied cleanly.")


if __name__ == "__main__":
    main()
