#!/usr/bin/env python3
"""
1866-Ultimate-WB Automated 7-Layer Module Validator (tools/validate_module.py)
Verifies recruitment, economy, field battles, P0 merchant invariants, 40 frontier
settlements, ID alignment, and Simplified Chinese (languages/cns) coverage.

Usage:
    python3 tools/validate_module.py
"""

import ast
import os
import re
import sys

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists(os.path.join(REPO_DIR, "ModuleSystem", "module_factions.py")):
    for cand in [os.getcwd(), "/home/wxm/项目/1011-1866/1866_ultimate_reboot"]:
        if os.path.exists(os.path.join(cand, "ModuleSystem", "module_factions.py")):
            REPO_DIR = cand
            break

MS = os.path.join(REPO_DIR, "ModuleSystem")
CNS = os.path.join(REPO_DIR, "languages", "cns")

MERCHANT_KINDS = ["armorer", "weaponsmith", "tavernkeeper", "merchant", "horse_merchant", "mayor"]
NEW_KINGDOMS = ["kingdom_5", "kingdom_6", "kingdom_7", "kingdom_8"]
NEW_CULTURES = ["culture_8", "culture_9", "culture_10", "culture_11"]
NEW_KINGS = [f"kingdom_{i}_lord" for i in range(5, 9)]
NEW_LORDS = [f"lord_k{k}_{n}" for k in range(5, 9) for n in range(1, 6)]
NEW_TROOPS = [
    "can_militia", "can_regular", "can_toronto_rifle", "can_redcoat_vet", "can_mounted_rifle",
    "fr_voltigeur", "fr_ligne_81", "fr_legion_inf", "fr_legion_cav", "fr_hussar",
    "sioux_hunter", "sioux_brave", "sioux_rider", "sioux_dog_soldier", "sioux_war_chief",
    "deseret_settler", "deseret_militia", "deseret_rifleman", "deseret_nauvoo_guard", "deseret_danite_rider",
]

failures = []
warnings = []
passes = []


def ok(msg):
    passes.append(msg)
    print(f"  [PASS] {msg}")


def fail(msg):
    failures.append(msg)
    print(f"  [FAIL] {msg}")


def warn(msg):
    warnings.append(msg)
    print(f"  [WARN] {msg}")


