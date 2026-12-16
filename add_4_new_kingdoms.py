#!/usr/bin/env python3
"""
Standalone, 100% Idempotent 4-Kingdom + 6-Western-Towns Expansion Script for 1866-Ultimate-WB.
No external prerequisites required — safely repairs & configures everything in one pass and
pre-regenerates ID_factions.py / ID_troops.py / ID_party_templates.py so build_module.sh
compiles cleanly on the very first run!

New Major Kingdoms (total 8 Kingdoms):
  - kingdom_5 (fac_culture_8):  British North America (英属加拿大)   -> Capital: Fort Vancouver (-663.09, 788.84)
  - kingdom_6 (fac_culture_9):  French Empire         (法帝国远征军) -> Capital: Monterey       (-626.46, 245.20)
  - kingdom_7 (fac_culture_10): Sioux Confederation   (苏族联盟)     -> Capital: Bozeman        (-195.44, 791.85)
  - kingdom_8 (fac_culture_11): State of Deseret      (摩门教团)     -> Capital: Salt Lake City (-229.65, 495.65)
USA retains San Francisco (-646.59, 318.65) & Denver (48.04, 434.24) + original El Paso/Texas towns.

P0 fix (v2):
  - The 6 Western towns get their OWN merchant/mayor troops trp_town_19..24_* (they previously
    borrowed trp_town_10..15_*, which belong to the hotels town_1b..town_6b).
  - trp_town_18_* is added for Salvation Hotel (village_17b), whose loop offset (17) used to
    overflow into the next merchant block.
  - Invariant (asserted in verify_merchant_offsets): for every party P in
    [p_town_1, p_town_placeholder_07), trp_town_1_<kind> + (P - p_town_1) is P's own <kind>.
    This keeps the generic offset loop in game_start AND the weaponsmith restock trigger
    (module_triggers.py maps weaponsmith -> town by the same offset) correct.
  - Weaponsmith restock branches for fac_kingdom_5..8 (their weapon shops used to stay empty).
"""

import os
import re
import sys

REPO_DIR = os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(os.path.join(REPO_DIR, "ModuleSystem", "module_factions.py")):
    for cand in [os.getcwd(), os.path.dirname(REPO_DIR), "/home/wxm/项目/1011-1866/1866_ultimate_reboot"]:
        if os.path.exists(os.path.join(cand, "ModuleSystem", "module_factions.py")):
            REPO_DIR = cand
            break

GAME_MODULE_DIR = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"
MS = os.path.join(REPO_DIR, "ModuleSystem")

MARK_START = "# === [1866-4KINGDOMS-START] ==="
MARK_END = "# === [1866-4KINGDOMS-END] ==="

SIX_TOWNS = [
    ("town_placeholder_01", "San Francisco",  "旧 金 山", -646.59, 318.65, "scn_roverside_1_summer",          "scn_acw_town_omaha",       19, "trp_knight_1_3",     75, "pt_kingdom_1_reinforcements"),
    ("town_placeholder_02", "Monterey",       "蒙 特 雷", -626.46, 245.20, "scn_coastal_whaling_town",        "scn_acw_town_omaha",       20, "trp_kingdom_6_lord", 65, "pt_kingdom_9_reinforcements"),
    ("town_placeholder_03", "Salt Lake City", "盐 湖 城", -229.65, 495.65, "scn_acw_town_oklahoma_center",    "scn_acw_town_oklahoma",    21, "trp_kingdom_8_lord", 65, "pt_kingdom_11_reinforcements"),
    ("town_placeholder_04", "Denver",         "丹 佛",      48.04, 434.24, "scn_acw_town_wichita_center",     "scn_acw_town_wichita",     22, "trp_knight_1_6",     65, "pt_kingdom_1_reinforcements"),
    ("town_placeholder_05", "Bozeman",        "博 兹 曼", -195.44, 791.85, "scn_acw_town_sioux_falls_center", "scn_acw_town_sioux_falls", 23, "trp_kingdom_7_lord", 60, "pt_kingdom_10_reinforcements"),
    ("town_placeholder_06", "Fort Vancouver", "温 哥 华 堡", -663.09, 788.84, "scn_acw_town_omaha_center",    "scn_acw_town_omaha",       24, "trp_kingdom_5_lord", 65, "pt_kingdom_8_reinforcements"),
]

# ---------------------------------------------------------------------------
# P0 fix: dedicated merchant/mayor troops for village_17b + the 6 Western towns.
# N == the N in trp_town_N_<kind>. N = 18 is Salvation Hotel (village_17b);
# N = 19..24 follow SIX_TOWNS order (8th field of each SIX_TOWNS row).
# Row: (N, mayor_name, mayor_cns, face_flag, template_town, tavern_scene, store_scene)
# ---------------------------------------------------------------------------
MERCHANT_KINDS = ["armorer", "weaponsmith", "tavernkeeper", "merchant", "horse_merchant", "mayor"]
# Each new block goes right before the first entry of the NEXT block in module_troops.py,
# so the new troops stay inside every existing is_between / try_for_range merchant range.
MERCHANT_BLOCK_NEXT = {
    "armorer": "town_1_weaponsmith",
    "weaponsmith": "town_1_tavernkeeper",
    "tavernkeeper": "town_1_merchant",
    "merchant": "salt_mine_merchant",
    "horse_merchant": "town_1_mayor",
    "mayor": "village_1_elder",
}
MERCHANT_KIND_CNS = {
    "armorer": "装 备 商 人", "weaponsmith": "军 火 商 人", "tavernkeeper": "酒 吧 老 板",
    "merchant": "供 应 商", "horse_merchant": "马 贩",
}
_WEST_MAYORS = {
    19: ("San Francisco Sheriff",       "旧 金 山 治 安 官",    "tf_american_settler", 17),
    20: ("Monterey Prefect",            "蒙 特 雷 军 政 长 官", "tf_mexican_man",      17),
    21: ("Salt Lake Bishop",            "盐 湖 城 主 教",       "tf_american_settler", 17),
    22: ("Denver Marshal",              "丹 佛 执 法 官",       "tf_american_settler", 17),
    23: ("Bozeman Chief",               "博 兹 曼 酋 长",       "tf_indian_man",        7),
    24: ("Fort Vancouver Chief Factor", "温 哥 华 堡 代 理 商", "tf_american_settler", 17),
}
NEW_MERCHANT_TOWNS = [(18, "Guild Master", "镇 长", None, 17, "scn_town_18_tavern", None)]
for _row in SIX_TOWNS:
    _n, _sub = _row[7], _row[6]
    _mn, _mc, _flag, _tpl = _WEST_MAYORS[_n]
    NEW_MERCHANT_TOWNS.append((_n, _mn, _mc, _flag, _tpl, _sub + "_tavern", _sub + "_store"))


def _troop_entry(src, tid):
    """Full source text of troop entry `tid` (from its '[' line up to the next entry)."""
    m = re.search(rf'^[ \t]*\["{tid}",.*?(?=^[ \t]*\[")', src, re.S | re.M)
    if not m:
        raise RuntimeError(f"Could not find troop template {tid} in module_troops.py")
    return m.group(0)


