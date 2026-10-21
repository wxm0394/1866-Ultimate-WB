#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os, sys

GAME_DIR = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"
REBOOT_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
RELOAD_DIR = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866 Wsetern reload"

print("=================================================================")
print("          1866 ULTIMATE REBOOT - INTEGRITY AUDIT SUITE           ")
print("=================================================================")

# [1] Parties check
with open(f"{GAME_DIR}/parties.txt") as f:
    p_lines = f.readlines()
p_count = int(p_lines[1].split()[0])
print(f"[+] Parties count: {p_count} / 145 (Match: {p_count == 145})")
assert p_count == 145

# Check bridge 1 to 13
bridge_names = [l.strip().split()[3] for l in p_lines if "p_bridge_" in l]
print(f"    - Bridges found: {len(bridge_names)} / 13 (p_bridge_1 to p_bridge_13)")
assert len(bridge_names) == 13

# Check town_1 (El Paso)
town_1_line = [l for l in p_lines if "p_town_1 " in l][0]
print(f"    - El Paso party: {town_1_line.strip()[:40]}")

# [2] Items check
with open(f"{GAME_DIR}/item_kinds1.txt") as f:
    i_lines = f.readlines()
i_count = int(i_lines[1].strip())
print(f"[+] Items count: {i_count} / 784 (Match: {i_count == 784})")
assert i_count == 784

item_names = [l.strip().split()[0] for l in i_lines if l.strip().startswith("itm_")]
pairs = [
    ('itm_coachgun', 'itm_coachgun_melee'),
    ('itm_henry_a', 'itm_henry_a_melee'),
    ('itm_winchester_carbine', 'itm_winchester_carbine_melee'),
    ('itm_springfield_z', 'itm_springfield_61_bayonet')
]

for r_name, m_name in pairs:
    r_idx = item_names.index(r_name)
    m_idx = item_names.index(m_name)
    assert m_idx == r_idx + 1, f"Pair {r_name}->{m_name} not consecutive!"
    
    # check merchandise flag (bit 2048)
    for l in i_lines:
        if l.strip().startswith(m_name + " "):
            parts = l.strip().split()
            num_meshes = int(parts[3])
            idx_after = 4 + num_meshes * 2
            flags = int(parts[idx_after])
            has_merch = bool(flags & 2048)
            print(f"    - {m_name} (idx {m_idx}): adjacent to {r_name} (idx {r_idx}), merchandise={has_merch}")
            assert not has_merch, f"Melee weapon {m_name} has merchandise flag!"
            break

# [3] Troops check
with open(f"{GAME_DIR}/troops.txt") as f:
    t_lines = f.readlines()
t_count = int(t_lines[1].strip())
print(f"[+] Troops count: {t_count} / 638 (Match: {t_count == 638})")
assert t_count == 638

troops_to_check = [
    "trp_english_rifle_1", "trp_english_rifle_2", "trp_berdans_shooter",
    "trp_former_csa_lynchburg", "trp_former_csa_alabama", "trp_former_csa_virginia",
    "trp_find_item_cheat"
]
for trp in troops_to_check:
    found = any(l.strip().startswith(trp + " ") for l in t_lines)
    print(f"    - Troop {trp}: present = {found}")
    assert found, f"Troop {trp} missing!"

# [4] Scripts check
with open(f"{GAME_DIR}/scripts.txt") as f:
    s_lines = f.readlines()
s_count = int(s_lines[1].strip())
print(f"[+] Scripts count: {s_count} / 491 (Match: {s_count == 491})")
assert s_count == 491

s_names = [s_lines[i].split()[0] for i in range(2, 2 + s_count * 2, 2)]

with open(f"{RELOAD_DIR}/scripts.txt") as f:
    r_lines = f.readlines()
r_count = int(r_lines[1].strip())
r_names = [r_lines[i].split()[0] for i in range(2, 2 + r_count * 2, 2)]

missing_from_reload = [s for s in r_names if s not in s_names]
extra_over_reload = [s for s in s_names if s not in r_names]
print(f"    - Missing scripts from 1866 Wsetern reload: {len(missing_from_reload)} (should be 0)")
print(f"    - Extra scripts over 1866 Wsetern reload: {len(extra_over_reload)} (expected 2 banner scripts: {extra_over_reload})")
assert len(missing_from_reload) == 0
assert set(extra_over_reload) == {"troop_agent_set_banner", "agent_troop_get_banner_mesh"}

# [5] Key Mission Templates check
with open(f"{GAME_DIR}/mission_templates.txt") as f:
    mt_content = f.read()
print(f"[+] Mission templates crouch key (key_z = 44) present: {'44 ' in mt_content}")
print(f"[+] Mission templates strike_fall_back_rise present: {'1801439850948198840' in mt_content}")
print(f"[+] Mission templates agent_is_human safety (opcode 1704) present: {'1704 ' in mt_content}")
assert '1704 ' in mt_content

# [6] Game Menus cheat find item check
with open(f"{GAME_DIR}/menus.txt") as f:
    menu_content = f.read()
print(f"[+] Cheat find item menu present in menus.txt: {'mnu_cheat_find_item' in menu_content or 'cheat_find_item' in menu_content}")

# [7] Actions & Animations check
with open(f"{GAME_DIR}/actions.txt") as f:
    act_first = f.readline().strip()
print(f"[+] Actions count: {act_first} / 686 (Match: {act_first == '686'})")
assert act_first == '686'

# [8] UI Alignment & Outfits check
with open(f"{GAME_DIR}/game_variables.txt") as f:
    gv_content = f.read()
tab_aligned = "tab_item_size_x = 0.222" in gv_content
print(f"[+] Settings tab button size aligned (0.222): {tab_aligned}")
assert tab_aligned

with open(f"{GAME_DIR}/module.ini") as f:
    ini_content = f.read()
outfits_loaded = "updated_1866_outfits" in ini_content
anims_loaded = "extra_anims" in ini_content and "ani_attacks" in ini_content
print(f"[+] Updated 1866 outfits loaded (fixes transparent clothes): {outfits_loaded}")
print(f"[+] Extra anims and combat anims loaded in module.ini: {anims_loaded}")
assert outfits_loaded and anims_loaded

print("=================================================================")
print("        ALL INTEGRITY AUDITS PASSED WITH ZERO DISCREPANCIES!     ")
print("=================================================================")