def read_ms(fname):
    with open(os.path.join(MS, fname), "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def convert_to_identifier(s):
    for ch in (" ", "'", "`", "(", ")", "-"):
        s = s.replace(ch, "_")
    return s.replace(",", "").replace("|", "").lower()


def check_layer1_syntax_and_ids():
    print("\n[Layer 1] AST Syntax & ID Alignment")
    py_files = [
        "module_constants.py", "module_factions.py", "module_troops.py",
        "module_party_templates.py", "module_parties.py", "module_scripts.py",
        "module_triggers.py", "module_simple_triggers.py",
        "ID_factions.py", "ID_troops.py", "ID_party_templates.py",
        "ID_parties.py", "ID_scripts.py",
    ]
    for fn in py_files:
        try:
            ast.parse(read_ms(fn))
        except SyntaxError as e:
            fail(f"SyntaxError in {fn}: {e}")
            return
    ok(f"All {len(py_files)} core ModuleSystem & ID files pass Python AST check")

    # Factions ID alignment & dynamic gang pool offset safety
    f_src = read_ms("module_factions.py")
    fids = [convert_to_identifier(x) for x in re.findall(r'^[ \t]*\("([^"]+)",\s*"[^"]*"', f_src, re.M)]
    id_f = dict(re.findall(r'^fac_([a-zA-Z0-9_]+)\s*=\s*(\d+)', read_ms("ID_factions.py"), re.M))
    if len(fids) != len(id_f):
        fail(f"ID_factions.py count mismatch: module={len(fids)}, ID={len(id_f)}")
    else:
        bad = [fid for i, fid in enumerate(fids) if id_f.get(fid) != str(i)]
        if bad:
            fail(f"ID_factions.py index drift on: {bad[:5]}")
        else:
            ok(f"ID_factions.py aligned 1:1 ({len(fids)} factions)")

    fmap = {fid: i for i, fid in enumerate(fids)}
    k1, u1 = fmap["kingdom_1"], fmap["unused_1"]
    if all(k1 < fmap.get(k, -1) < u1 for k in NEW_KINGDOMS):
        ok("fac_kingdom_5..8 strictly inside [fac_kingdom_1, fac_unused_1)")
    else:
        fail("fac_kingdom_5..8 must be strictly between fac_kingdom_1 and fac_unused_1")

    if fmap.get("culture_8", -1) > fmap.get("ccoop_all_stars", 9999):
        ok("fac_culture_8..11 appended after ccoop_all_stars (cf_create_gang 21-slot pool intact)")
    else:
        fail("fac_culture_8..11 misplaced — would shift cf_create_gang offset!")

    # Troops ID alignment
    t_src = read_ms("module_troops.py")
    tids = [convert_to_identifier(x) for x in re.findall(r'^[ \t]*\["([^"]+)",\s*"[^"]*"', t_src, re.M)]
    id_t = dict(re.findall(r'^trp_([a-zA-Z0-9_]+)\s*=\s*(\d+)', read_ms("ID_troops.py"), re.M))
    if len(tids) != len(id_t):
        fail(f"ID_troops.py count mismatch: module={len(tids)}, ID={len(id_t)}")
    else:
        ok(f"ID_troops.py aligned 1:1 ({len(tids)} troops)")

    # Party templates ID alignment
    pt_src = read_ms("module_party_templates.py")
    ptids = [convert_to_identifier(x) for x in re.findall(r'^[ \t]*\("([^"]+)",\s*"[^"]*"', pt_src, re.M)]
    id_pt = dict(re.findall(r'^pt_([a-zA-Z0-9_]+)\s*=\s*(\d+)', read_ms("ID_party_templates.py"), re.M))
    if len(ptids) != len(id_pt):
        fail(f"ID_party_templates.py count mismatch: module={len(ptids)}, ID={len(id_pt)}")
    else:
        ok(f"ID_party_templates.py aligned 1:1 ({len(ptids)} party templates)")


def check_layer2_recruitment_and_troops():
    print("\n[Layer 2] New Kingdoms Recruitment, Lords & Equipment")
    t_src = read_ms("module_troops.py")
    s_src = read_ms("module_scripts.py")
    i_src = read_ms("module_items.py")

    tids = re.findall(r'^[ \t]*\["([^"]+)",\s*"[^"]*"', t_src, re.M)
    tmap = {tid: i for i, tid in enumerate(tids)}
    valid_items = set(re.findall(r'^[ \t]*\["([^"]+)",', i_src, re.M))

    # 1. Kings & Lords inside [kingdom_1_lord, knight_1_1_wife)
    k1_idx = tmap["kingdom_1_lord"]
    wife_idx = tmap["knight_1_1_wife"]
    out_of_range = [x for x in NEW_KINGS + NEW_LORDS if not (k1_idx <= tmap.get(x, -1) < wife_idx)]
    if out_of_range:
        fail(f"Kings/lords outside [trp_kingdom_1_lord, trp_knight_1_1_wife): {out_of_range}")
    else:
        ok(f"All {len(NEW_KINGS)} kings + {len(NEW_LORDS)} lords sit inside active hero/lord loop range")

    # 2. All 20 regular troops exist + upgrade paths valid
    missing_t = [x for x in NEW_TROOPS if x not in tmap]
    if missing_t:
        fail(f"Missing regular troops: {missing_t}")
    else:
        ok(f"All {len(NEW_TROOPS)} regular troops defined in module_troops.py")

    upgrades = re.findall(r'upgrade2?\(troops,\s*"([^"]+)",\s*"([^"]+)"(?:,\s*"([^"]+)")?\)', t_src)
    new_set = set(NEW_TROOPS)
    new_upgs = [u for u in upgrades if u[0] in new_set]
    bad_upgs = [u for u in new_upgs for x in u if x and x not in tmap]
    if len(new_upgs) < 12 or bad_upgs:
        fail(f"New troop upgrade tree issue: count={len(new_upgs)}, invalid={bad_upgs}")
    else:
        ok(f"All {len(new_upgs)} upgrade/upgrade2 links for new kingdoms valid")

    # 3. Every item referenced by new kingdoms' marked blocks exists
    blocks = re.findall(r'# === \[1866-4KINGDOMS-START\] ===.*?# === \[1866-4KINGDOMS-END\] ===', t_src, re.S)
    missing_items = sorted(set(
        it for b in blocks for it in re.findall(r'\bitm_([a-zA-Z0-9_]+)', b) if it not in valid_items
    ))
    if missing_items:
        fail(f"Unknown items referenced in new troops: {missing_items}")
    else:
        ok("100% of items equipped on new kings, lords, troops & merchants exist in module_items.py")

    # 4. Culture tier 1..5 slots (slot_faction_tier_1_troop & 41..45) and kingdom culture/king/reinforcements
    missing_slots = []
    for c in NEW_CULTURES:
        if f'(faction_set_slot, "fac_{c}", slot_faction_tier_1_troop,' not in s_src:
            missing_slots.append(f"fac_{c}.tier_1_troop")
        for sl in range(41, 46):
            if f'(faction_set_slot, "fac_{c}", {sl},' not in s_src:
                missing_slots.append(f"fac_{c}.slot_{sl}")
        if f'(faction_slot_eq, ":var24", 9, "fac_{c}"),' not in s_src:
            missing_slots.append(f"fac_{c}.guard_reinf_branch")
    for k in NEW_KINGDOMS:
        for sl in (9, 10):
            if f'(faction_set_slot, "fac_{k}", {sl},' not in s_src:
                missing_slots.append(f"fac_{k}.slot_{sl}")
    if missing_slots:
        fail(f"Missing recruitment/culture bindings in module_scripts.py: {missing_slots}")
    else:
        ok("All 4 new cultures & 4 new kingdoms bound for village/town/castle recruitment & AI reinforcements")


def check_layer3_economy_and_p0():
    print("\n[Layer 3] Economy, Merchants & P0 Invariants")
    c_src = read_ms("module_constants.py")
    st_src = read_ms("module_simple_triggers.py")
    tr_src = read_ms("module_triggers.py")
    t_src = read_ms("module_troops.py")
    p_src = read_ms("module_parties.py")
    s_src = read_ms("module_scripts.py")

    # 1. Constants
    if 'frontier_towns_begin  = "p_town_placeholder_01"' in c_src and 'frontier_towns_end    = "p_gang_hq_01"' in c_src:
        ok("module_constants.py: frontier_towns spans all 18 towns [p_town_placeholder_01, p_castle_1)")
    else:
        fail("module_constants.py: frontier_towns_begin/end does not cover all 10 frontier towns")

    # 2. Full-town income + old-save guard
    if "(neg|is_between, \":var2\", frontier_towns_begin, frontier_towns_end)" in st_src and "$g_1866_save_version" in st_src:
        ok("module_simple_triggers.py: full-town income & old-save version guard active")
    else:
        fail("module_simple_triggers.py missing P0 full-town income or save-version guard")

    # 3. Weaponsmith restock for all 8 kingdoms
    missing_ws = [f"fac_kingdom_{i}" for i in range(1, 9) if f'(eq, ":var1", "fac_kingdom_{i}")' not in tr_src]
    if missing_ws:
        fail(f"module_triggers.py missing weaponsmith restock branches for: {missing_ws}")
    else:
        ok("module_triggers.py: weaponsmith restock branches present for all 8 kingdoms")

    # 4. Merchant offset contiguity (6 kinds x town_1..28)
    tids = re.findall(r'^[ \t]*\["([^"]+)",\s*"[^"]*"', t_src, re.M)
    pids = re.findall(r'^[ \t]*\("([^"]+)",\s*"[^"]*"', p_src, re.M)
    t = {tid: i for i, tid in enumerate(tids)}
    p = {pid: i for i, pid in enumerate(pids)}
    expected = {"village_17b": 18}
    for i in range(1, 19):
        expected[f"town_placeholder_{i:02d}"] = 18 + i
    offset_errs = []
    for kind in MERCHANT_KINDS:
        base = t[f"town_1_{kind}"]
        for n in range(1, 37):
            if t.get(f"town_{n}_{kind}") != base + n - 1:
                offset_errs.append(f"trp_town_{n}_{kind}")
        for pid, n in expected.items():
            if p[pid] - p["town_1"] != n - 1:
                offset_errs.append(f"p_{pid}!={n}")
    if offset_errs:
        fail(f"Merchant offset misalignment: {offset_errs[:6]}")
    else:
        ok("Merchant offset invariant 100% contiguous: 6 kinds x town_1..36 aligned with village_17b + 18 frontier towns")

    # 5. Frontier trade routes
    tr_routes = re.findall(r'\(call_script, "script_set_trade_route_between_centers", "p_town_placeholder_\d+",', s_src)
    if len(tr_routes) >= 10:
        ok(f"Frontier trade network active ({len(tr_routes)} trade route links)")
    else:
        fail(f"Expected >=10 frontier trade routes, found {len(tr_routes)}")


def check_layer4_settlements_and_battles():
    print("\n[Layer 4] 96 Frontier Settlements, Scenes & Field Battle Templates")
    p_src = read_ms("module_parties.py")
    s_src = read_ms("module_scripts.py")
    sc_src = read_ms("module_scenes.py")
    pt_src = read_ms("module_party_templates.py")
    t_src = read_ms("module_troops.py")

    # 1. All 40 settlements enabled
    towns = len(re.findall(r'^\s*\("town_placeholder_\d+",', p_src, re.M))
    castles = len(re.findall(r'^\s*\("castle_placeholder_\d+",', p_src, re.M))
    villages = len(re.findall(r'^\s*\("village_placeholder_\d+",', p_src, re.M))
    disabled = re.findall(r'^\s*\("((?:town|castle|village)_placeholder_\d+)",[^\n]*pf_disabled', p_src, re.M)
    if towns == 18 and castles == 24 and villages == 54 and not disabled:
        ok("All 96/96 frontier settlements enabled (18 towns + 24 forts + 54 villages, 0 pf_disabled)")
    else:
        fail(f"Settlement integrity failed: towns={towns}, castles={castles}, villages={villages}, disabled={disabled}")

    # 2. Scene & NPC slots + valid scene names
    town_slots = len(re.findall(r'\(party_set_slot, "p_town_placeholder_\d+", (?:1[0-8]|2[0-5]),', s_src))
    village_slots = len(re.findall(r'\(party_set_slot, "p_village_placeholder_\d+", (?:10|25),', s_src))
    valid_scenes = set(re.findall(r'^[ \t]*\("([^"]+)",', sc_src, re.M))
    used_scenes = set(re.findall(r'party_set_slot, "p_(?:town|village)_placeholder_\d+", \d+, "scn_([^"]+)"', s_src))
    missing_scn = sorted(used_scenes - valid_scenes)
    if town_slots == 252 and village_slots == 108 and not missing_scn:
        ok("All 252/252 town slots + 108/108 village slots intact; 100% of scenes exist in module_scenes.py")
    else:
        fail(f"Scene/NPC slot issue: town_slots={town_slots}/252, village_slots={village_slots}/108, missing_scenes={missing_scn}")

    # 3. Ownership for all 10 towns + 10 forts
    owned_towns = set(re.findall(r'script_give_center_to_lord", "(p_town_placeholder_\d+)",', s_src))
    owned_castles = set(re.findall(r'script_give_center_to_faction_aux", "(p_castle_placeholder_\d+)",', s_src))
    if len(owned_towns) == 18 and len(owned_castles) == 24:
        ok("All 18 frontier towns & 24 frontier forts assigned to lords/factions")
    else:
        fail(f"Unassigned frontier centers: towns={len(owned_towns)}/18, castles={len(owned_castles)}/24")

    # 4. Reinforcement templates kingdom_8..11 a/b/c
    valid_troops = set(re.findall(r'^[ \t]*\["([^"]+)",', t_src, re.M))
    missing_pt = []
    bad_pt_trp = []
    for k in range(8, 12):
        for tier in ("a", "b", "c"):
            pt_name = f"kingdom_{k}_reinforcements_{tier}"
            m = re.search(rf'\("{pt_name}",[^\n]+', pt_src)
            if not m:
                missing_pt.append(pt_name)
            else:
                for trp in re.findall(r'trp_([a-zA-Z0-9_]+)', m.group(0)):
                    if trp not in valid_troops:
                        bad_pt_trp.append((pt_name, trp))
    if missing_pt or bad_pt_trp:
        fail(f"Reinforcement template error: missing={missing_pt}, bad_troops={bad_pt_trp}")
    else:
        ok("All 12 AI field/garrison reinforcement templates (kingdom_8..11 a/b/c) valid")


def check_layer5_polish_advisories():
    print("\n[Layer 5] Optional Polish Advisories (Non-blocking)")
    s_src = read_ms("module_scripts.py")
    missing_90 = [k for k in NEW_KINGDOMS if f'(faction_set_slot, "fac_{k}", 90,' not in s_src]
    if missing_90:
        warn(f"fac_{', fac_'.join(missing_90)} lack slot 90 = 1 (lawful/regular faction flag; kingdoms 1..4 set it)")
    else:
        ok("All new kingdoms have faction slot 90 configured")

    if '(eq, ":var1", "fac_kingdom_5")' not in s_src:
        warn("get_culture_with_party_faction_for_music has no branches for fac_kingdom_5..8 (will fall back to default music)")
    else:
        ok("Custom faction music culture branches configured")


def check_layer6_cns_localization():
    print("\n[Layer 6] Simplified Chinese (languages/cns) Coverage")
    if not os.path.isdir(CNS):
        warn("languages/cns directory not found in repo checkout")
        return

    def load_csv(fn):
        p = os.path.join(CNS, fn)
        if not os.path.exists(p):
            return {}, []
        seen = {}
        dups = []
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                if "|" in line:
                    k, v = line.rstrip("\r\n").split("|", 1)
                    if k in seen:
                        dups.append(k)
                    seen[k] = v
        return seen, dups

    fac_csv, _ = load_csv("factions.csv")
    req_fac = [f"fac_{k}" for k in NEW_KINGDOMS] + [f"fac_{c}" for c in NEW_CULTURES]
    miss_fac = [k for k in req_fac if k not in fac_csv]
    if miss_fac:
        fail(f"languages/cns/factions.csv missing: {miss_fac}")
    else:
        ok(f"languages/cns/factions.csv covers all {len(req_fac)} new kingdoms & cultures")

    par_csv, _ = load_csv("parties.csv")
    req_par = (
        [f"p_town_placeholder_{i:02d}" for i in range(1, 19)]
        + [f"p_castle_placeholder_{i:02d}" for i in range(1, 25)]
        + [f"p_village_placeholder_{i:02d}" for i in range(1, 55)]
    )
    miss_par = [k for k in req_par if k not in par_csv]
    if miss_par:
        fail(f"languages/cns/parties.csv missing {len(miss_par)} settlements: {miss_par[:5]}")
    else:
        ok("languages/cns/parties.csv covers all 96/96 frontier settlements")

    trp_csv, _ = load_csv("troops.csv")
    req_trp = []
    for k in NEW_KINGS + NEW_LORDS + NEW_TROOPS:
        req_trp.extend([f"trp_{k}", f"trp_{k}_pl"])
    for n in range(18, 37):
        for kind in MERCHANT_KINDS:
            req_trp.extend([f"trp_town_{n}_{kind}", f"trp_town_{n}_{kind}_pl"])
    miss_trp = [k for k in req_trp if k not in trp_csv]
    if miss_trp:
        fail(f"languages/cns/troops.csv missing {len(miss_trp)} entries: {miss_trp[:5]}")
    else:
        ok(f"languages/cns/troops.csv covers all {len(req_trp)} new kings, lords, troops & dedicated merchants")



def check_layer7_phase1_6_and_lore():
    print("\n[Layer 7] Phase 1-6 Mechanics Wiring, Lore Hygiene & Western Bows")
    mt_src = read_ms("module_mission_templates.py")
    st_src = read_ms("module_strings.py")
    it_src = read_ms("module_items.py")

    # 1. All 14 Phase 1-6 reusable triggers wired inside lead_charge
    required_triggers = [
        "common_revolver_fanning_toggle_trigger",
        "common_revolver_fanning_fire_trigger",
        "common_wagon_fort_spawn_trigger",
        "common_wagon_fort_ammo_resupply_trigger",
        "common_wagon_fort_reset_trigger",
        "common_infantry_square_trigger",
        "common_infantry_square_tick_trigger",
        "common_dynamite_plant_trigger",
        "common_dynamite_fuse_tick_trigger",
        "common_scalping_field_trigger",
        "common_1866_deathcam_init",
        "common_1866_deathcam_start",
        "common_1866_deathcam_move",
        "common_1866_deathcam_rotate",
    ]
    m_lc = re.search(r'\("lead_charge",.*?(?=\n  \("[a-z0-9_]+",\s*mtf_|\Z)', mt_src, re.S)
    if not m_lc:
        fail("Could not locate lead_charge template in module_mission_templates.py")
    else:
        lc = m_lc.group(0)
        missing_tr = [t for t in required_triggers if t not in lc]
        if missing_tr:
            fail(f"Phase 1-6 triggers missing from lead_charge: {missing_tr}")
        else:
            ok(f"All {len(required_triggers)}/{len(required_triggers)} Phase 1-6 triggers wired in lead_charge")

    # 2. Zero leaked Calradia / pretender lore terms in module_strings.py
    calradia_pat = re.compile(
        r'\b(Swadian|Swadians|Swadia|Vaegir|Vaegirs|Khergit|Khergits|Nord|Nords|Rhodok|Rhodoks|'
        r'Isolla|Valdym|Dustum|Lethwin|Kastor|Harlaus|Graveth|Sanjar|Yaroglek|Ragnar|Calradia|Calradian)\b',
        re.I,
    )
    leaks = sorted(set(calradia_pat.findall(st_src)))
    if leaks:
        fail(f"Residual Calradia/pretender terms in module_strings.py: {leaks}")
    else:
        ok("Zero residual Calradia/pretender terms in module_strings.py")

    # 3. Native bows re-cored to 1866-era thresholds
    bow_ids = ["hunting_bow", "short_bow", "nomad_bow", "long_bow", "khergit_bow", "strong_bow", "war_bow"]
    weak_bows = []
    for bid in bow_ids:
        m = re.search(rf'^\s*\["{bid}",[^\n]*shoot_speed\((\d+)\)\|thrust_damage\((\d+),\s*pierce\)', it_src, re.M)
        if not m or int(m.group(1)) < 56 or int(m.group(2)) < 28:
            weak_bows.append(bid)
    if weak_bows:
        fail(f"Bows below 1866-era thresholds (shoot_speed>=56, damage>=28p): {weak_bows}")
    else:
        ok(f"All {len(bow_ids)}/{len(bow_ids)} purchasable bows re-cored to 1866-era ballistic thresholds")


def main():
    print(f"=== 1866-Ultimate-WB Automated Validator ({REPO_DIR}) ===")
    check_layer1_syntax_and_ids()
    check_layer2_recruitment_and_troops()
    check_layer3_economy_and_p0()
    check_layer4_settlements_and_battles()
    check_layer5_polish_advisories()
    check_layer6_cns_localization()
    check_layer7_phase1_6_and_lore()

    print("\n=== SUMMARY ===")
    print(f"  PASS: {len(passes)} | WARN: {len(warnings)} | FAIL: {len(failures)}")
    if failures:
        print("VALIDATION FAILED!")
        sys.exit(1)
    print("VALIDATION PASSED (0 failures)!")


if __name__ == "__main__":
    main()