def build_merchant_blocks(src):
    """Clone town_17_* (town_7_* for native towns) into trp_town_18..24_* for each merchant kind."""
    blocks = {}
    for kind in MERCHANT_KINDS:
        parts = []
        for n, mayor_name, _mc, flag, tpl_town, tavern_scn, store_scn in NEW_MERCHANT_TOWNS:
            entry = _troop_entry(src, f"town_{tpl_town}_{kind}")
            head, rest = entry.split("\n", 1)
            m = re.match(r'^([ \t]*\[)"[^"]+", "([^"]*)", "([^"]*)", ([^,]+), ([^,]+), (.*)$', head)
            if not m:
                raise RuntimeError(f"Unexpected troop header format: {head[:80]}")
            indent, name, plural, flags, scene, tail = m.groups()
            if kind == "mayor":
                name = mayor_name
            if flag:
                flags = re.sub(r'tf_(?:american_settler|american_woman|indian_man|mexican_man)', flag, flags, count=1)
            if scene.startswith("scn_"):
                new_scn = tavern_scn if kind == "tavernkeeper" else store_scn
                scene = f"{new_scn}|entry(9)" if new_scn else "0"
            parts.append(f'{indent}"town_{n}_{kind}", "{name}", "{plural}", {flags}, {scene}, {tail}\n{rest}')
        blocks[kind] = f"  {MARK_START}\n" + "".join(parts) + f"  {MARK_END}\n"
    return blocks



def strip_marked_blocks(txt):
    return re.sub(
        rf'^[ \t]*{re.escape(MARK_START)}.*?{re.escape(MARK_END)}[ \t]*\n?',
        '',
        txt,
        flags=re.S | re.M,
    )


def convert_to_identifier(s):
    s = s.replace(" ", "_").replace("'", "_").replace("`", "_").replace("(", "_").replace(")", "_").replace("-", "_").replace(",", "").replace("|", "")
    return s.lower()


def patch_module_factions():
    path = os.path.join(MS, "module_factions.py")
    with open(path, "r", encoding="utf-8") as f:
        src = strip_marked_blocks(f.read())

    kingdoms_block = f"""  {MARK_START}
  ("kingdom_5", "British_North_America", 0, 0.9, [("outlaws", -0.05),("deserters", -0.02),("kingdom_1", -0.1),("kingdom_5", 0.9),("kingdom_7", -0.15),("indian_raiders", -0.1),("peasant_rebels", -0.1)], [], 0xC82828),
  ("kingdom_6", "French_Empire", 0, 0.9, [("outlaws", -0.05),("deserters", -0.02),("kingdom_1", -0.15),("kingdom_2", -0.6),("kingdom_6", 0.9),("imperialists", 0.5),("indian_raiders", -0.1),("peasant_rebels", -0.1)], [], 0x2048A8),
  ("kingdom_7", "Sioux_Confederation", 0, 0.9, [("outlaws", -0.05),("deserters", -0.02),("kingdom_1", -0.65),("kingdom_3", 0.15),("kingdom_4", 0.2),("kingdom_5", -0.15),("kingdom_7", 0.9),("kingdom_8", -0.3),("scalphunters", -0.3),("indian_raiders", 0.1)], [], 0xD4882A),
  ("kingdom_8", "State_of_Deseret", 0, 0.9, [("outlaws", -0.05),("deserters", -0.02),("kingdom_1", -0.1),("kingdom_3", -0.2),("kingdom_7", -0.3),("kingdom_8", 0.9),("indian_raiders", -0.2),("peasant_rebels", -0.1)], [], 0x7A49A5),
  {MARK_END}
"""
    pat_u1 = re.compile(r'^([ \t]*\("unused_1",)', re.M)
    if not pat_u1.search(src):
        raise RuntimeError("Could not find unused_1 in module_factions.py")
    src = pat_u1.sub(kingdoms_block + r"\1", src, count=1)

    cultures_block = f"""  {MARK_START}
  ("culture_8", "British_North_America", 0, 0.9, [], []),
  ("culture_9", "French_Empire", 0, 0.9, [], []),
  ("culture_10", "Sioux_Confederation", 0, 0.9, [], []),
  ("culture_11", "State_of_Deseret", 0, 0.9, [], []),
  {MARK_END}
"""
    pat_end = re.compile(r'(\("ccoop_all_stars"[^\n]+\n)')
    if not pat_end.search(src):
        raise RuntimeError("Could not find ccoop_all_stars in module_factions.py")
    src = pat_end.sub(r"\1" + cultures_block, src, count=1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    print("Updated module_factions.py: added kingdom_5..8 and culture_8..11.")


def patch_module_troops():
    path = os.path.join(MS, "module_troops.py")
    with open(path, "r", encoding="utf-8") as f:
        src = strip_marked_blocks(f.read())

    # P0: dedicated merchants for village_17b + 6 Western towns (trp_town_18..24_*)
    for kind, block in build_merchant_blocks(src).items():
        nxt = MERCHANT_BLOCK_NEXT[kind]
        pat_next = re.compile(rf'^([ \t]*\["{nxt}",)', re.M)
        if not pat_next.search(src):
            raise RuntimeError(f"Could not find {nxt} anchor in module_troops.py")
        src = pat_next.sub(lambda mm, b=block: b + mm.group(1), src, count=1)

    kings_block = f"""  {MARK_START}
  ["kingdom_5_lord", "General Sir Fenwick Williams", "Kingdom 5 Lord", tf_hero, 0, 0, fac_kingdom_5,
   [itm_english_officer_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_leather_gloves, itm_enfield_carbine, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_brown],
   strength(14)|agility(10)|intellect(14)|charisma(16)|level(30), wp(190)|wp_firearm(210), knows_leadership_7|knows_tactics_6|knows_riding_5|knows_ironflesh_5|knows_power_strike_4, 0x000000018000200336db6db6db6db6db00000000001db6db0000000000000000],
  ["kingdom_6_lord", "Marshal Francois Bazaine", "Kingdom 6 Lord", tf_hero, 0, 0, fac_kingdom_6,
   [itm_french_hussar_uniform, itm_french_hat_off, itm_black_boots, itm_leather_gloves, itm_colt_walker_44, itm_cartridges, itm_cavalry_sabre_b, itm_quarter_black],
   strength(14)|agility(11)|intellect(14)|charisma(16)|level(30), wp(195)|wp_firearm(210), knows_leadership_7|knows_tactics_6|knows_riding_6|knows_ironflesh_5|knows_power_strike_5, 0x000000048000300536db6db6db6db6db00000000001db6db0000000000000000],
  ["kingdom_7_lord", "Chief Red Cloud", "Kingdom 7 Lord", tf_indian_man|tf_hero, 0, 0, fac_kingdom_7,
   [itm_mapuche_chief_poncho_1, itm_old_white_headress, itm_hide_boots, itm_winchester_carbine, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_black_1],
   strength(16)|agility(14)|intellect(13)|charisma(16)|level(32), wp(210)|wp_firearm(225), knows_leadership_7|knows_tactics_6|knows_riding_7|knows_horse_archery_6|knows_ironflesh_6|knows_power_strike_5, 0x0000000029000001361b4736d020921900000000001db6a80000000000000000],
  ["kingdom_8_lord", "Governor Brigham Young", "Kingdom 8 Lord", tf_hero, 0, 0, fac_kingdom_8,
   [itm_cowboy_uniform_b, itm_hat_d, itm_black_boots, itm_leather_gloves, itm_remington_rolling_block, itm_cartridges_bolts, itm_colt_walker_44, itm_cartridges, itm_quarter_brown],
   strength(13)|agility(10)|intellect(16)|charisma(18)|level(30), wp(180)|wp_firearm(215), knows_leadership_8|knows_tactics_6|knows_riding_5|knows_ironflesh_5|knows_trade_6, 0x0000000a8000100236db6db6db6db6db00000000001db6db0000000000000000],
  {MARK_END}
"""
    pat_k11 = re.compile(r'^([ \t]*\["knight_1_1",)', re.M)
    if not pat_k11.search(src):
        raise RuntimeError("Could not find knight_1_1 in module_troops.py")
    src = pat_k11.sub(kings_block + r"\1", src, count=1)

    lords_spec = [
        ("lord_k5_1", "Colonel Garnet Wolseley", "tf_hero|tf_randomize_face", "fac_kingdom_5", "[itm_english_officer_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_enfield_carbine, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_brown]"),
        ("lord_k5_2", "Major Patrick Robertson-Ross", "tf_hero|tf_randomize_face", "fac_kingdom_5", "[itm_english_officer_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_enfield_3band, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_brown]"),
        ("lord_k5_3", "Captain William Butler", "tf_hero|tf_randomize_face", "fac_kingdom_5", "[itm_english_army_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_sharps_rifle, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_brown]"),
        ("lord_k5_4", "Colonel Samuel Jarvis", "tf_hero|tf_randomize_face", "fac_kingdom_5", "[itm_english_officer_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_enfield_carbine, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_black]"),
        ("lord_k5_5", "Captain Arthur Redvers", "tf_hero|tf_randomize_face", "fac_kingdom_5", "[itm_english_army_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_enfield_carbine, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_brown]"),
        ("lord_k6_1", "General Charles Douay", "tf_hero|tf_randomize_face", "fac_kingdom_6", "[itm_french_inf_uniform, itm_french_hat_off, itm_black_boots, itm_colt_walker_44, itm_cartridges, itm_cavalry_sabre_b, itm_quarter_black]"),
        ("lord_k6_2", "Colonel Pierre Jeanningros", "tf_hero|tf_randomize_face", "fac_kingdom_6", "[itm_french_legion_cav_uniform, itm_french_legion_hat_off, itm_black_boots, itm_enfield_carbine, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_black]"),
        ("lord_k6_3", "Captain Charles Dupin", "tf_hero|tf_randomize_face", "fac_kingdom_6", "[itm_french_hussar_uniform, itm_french_hussar_cap, itm_black_boots, itm_colt_walker_44, itm_cartridges, itm_cavalry_sabre_b, itm_quarter_brown]"),
        ("lord_k6_4", "Colonel Auguste de Castagny", "tf_hero|tf_randomize_face", "fac_kingdom_6", "[itm_french_legion_inf_uniform, itm_french_hat_off, itm_black_boots, itm_enfield_carbine, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_black]"),
        ("lord_k6_5", "General Miguel Miramon", "tf_mexican_man|tf_hero|tf_randomize_face", "fac_kingdom_6", "[itm_mexican_officer_uniform, itm_mexcian_hat_off, itm_black_boots, itm_colt_walker_44, itm_cartridges, itm_cavalry_sabre_b, itm_quarter_black]"),
        ("lord_k7_1", "Crazy Horse", "tf_indian_man|tf_hero|tf_randomize_face", "fac_kingdom_7", "[itm_mapuche_chief_poncho_2, itm_old_white_headress2, itm_hide_boots, itm_winchester_carbine, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_black_1]"),
        ("lord_k7_2", "Sitting Bull", "tf_indian_man|tf_hero|tf_randomize_face", "fac_kingdom_7", "[itm_mapuche_chief_poncho_1, itm_old_white_headress, itm_hide_boots, itm_spencer_b, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_palomino]"),
        ("lord_k7_3", "Chief Gall", "tf_indian_man|tf_hero|tf_randomize_face", "fac_kingdom_7", "[itm_rawhide_coat, itm_feather_a, itm_hide_boots, itm_khergit_bow, itm_arrows, itm_spencer_b, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_black_1]"),
        ("lord_k7_4", "Chief Roman Nose", "tf_indian_man|tf_hero|tf_randomize_face", "fac_kingdom_7", "[itm_mapuche_chief_poncho_2, itm_old_white_headress2, itm_hide_boots, itm_winchester_carbine, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_palomino]"),
        ("lord_k7_5", "Chief Spotted Tail", "tf_indian_man|tf_hero|tf_randomize_face", "fac_kingdom_7", "[itm_rawhide_coat, itm_feather_b, itm_hide_boots, itm_spencer_b, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_black_1]"),
        ("lord_k8_1", "General Daniel H. Wells", "tf_hero|tf_randomize_face", "fac_kingdom_8", "[itm_sheriff_outfit_a, itm_campaign_hat_a, itm_black_boots, itm_remington_rolling_block, itm_cartridges_bolts, itm_colt_walker_44, itm_cartridges, itm_quarter_brown]"),
        ("lord_k8_2", "Porter Rockwell", "tf_hero|tf_randomize_face", "fac_kingdom_8", "[itm_sheriff_outfit_b, itm_hat_d, itm_black_boots, itm_sharps_carbine, itm_cartridges_bolts, itm_colt_walker_44, itm_cartridges, itm_bowie, itm_quarter_black]"),
        ("lord_k8_3", "Colonel Lot Smith", "tf_hero|tf_randomize_face", "fac_kingdom_8", "[itm_cowboy_uniform_c, itm_hat_d, itm_black_boots, itm_winchester_carbine, itm_cartridges_bolts, itm_colt_walker_44, itm_cartridges, itm_quarter_brown]"),
        ("lord_k8_4", "Major Warren Snow", "tf_hero|tf_randomize_face", "fac_kingdom_8", "[itm_cowboy_uniform_a, itm_campaign_hat_a, itm_black_boots, itm_springfield_1855, itm_cartridges_bolts, itm_bowie, itm_quarter_brown]"),
        ("lord_k8_5", "Captain Robert Burton", "tf_hero|tf_randomize_face", "fac_kingdom_8", "[itm_sheriff_outfit_a, itm_hat_d, itm_black_boots, itm_remington_rolling_block, itm_cartridges_bolts, itm_colt_walker_44, itm_cartridges, itm_quarter_black]"),
    ]
    lords_lines = [f"  {MARK_START}"]
    for tid, name, flags, fac, eq in lords_spec:
        lords_lines.append(
            f'  ["{tid}", "{name}", "{name}", {flags}, 0, 0, {fac},\n'
            f'   {eq},\n'
            f'   strength(12)|agility(10)|intellect(11)|charisma(12)|level(25), wp(165)|wp_firearm(185), '
            f'knows_leadership_5|knows_tactics_4|knows_riding_5|knows_ironflesh_4|knows_power_strike_4, '
            f'0x000000018000200336db6db6db6db6db00000000001db6db0000000000000000, '
            f'0x0000000cff00730b6db6db6db7fbffff00000000001efffe0000000000000000],'
        )
    lords_lines.append(f"  {MARK_END}\n")
    pat_k51 = re.compile(r'^([ \t]*\["knight_5_1",)', re.M)
    if not pat_k51.search(src):
        raise RuntimeError("Could not find knight_5_1 in module_troops.py")
    src = pat_k51.sub("\n".join(lords_lines) + r"\1", src, count=1)

    troops_block = f"""  {MARK_START}
  ["can_militia", "Canadian Militia", "Canadian Militiamen", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_ranged, 0, 0, fac_kingdom_5,
   [itm_english_army_uniform_1, itm_steel_toed_boots, itm_enfield_3band, itm_cartridges_bolts, itm_rifleman_knife],
   strength(8)|agility(6)|intellect(5)|charisma(5)|level(12), wp(95)|wp_firearm(115), knows_ironflesh_2|knows_athletics_2|knows_power_strike_2, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["can_regular", "Canadian Line Infantry", "Canadian Line Infantry", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged, 0, 0, fac_kingdom_5,
   [itm_english_army_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_leather_gloves, itm_enfield_3band, itm_cartridges_bolts, itm_rifleman_knife],
   strength(10)|agility(7)|intellect(5)|charisma(5)|level(17), wp(120)|wp_firearm(145), knows_ironflesh_3|knows_athletics_3|knows_power_strike_3, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["can_toronto_rifle", "Royal Toronto Rifleman", "Royal Toronto Riflemen", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged, 0, 0, fac_kingdom_5,
   [itm_english_army_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_leather_gloves, itm_enfield_3band, itm_sharps_rifle, itm_cartridges_bolts, itm_rifleman_knife],
   strength(11)|agility(8)|intellect(6)|charisma(6)|level(22), wp(145)|wp_firearm(180), knows_ironflesh_4|knows_athletics_4|knows_power_strike_3, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["can_redcoat_vet", "Redcoat Veteran Guard", "Redcoat Veteran Guards", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged, 0, 0, fac_kingdom_5,
   [itm_english_officer_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_leather_gloves, itm_sharps_rifle, itm_cartridges_bolts, itm_cavalry_sabre_b],
   strength(13)|agility(9)|intellect(6)|charisma(6)|level(27), wp(175)|wp_firearm(215), knows_ironflesh_5|knows_athletics_5|knows_power_strike_4, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["can_mounted_rifle", "Canadian Mounted Rifle", "Canadian Mounted Rifles", tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_horse|tf_guarantee_ranged, 0, 0, fac_kingdom_5,
   [itm_english_officer_uniform_1, itm_canadian_shako_1, itm_steel_toed_boots, itm_leather_gloves, itm_enfield_carbine, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_brown],
   strength(12)|agility(10)|intellect(6)|charisma(6)|level(26), wp(165)|wp_firearm(200), knows_ironflesh_4|knows_riding_5|knows_horse_archery_4|knows_power_strike_4, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],

  ["fr_voltigeur", "French Voltigeur", "French Voltigeurs", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged, 0, 0, fac_kingdom_6,
   [itm_french_inf_uniform, itm_french_hat_inf, itm_black_boots, itm_enfield_3band, itm_cartridges_bolts, itm_rifleman_knife],
   strength(8)|agility(7)|intellect(5)|charisma(5)|level(13), wp(100)|wp_firearm(120), knows_ironflesh_2|knows_athletics_3|knows_power_strike_2, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["fr_ligne_81", "81e de Ligne Fusilier", "81e de Ligne Fusiliers", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged, 0, 0, fac_kingdom_6,
   [itm_french_inf_uniform, itm_french_hat_inf, itm_black_boots, itm_leather_gloves, itm_springfield_1855, itm_cartridges_bolts, itm_rifleman_knife],
   strength(10)|agility(7)|intellect(5)|charisma(5)|level(18), wp(125)|wp_firearm(150), knows_ironflesh_3|knows_athletics_3|knows_power_strike_3, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["fr_legion_inf", "Foreign Legion Infantry", "Foreign Legion Infantry", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged, 0, 0, fac_kingdom_6,
   [itm_french_legion_inf_uniform, itm_french_legion_hat_inf, itm_black_boots, itm_leather_gloves, itm_sharps_rifle, itm_cartridges_bolts, itm_cavalry_sabre_b],
   strength(13)|agility(9)|intellect(6)|charisma(6)|level(25), wp(170)|wp_firearm(205), knows_ironflesh_5|knows_athletics_4|knows_power_strike_4, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["fr_legion_cav", "Foreign Legion Cavalry", "Foreign Legion Cavalry", tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_horse|tf_guarantee_ranged, 0, 0, fac_kingdom_6,
   [itm_french_legion_cav_uniform, itm_french_legion_hat_cav, itm_black_boots, itm_leather_gloves, itm_enfield_carbine, itm_cartridges_bolts, itm_cavalry_sabre_b, itm_quarter_black],
   strength(12)|agility(10)|intellect(6)|charisma(6)|level(24), wp(165)|wp_firearm(185), knows_ironflesh_4|knows_riding_5|knows_horse_archery_4|knows_power_strike_4, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["fr_hussar", "French Imperial Hussar", "French Imperial Hussars", tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_horse|tf_guarantee_ranged, 0, 0, fac_kingdom_6,
   [itm_french_hussar_uniform, itm_french_hussar_cap, itm_black_boots, itm_leather_gloves, itm_colt_walker_44, itm_cartridges, itm_cavalry_sabre_b, itm_quarter_brown],
   strength(13)|agility(12)|intellect(6)|charisma(7)|level(28), wp(195)|wp_firearm(205), knows_ironflesh_5|knows_riding_6|knows_horse_archery_5|knows_power_strike_5, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],

  ["sioux_hunter", "Lakota Hunter", "Lakota Hunters", tf_indian_man|tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_horse|tf_guarantee_ranged, 0, 0, fac_kingdom_7,
   [itm_native_body_warpaint, itm_feather_a, itm_hide_boots, itm_khergit_bow, itm_arrows, itm_mackie_tomahawk, itm_mustang_palomino],
   strength(9)|agility(9)|intellect(5)|charisma(5)|level(13), wp(115)|wp_firearm(110), knows_riding_4|knows_horse_archery_3|knows_power_draw_4|knows_ironflesh_2, 0x0000000029000001361b4736d020921900000000001db6a80000000000000000, 0x0000000ffa0060045abd8feff751dabc00000000001efd3b0000000000000000],
  ["sioux_brave", "Lakota Brave", "Lakota Braves", tf_indian_man|tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_horse|tf_guarantee_ranged, 0, 0, fac_kingdom_7,
   [itm_rawhide_coat, itm_feather_b, itm_hide_boots, itm_khergit_bow, itm_arrows, itm_spencer_b, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_black_1],
   strength(11)|agility(10)|intellect(5)|charisma(5)|level(18), wp(140)|wp_firearm(150), knows_riding_5|knows_horse_archery_4|knows_power_draw_4|knows_ironflesh_3, 0x0000000029000001361b4736d020921900000000001db6a80000000000000000, 0x0000000ffa0060045abd8feff751dabc00000000001efd3b0000000000000000],
  ["sioux_rider", "Lakota Repeating Rider", "Lakota Repeating Riders", tf_indian_man|tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_horse|tf_guarantee_ranged, 0, 0, fac_kingdom_7,
   [itm_leather_armor, itm_feather_a, itm_hide_boots, itm_spencer_b, itm_winchester_carbine, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_black_1],
   strength(12)|agility(11)|intellect(6)|charisma(6)|level(23), wp(165)|wp_firearm(185), knows_riding_6|knows_horse_archery_5|knows_ironflesh_4|knows_power_strike_4, 0x0000000029000001361b4736d020921900000000001db6a80000000000000000, 0x0000000ffa0060045abd8feff751dabc00000000001efd3b0000000000000000],
  ["sioux_dog_soldier", "Cheyenne Dog Soldier", "Cheyenne Dog Soldiers", tf_indian_man|tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_horse|tf_guarantee_ranged, 0, 0, fac_kingdom_7,
   [itm_mapuche_chief_poncho_2, itm_old_white_headress2, itm_hide_boots, itm_winchester_carbine, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_palomino],
   strength(14)|agility(12)|intellect(6)|charisma(7)|level(27), wp(190)|wp_firearm(215), knows_riding_6|knows_horse_archery_6|knows_ironflesh_5|knows_power_strike_5, 0x0000000029000001361b4736d020921900000000001db6a80000000000000000, 0x0000000ffa0060045abd8feff751dabc00000000001efd3b0000000000000000],
  ["sioux_war_chief", "Lakota War Leader", "Lakota War Leaders", tf_indian_man|tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_horse|tf_guarantee_ranged, 0, 0, fac_kingdom_7,
   [itm_mapuche_chief_poncho_1, itm_old_white_headress, itm_hide_boots, itm_winchester_carbine, itm_cartridges_bolts, itm_mackie_tomahawk, itm_mustang_black_1],
   strength(15)|agility(13)|intellect(7)|charisma(8)|level(29), wp(205)|wp_firearm(225), knows_riding_7|knows_horse_archery_6|knows_ironflesh_6|knows_power_strike_5, 0x0000000029000001361b4736d020921900000000001db6a80000000000000000, 0x0000000ffa0060045abd8feff751dabc00000000001efd3b0000000000000000],

  ["deseret_settler", "Deseret Volunteer", "Deseret Volunteers", tf_american_settler|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_ranged, 0, 0, fac_kingdom_8,
   [itm_cowboy_uniform_a, itm_hat_d, itm_black_boots, itm_hawken, itm_cartridges_bolts, itm_bowie],
   strength(8)|agility(6)|intellect(6)|charisma(5)|level(12), wp(95)|wp_firearm(120), knows_ironflesh_2|knows_athletics_2|knows_power_strike_2, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["deseret_militia", "Nauvoo Legion Militiaman", "Nauvoo Legion Militia", tf_american_settler|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged, 0, 0, fac_kingdom_8,
   [itm_cowboy_uniform_c, itm_campaign_hat_a, itm_black_boots, itm_springfield_1855, itm_cartridges_bolts, itm_bowie],
   strength(10)|agility(7)|intellect(6)|charisma(6)|level(17), wp(120)|wp_firearm(155), knows_ironflesh_3|knows_athletics_3|knows_power_strike_3, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["deseret_rifleman", "Nauvoo Legion Rifleman", "Nauvoo Legion Riflemen", tf_american_settler|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged, 0, 0, fac_kingdom_8,
   [itm_cowboy_uniform_b, itm_hat_d, itm_black_boots, itm_remington_rolling_block, itm_cartridges_bolts, itm_bowie],
   strength(11)|agility(8)|intellect(6)|charisma(6)|level(22), wp(145)|wp_firearm(190), knows_ironflesh_4|knows_athletics_4|knows_power_strike_3, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["deseret_nauvoo_guard", "Nauvoo Legion Sharpshooter", "Nauvoo Legion Sharpshooters", tf_american_settler|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_ranged, 0, 0, fac_kingdom_8,
   [itm_sheriff_outfit_a, itm_campaign_hat_a, itm_black_boots, itm_remington_rolling_block, itm_sharps_rifle, itm_cartridges_bolts, itm_colt_walker_44, itm_cartridges],
   strength(13)|agility(9)|intellect(7)|charisma(7)|level(27), wp(170)|wp_firearm(220), knows_ironflesh_5|knows_athletics_4|knows_power_strike_4, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  ["deseret_danite_rider", "Danite Ranger", "Danite Rangers", tf_american_settler|tf_mounted|tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_helmet|tf_guarantee_horse|tf_guarantee_ranged, 0, 0, fac_kingdom_8,
   [itm_sheriff_outfit_b, itm_hat_d, itm_black_boots, itm_sharps_carbine, itm_winchester_carbine, itm_cartridges_bolts, itm_colt_walker_44, itm_cartridges, itm_quarter_black],
   strength(13)|agility(11)|intellect(7)|charisma(7)|level(26), wp(175)|wp_firearm(210), knows_ironflesh_4|knows_riding_5|knows_horse_archery_5|knows_power_strike_4, 0x0000000000000001124000000020000000000000001c00800000000000000000, 0x0000000fff0072064deeffffffffffff00000000001efff90000000000000000],
  {MARK_END}
"""
    pat_cam = re.compile(r'^([ \t]*\["sex_cam_dummy",)', re.M)
    if not pat_cam.search(src):
        raise RuntimeError("Could not find sex_cam_dummy in module_troops.py")
    src = pat_cam.sub(troops_block + r"\1", src, count=1)

    upgrades_block = f"""\n{MARK_START}
upgrade(troops,"can_militia","can_regular")
upgrade2(troops,"can_regular","can_toronto_rifle","can_mounted_rifle")
upgrade(troops,"can_toronto_rifle","can_redcoat_vet")
upgrade(troops,"fr_voltigeur","fr_ligne_81")
upgrade2(troops,"fr_ligne_81","fr_legion_inf","fr_legion_cav")
upgrade(troops,"fr_legion_cav","fr_hussar")
upgrade(troops,"sioux_hunter","sioux_brave")
upgrade(troops,"sioux_brave","sioux_rider")
upgrade2(troops,"sioux_rider","sioux_dog_soldier","sioux_war_chief")
upgrade(troops,"deseret_settler","deseret_militia")
upgrade2(troops,"deseret_militia","deseret_rifleman","deseret_danite_rider")
upgrade(troops,"deseret_rifleman","deseret_nauvoo_guard")
{MARK_END}
"""
    src = src.rstrip() + "\n" + upgrades_block

    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    print("Updated module_troops.py: added 4 kings, 20 lords, 20 regular troops & upgrade trees.")


def patch_module_party_templates():
    path = os.path.join(MS, "module_party_templates.py")
    with open(path, "r", encoding="utf-8") as f:
        src = strip_marked_blocks(f.read())

    pt_block = f"""  {MARK_START}
  ("kingdom_8_reinforcements_a", "kingdom_8_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_can_militia, 6, 14),(trp_can_regular, 4, 8)]),
  ("kingdom_8_reinforcements_b", "kingdom_8_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_can_regular, 4, 8),(trp_can_toronto_rifle, 3, 6)]),
  ("kingdom_8_reinforcements_c", "kingdom_8_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_can_redcoat_vet, 2, 5),(trp_can_mounted_rifle, 3, 6)]),
  ("kingdom_9_reinforcements_a", "kingdom_9_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_fr_voltigeur, 6, 14),(trp_fr_ligne_81, 4, 8)]),
  ("kingdom_9_reinforcements_b", "kingdom_9_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_fr_ligne_81, 4, 8),(trp_fr_legion_inf, 3, 6)]),
  ("kingdom_9_reinforcements_c", "kingdom_9_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_fr_legion_cav, 2, 5),(trp_fr_hussar, 3, 6)]),
  ("kingdom_10_reinforcements_a", "kingdom_10_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_sioux_hunter, 6, 12),(trp_sioux_brave, 4, 8)]),
  ("kingdom_10_reinforcements_b", "kingdom_10_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_sioux_brave, 4, 8),(trp_sioux_rider, 3, 7)]),
  ("kingdom_10_reinforcements_c", "kingdom_10_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_sioux_dog_soldier, 2, 5),(trp_sioux_war_chief, 2, 4)]),
  ("kingdom_11_reinforcements_a", "kingdom_11_reinforcements_a", 0, 0, fac_commoners, 0, [(trp_deseret_settler, 6, 14),(trp_deseret_militia, 4, 8)]),
  ("kingdom_11_reinforcements_b", "kingdom_11_reinforcements_b", 0, 0, fac_commoners, 0, [(trp_deseret_militia, 4, 8),(trp_deseret_rifleman, 3, 6)]),
  ("kingdom_11_reinforcements_c", "kingdom_11_reinforcements_c", 0, 0, fac_commoners, 0, [(trp_deseret_nauvoo_guard, 2, 5),(trp_deseret_danite_rider, 3, 6)]),
  {MARK_END}
"""
    pat_k7d = re.compile(r'(\("kingdom_7_reinforcements_d"[^\n]+\n)')
    if not pat_k7d.search(src):
        raise RuntimeError("Could not find kingdom_7_reinforcements_d in module_party_templates.py")
    src = pat_k7d.sub(r"\1" + pt_block, src, count=1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    print("Updated module_party_templates.py: added kingdom_8..11 reinforcement templates.")


def patch_module_parties():
    path = os.path.join(MS, "module_parties.py")
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()

    for pid, name, _cns, x, y, *_ in SIX_TOWNS:
        new_line = (
            f'  ("{pid}", "{name}", icon_usa_town_a|pf_town, no_menu, pt_none, '
            f'fac_neutral, 0, ai_bhvr_hold, 0, ({x:.2f}, {y:.2f}), [], 170),'
        )
        pat = re.compile(rf'^[ \t]*\("{pid}",[^\n]+$', re.M)
        if not pat.search(src):
            raise RuntimeError(f"Could not find {pid} in module_parties.py")
        src = pat.sub(new_line, src, count=1)

    for idx in range(7, 11):
        pid = f"town_placeholder_{idx:02d}"
        pat = re.compile(rf'^([ \t]*\("{pid}",[^,]+,\s*)([^,]+)(,[^\n]+)$', re.M)
        m = pat.search(src)
        if m and "pf_disabled" not in m.group(2):
            src = pat.sub(r"\g<1>\g<2>|pf_disabled\g<3>", src, count=1)

    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    print("Updated module_parties.py: enabled all 6 Western towns (town_placeholder_01..06).")


def patch_module_scripts():
    path = os.path.join(MS, "module_scripts.py")
    with open(path, "r", encoding="utf-8") as f:
        src = strip_marked_blocks(f.read())

    # 1. Tier-1 troop slots for culture_8..11
    t1_block = f"""    {MARK_START}
    (faction_set_slot, "fac_culture_8", slot_faction_tier_1_troop, "trp_can_militia"),
    (faction_set_slot, "fac_culture_9", slot_faction_tier_1_troop, "trp_fr_voltigeur"),
    (faction_set_slot, "fac_culture_10", slot_faction_tier_1_troop, "trp_sioux_hunter"),
    (faction_set_slot, "fac_culture_11", slot_faction_tier_1_troop, "trp_deseret_settler"),
    {MARK_END}
"""
    pat_c7_t1 = re.compile(r'([ \t]*\(faction_set_slot, "fac_culture_7", slot_faction_tier_1_troop, "trp_gambler"\),\n)')
    if not pat_c7_t1.search(src):
        raise RuntimeError("Could not find fac_culture_7 tier_1_troop anchor")
    src = pat_c7_t1.sub(r"\1" + t1_block, src, count=1)

    # 2. Culture tier 1..5 slots (41..45) & kingdom_5..8 culture/king bindings
    k_bind_block = f"""    {MARK_START}
    (faction_set_slot, "fac_culture_8", 41, "trp_can_militia"),
    (faction_set_slot, "fac_culture_8", 42, "trp_can_regular"),
    (faction_set_slot, "fac_culture_8", 43, "trp_can_toronto_rifle"),
    (faction_set_slot, "fac_culture_8", 44, "trp_can_mounted_rifle"),
    (faction_set_slot, "fac_culture_8", 45, "trp_can_redcoat_vet"),
    (faction_set_slot, "fac_culture_9", 41, "trp_fr_voltigeur"),
    (faction_set_slot, "fac_culture_9", 42, "trp_fr_ligne_81"),
    (faction_set_slot, "fac_culture_9", 43, "trp_fr_legion_inf"),
    (faction_set_slot, "fac_culture_9", 44, "trp_fr_legion_cav"),
    (faction_set_slot, "fac_culture_9", 45, "trp_fr_hussar"),
    (faction_set_slot, "fac_culture_10", 41, "trp_sioux_hunter"),
    (faction_set_slot, "fac_culture_10", 42, "trp_sioux_brave"),
    (faction_set_slot, "fac_culture_10", 43, "trp_sioux_rider"),
    (faction_set_slot, "fac_culture_10", 44, "trp_sioux_dog_soldier"),
    (faction_set_slot, "fac_culture_10", 45, "trp_sioux_war_chief"),
    (faction_set_slot, "fac_culture_11", 41, "trp_deseret_settler"),
    (faction_set_slot, "fac_culture_11", 42, "trp_deseret_militia"),
    (faction_set_slot, "fac_culture_11", 43, "trp_deseret_rifleman"),
    (faction_set_slot, "fac_culture_11", 44, "trp_deseret_danite_rider"),
    (faction_set_slot, "fac_culture_11", 45, "trp_deseret_nauvoo_guard"),
    (faction_set_slot, "fac_kingdom_5", 9, "fac_culture_8"),
    (faction_set_slot, "fac_kingdom_5", 10, "trp_kingdom_5_lord"),
    (faction_set_slot, "fac_kingdom_6", 9, "fac_culture_9"),
    (faction_set_slot, "fac_kingdom_6", 10, "trp_kingdom_6_lord"),
    (faction_set_slot, "fac_kingdom_7", 9, "fac_culture_10"),
    (faction_set_slot, "fac_kingdom_7", 10, "trp_kingdom_7_lord"),
    (faction_set_slot, "fac_kingdom_8", 9, "fac_culture_11"),
    (faction_set_slot, "fac_kingdom_8", 10, "trp_kingdom_8_lord"),
    {MARK_END}
"""
    pat_k4 = re.compile(r'([ \t]*\(faction_set_slot, "fac_kingdom_4", 10, "trp_kingdom_4_lord"\),\n)')
    if not pat_k4.search(src):
        raise RuntimeError("Could not find fac_kingdom_4 lord anchor")
    src = pat_k4.sub(r"\1" + k_bind_block, src, count=1)

    # 3. Guard/Reinforcement branches for culture_8..11
    reinf_block = f"""      {MARK_START}
      (else_try),
        (faction_slot_eq, ":var24", 9, "fac_culture_8"),
        (faction_set_slot, ":var24", 48, 0),
        (faction_set_slot, ":var24", 49, "trp_can_regular"),
        (faction_set_slot, ":var24", 50, "trp_can_toronto_rifle"),
        (faction_set_slot, ":var24", 51, "trp_can_redcoat_vet"),
        (faction_set_slot, ":var24", 52, "trp_can_mounted_rifle"),
        (faction_set_slot, ":var24", 77, "pt_kingdom_8_reinforcements_a"),
        (faction_set_slot, ":var24", 78, "pt_kingdom_8_reinforcements_b"),
        (faction_set_slot, ":var24", 79, "pt_kingdom_8_reinforcements_c"),
      (else_try),
        (faction_slot_eq, ":var24", 9, "fac_culture_9"),
        (faction_set_slot, ":var24", 48, 0),
        (faction_set_slot, ":var24", 49, "trp_fr_ligne_81"),
        (faction_set_slot, ":var24", 50, "trp_fr_legion_inf"),
        (faction_set_slot, ":var24", 51, "trp_fr_legion_cav"),
        (faction_set_slot, ":var24", 52, "trp_fr_hussar"),
        (faction_set_slot, ":var24", 77, "pt_kingdom_9_reinforcements_a"),
        (faction_set_slot, ":var24", 78, "pt_kingdom_9_reinforcements_b"),
        (faction_set_slot, ":var24", 79, "pt_kingdom_9_reinforcements_c"),
      (else_try),
        (faction_slot_eq, ":var24", 9, "fac_culture_10"),
        (faction_set_slot, ":var24", 48, 0),
        (faction_set_slot, ":var24", 49, "trp_sioux_brave"),
        (faction_set_slot, ":var24", 50, "trp_sioux_rider"),
        (faction_set_slot, ":var24", 51, "trp_sioux_dog_soldier"),
        (faction_set_slot, ":var24", 52, "trp_sioux_war_chief"),
        (faction_set_slot, ":var24", 77, "pt_kingdom_10_reinforcements_a"),
        (faction_set_slot, ":var24", 78, "pt_kingdom_10_reinforcements_b"),
        (faction_set_slot, ":var24", 79, "pt_kingdom_10_reinforcements_c"),
      (else_try),
        (faction_slot_eq, ":var24", 9, "fac_culture_11"),
        (faction_set_slot, ":var24", 48, 0),
        (faction_set_slot, ":var24", 49, "trp_deseret_militia"),
        (faction_set_slot, ":var24", 50, "trp_deseret_rifleman"),
        (faction_set_slot, ":var24", 51, "trp_deseret_nauvoo_guard"),
        (faction_set_slot, ":var24", 52, "trp_deseret_danite_rider"),
        (faction_set_slot, ":var24", 77, "pt_kingdom_11_reinforcements_a"),
        (faction_set_slot, ":var24", 78, "pt_kingdom_11_reinforcements_b"),
        (faction_set_slot, ":var24", 79, "pt_kingdom_11_reinforcements_c"),
      {MARK_END}
"""
    pat_k7_reinf = re.compile(r'([ \t]*\(faction_set_slot, ":var24", 79, "pt_kingdom_7_reinforcements_c"\),\n)')
    if not pat_k7_reinf.search(src):
        raise RuntimeError("Could not find pt_kingdom_7_reinforcements_c anchor")
    src = pat_k7_reinf.sub(r"\1" + reinf_block, src, count=1)

    # 4. Self-contained 6-town scene & NPC bindings (between p_town_9 slot 25 and castle loop)
    scene_lines = [f"    {MARK_START}"]
    for i, (pid, name, _cns, x, y, center, sub, ti, *_rest) in enumerate(SIX_TOWNS, 1):
        p = f"p_{pid}"
        scene_lines.append(f"    # {i}. {name} ({x:.2f}, {y:.2f})")
        scene_lines.append(f'    (party_set_slot, "{p}", 10, "{center}"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 11, "{sub}_castle"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 12, "{sub}_prison"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 13, "{sub}_tavern"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 14, "{sub}_store"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 16, "{sub}_arena"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 17, "{sub}_alley"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 18, "{sub}_walls"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 20, "trp_town_{ti}_tavernkeeper"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 21, "trp_town_{ti}_weaponsmith"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 22, "trp_town_{ti}_armorer"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 23, "trp_town_{ti}_merchant"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 24, "trp_town_{ti}_horse_merchant"),')
        scene_lines.append(f'    (party_set_slot, "{p}", 25, "trp_town_{ti}_mayor"),')
    scene_lines.append(f"    {MARK_END}\n")

    pat_scenes = re.compile(
        r'([ \t]*\(party_set_slot, "p_town_9", 25, -1\),\n)'
        r'(?:.*?)'
        r'([ \t]*\(try_for_range, ":var32", "p_castle_1", "p_village_1"\),)',
        re.S,
    )
    if not pat_scenes.search(src):
        raise RuntimeError("Could not locate p_town_9 -> castle loop anchor in module_scripts.py")
    src = pat_scenes.sub(r"\1" + "\n".join(scene_lines) + r"\2", src, count=1)

    # 5. Clean any legacy town_placeholder ownership/garrison/slot-50 lines, then insert unified 6-town ownership block
    src = re.sub(
        r'^[ \t]*# --- \[1866-4X-EXPANSION\] (?:Faction & Lord ownership|Ownership, Prosperity).*?\n',
        '',
        src,
        flags=re.M,
    )
    src = re.sub(
        r'^[ \t]*\((?:call_script, "script_give_center_to_(?:lord|faction_aux)"|party_add_template|party_clear), "p_town_placeholder_\d+".*\n',
        '',
        src,
        flags=re.M,
    )
    src = re.sub(
        r'^[ \t]*\(party_set_slot, "p_town_placeholder_\d+", 50,.*\n',
        '',
        src,
        flags=re.M,
    )

    own_lines = [f"    {MARK_START}"]
    for pid, name, _cns, _x, _y, _c, _s, _ti, lord, prosp, pt_pref in SIX_TOWNS:
        p = f"p_{pid}"
        own_lines.append(f'    (call_script, "script_give_center_to_lord", "{p}", "{lord}", 0),')
        own_lines.append(f'    (party_set_slot, "{p}", 50, {prosp}),')
        own_lines.append(f'    (party_add_template, "{p}", "{pt_pref}_a"),')
        own_lines.append(f'    (party_add_template, "{p}", "{pt_pref}_b"),')
        own_lines.append(f'    (party_add_template, "{p}", "{pt_pref}_c"),')
    own_lines.extend([
        '    (call_script, "script_set_trade_route_between_centers", "p_town_placeholder_01", "p_town_placeholder_02"),',
        '    (call_script, "script_set_trade_route_between_centers", "p_town_placeholder_01", "p_town_placeholder_03"),',
        '    (call_script, "script_set_trade_route_between_centers", "p_town_placeholder_01", "p_town_placeholder_06"),',
        '    (call_script, "script_set_trade_route_between_centers", "p_town_placeholder_03", "p_town_placeholder_04"),',
        '    (call_script, "script_set_trade_route_between_centers", "p_town_placeholder_03", "p_town_placeholder_05"),',
        '    (call_script, "script_set_trade_route_between_centers", "p_town_placeholder_05", "p_town_placeholder_06"),',
        '    (call_script, "script_set_trade_route_between_centers", "p_town_placeholder_04", "p_town_1"),',
        f"    {MARK_END}\n",
    ])
    pat_owner = re.compile(r'([ \t]*\(call_script, "script_give_center_to_faction_aux", "p_castle_12", "fac_kingdom_2"\),\n)')
    if not pat_owner.search(src):
        raise RuntimeError("Could not locate p_castle_12 ownership anchor in module_scripts.py")
    src = pat_owner.sub(r"\1" + "\n".join(own_lines), src, count=1)

    # Self-audit: verify all 84 scene/NPC slot lines (6 towns x 14 slots) are intact
    hits = len(re.findall(r'\(party_set_slot, "p_town_placeholder_0[1-6]", (?:1[0-8]|2[0-5]),', src))
    assert hits == 84, f"Expected 84 scene/NPC slot lines, got {hits}"

    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    print(f"Updated module_scripts.py: verified {hits}/84 scene/NPC slots + 4 new kingdoms & trade routes.")


def patch_module_triggers():
    """Weaponsmith restock: add branches for fac_kingdom_5..8, copied from the culturally closest
    existing kingdom (tune the numbers later). Without them the new kingdoms' weapon shops stay empty."""
    path = os.path.join(MS, "module_triggers.py")
    with open(path, "r", encoding="utf-8") as f:
        src = strip_marked_blocks(f.read())

    def pat_k(fac):
        return re.compile(rf'[ \t]*\(eq, ":var1", "{fac}"\),\n((?:[ \t]*\(troop_add_merchandise, reg2, [^\n]+\n)+)')

    profiles = {}
    for fac in ("fac_kingdom_1", "fac_kingdom_2", "fac_kingdom_3"):
        m = pat_k(fac).search(src)
        if not m:
            raise RuntimeError(f"Could not find weaponsmith branch for {fac} in module_triggers.py")
        profiles[fac] = m.group(1)

    copy_from = [  # (new kingdom, closest existing profile)
        ("fac_kingdom_5", "fac_kingdom_1"),  # British North America <- USA (rifle-heavy)
        ("fac_kingdom_6", "fac_kingdom_2"),  # French Empire         <- Mexico (sabres + carbines)
        ("fac_kingdom_7", "fac_kingdom_3"),  # Sioux Confederation   <- Apache (bows + thrown)
        ("fac_kingdom_8", "fac_kingdom_1"),  # State of Deseret      <- USA
    ]
    block = [f"      {MARK_START}\n"]
    for new_fac, old_fac in copy_from:
        block.append("      (else_try),\n")
        block.append(f'        (eq, ":var1", "{new_fac}"),\n')
        block.append(profiles[old_fac])
    block.append(f"      {MARK_END}\n")

    m1 = pat_k("fac_kingdom_1").search(src)
    src = src[:m1.end()] + "".join(block) + src[m1.end():]

    with open(path, "w", encoding="utf-8") as f:
        f.write(src)
    print("Updated module_triggers.py: weaponsmith restock branches for fac_kingdom_5..8.")


def verify_merchant_offsets():
    """Assert the offset invariant used by game_start and the weaponsmith trigger:
    trp_town_1_<kind> + (P - p_town_1) is P's own <kind> for P in [p_town_1, p_town_placeholder_07)."""
    with open(os.path.join(MS, "module_troops.py"), "r", encoding="utf-8") as f:
        tids = re.findall(r'^[ \t]*\["([^"]+)",\s*"[^"]*"', f.read(), re.M)
    with open(os.path.join(MS, "module_parties.py"), "r", encoding="utf-8") as f:
        pids = re.findall(r'^[ \t]*\("([^"]+)",\s*"[^"]*"', f.read(), re.M)
    t = {tid: i for i, tid in enumerate(tids)}
    p = {pid: i for i, pid in enumerate(pids)}
    expected = {"village_17b": 18}
    expected.update({row[0]: row[7] for row in SIX_TOWNS})
    for kind in MERCHANT_KINDS:
        base = t[f"town_1_{kind}"]
        for n in range(1, 25):
            got = t.get(f"town_{n}_{kind}")
            assert got == base + n - 1, f"trp_town_{n}_{kind} is not contiguous (index {got})"
        for pid, n in expected.items():
            off = p[pid] - p["town_1"]
            assert off == n - 1, f"p_{pid} offset {off} != trp_town_{n}_{kind} offset {n - 1}"
    print(f"Verified merchant offsets: {len(MERCHANT_KINDS)} kinds x town_1..24; village_17b + 6 Western towns aligned.")


def regenerate_id_files():
    """Pre-regenerate ID_factions.py, ID_troops.py, and ID_party_templates.py to break circular import on pass 1."""
    # 1. ID_factions.py
    with open(os.path.join(MS, "module_factions.py"), "r", encoding="utf-8") as f:
        fids = re.findall(r'^[ \t]*\("([^"]+)",\s*"[^"]*"', f.read(), re.M)
    with open(os.path.join(MS, "ID_factions.py"), "w", encoding="utf-8") as f:
        for i, fid in enumerate(fids):
            f.write(f"fac_{convert_to_identifier(fid)} = {i}\n")
    print(f"Pre-regenerated ID_factions.py ({len(fids)} factions, including fac_kingdom_5..8 & fac_culture_8..11).")

    # 2. ID_troops.py
    with open(os.path.join(MS, "module_troops.py"), "r", encoding="utf-8") as f:
        tids = re.findall(r'^[ \t]*\["([^"]+)",\s*"[^"]*"', f.read(), re.M)
    with open(os.path.join(MS, "ID_troops.py"), "w", encoding="utf-8") as f:
        for i, tid in enumerate(tids):
            f.write(f"trp_{convert_to_identifier(tid)} = {i}\n")
    print(f"Pre-regenerated ID_troops.py ({len(tids)} troops).")

    # 3. ID_party_templates.py
    with open(os.path.join(MS, "module_party_templates.py"), "r", encoding="utf-8") as f:
        pids = re.findall(r'^[ \t]*\("([^"]+)",\s*"[^"]*"', f.read(), re.M)
    with open(os.path.join(MS, "ID_party_templates.py"), "w", encoding="utf-8") as f:
        for i, pid in enumerate(pids):
            f.write(f"pt_{convert_to_identifier(pid)} = {i}\n")
    print(f"Pre-regenerated ID_party_templates.py ({len(pids)} party templates).")


def patch_cns_csv():
    fac_entries = {
        "fac_kingdom_5": "英 属 加 拿 大",
        "fac_kingdom_6": "法 帝 国 远 征 军",
        "fac_kingdom_7": "苏 族 联 盟",
        "fac_kingdom_8": "摩 门 教 团",
    }
    party_entries = {f"p_{pid}": cns for pid, _name, cns, *_ in SIX_TOWNS}
    troop_entries = {}
    for n, _mn, mayor_cns, *_ in NEW_MERCHANT_TOWNS:
        for kind in MERCHANT_KINDS:
            name = mayor_cns if kind == "mayor" else MERCHANT_KIND_CNS[kind]
            troop_entries[f"trp_town_{n}_{kind}"] = name
            troop_entries[f"trp_town_{n}_{kind}_pl"] = name
    for base in [REPO_DIR, GAME_MODULE_DIR]:
        fcsv = os.path.join(base, "languages", "cns", "factions.csv")
        if os.path.exists(fcsv):
            with open(fcsv, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.read().splitlines()
            lines = [l for l in lines if not any(l.startswith(k + "|") for k in fac_entries)]
            for k, v in fac_entries.items():
                lines.append(f"{k}|{v}")
            with open(fcsv, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            print(f"Updated {fcsv}")

        pcsv = os.path.join(base, "languages", "cns", "parties.csv")
        if os.path.exists(pcsv):
            with open(pcsv, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.read().splitlines()
            lines = [l for l in lines if not any(l.startswith(k + "|") for k in party_entries)]
            for k, v in party_entries.items():
                lines.append(f"{k}|{v}")
            with open(pcsv, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            print(f"Updated {pcsv}")

        tcsv = os.path.join(base, "languages", "cns", "troops.csv")
        if os.path.exists(tcsv):
            with open(tcsv, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.read().splitlines()
            lines = [l for l in lines if l.split("|", 1)[0] not in troop_entries]
            for k, v in troop_entries.items():
                lines.append(f"{k}|{v}")
            with open(tcsv, "w", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
            print(f"Updated {tcsv}")


def main():
    patch_module_factions()
    patch_module_troops()
    patch_module_party_templates()
    patch_module_parties()
    patch_module_scripts()
    patch_module_triggers()
    regenerate_id_files()
    verify_merchant_offsets()
    patch_cns_csv()
    print("SUCCESS! All 4 new kingdoms & 6 Western towns ready. Now run: bash ModuleSystem/build_module.sh")


if __name__ == "__main__":
    main()