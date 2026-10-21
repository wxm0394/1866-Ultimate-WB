# -*- coding: utf-8 -*-
import os

target = '/home/wxm/项目/1011-1866/1866_ultimate_reboot/apply_reboot_pipeline.py'

with open(target, 'w') as f:
    f.write('''# -*- coding: utf-8 -*-
import sys, os, shutil, struct, subprocess

MS_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/ModuleSystem"
REBOOT_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
WB_DIR = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"
SRC_MASTER_MS = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_for_Warband-master/ModuleSystem"

SRC_BASE_ITEMS = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866 Wsetern reload/item_kinds1.txt"
SRC_2025_ITEMS = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Reloaded_WB/item_kinds1.txt"

sys.path.insert(0, "/home/wxm/项目/1011-1866/1866_ultimate_project")
from audit_step0 import parse_item_kinds1

print("===========================================================")
print("=== [1] Parsing Base and 2025 Items & Preparing Items   ===")
print("===========================================================")
obj_base = parse_item_kinds1(SRC_BASE_ITEMS)
obj_2025 = parse_item_kinds1(SRC_2025_ITEMS)

base_keys = set(obj_base["items"].keys())
new_item_keys = [k for k in obj_2025["items"].keys() if k not in base_keys]
print("Found %d new items in 2025 to merge." % len(new_item_keys))

def parse_raw_item(raw_lines):
    l1 = raw_lines[0].strip().split()
    item_id = l1[0][4:] if l1[0].startswith("itm_") else l1[0]
    name = l1[1].replace("_", " ")
    num_meshes = int(l1[3])
    meshes = []
    idx = 4
    for _ in range(num_meshes):
        m_name = l1[idx]
        m_flags = int(l1[idx+1])
        meshes.append((m_name, m_flags))
        idx += 2
        
    flags = int(l1[idx])
    cap = int(l1[idx+1])
    val = int(l1[idx+2])
    alt = int(l1[idx+3])
    
    weight = float(l1[idx+4])
    abundance = int(l1[idx+5])
    head = int(l1[idx+6])
    body = int(l1[idx+7])
    leg = int(l1[idx+8])
    diff = int(l1[idx+9])
    hp = int(l1[idx+10])
    spd = int(l1[idx+11])
    shoot_spd = int(l1[idx+12])
    wlen = int(l1[idx+13])
    ammo = int(l1[idx+14])
    thrust_raw = int(l1[idx+15])
    swing_raw = int(l1[idx+16])
    
    has_gun_trigger = False
    if len(raw_lines) >= 3:
        try:
            num_trig = int(raw_lines[2].strip().split()[0])
            if num_trig > 0 and len(raw_lines) > 3 and "-51.000000" in raw_lines[3]:
                has_gun_trigger = True
        except:
            pass
            
    return {
        "id": item_id, "name": name, "meshes": meshes,
        "flags": flags, "cap": cap, "val": val, "alt": alt,
        "weight": weight, "abundance": abundance, "head": head, "body": body, "leg": leg,
        "diff": diff, "hp": hp, "spd": spd, "shoot_spd": shoot_spd, "wlen": wlen, "ammo": ammo,
        "thrust_raw": thrust_raw, "swing_raw": swing_raw, "has_gun_trigger": has_gun_trigger
    }

parsed_new_items = []
for k in new_item_keys:
    parsed_new_items.append(parse_raw_item(obj_2025["items"][k]["raw_lines"]))

# -------------------------------------------------------------
# Module Items Patching
# -------------------------------------------------------------
print("--- [2] Patching module_items.py (Dual-Weapons & Hat Hair Fix) ---")
p_items = os.path.join(MS_DIR, "module_items.py")
shutil.copyfile(os.path.join(SRC_MASTER_MS, "module_items.py"), p_items)
content_items = open(p_items).read()

# 1. Colt navy inventory centering
content_items = content_items.replace(
    '[("coltnavy_double", 0),("holster", ixmesh_carry)]',
    '[("coltnavy_double", 0),("holster", ixmesh_carry),("coltnavy", ixmesh_inventory)]'
)

# 2. Coach gun: add itp_next_item_as_melee, insert coachgun_melee right after
coachgun_search = '  ["coachgun","Coach_Gun", [("coachgun", 0),("coachgun_inv", ixmesh_inventory)], itp_type_crossbow|itp_merchandise|itp_two_handed|itp_primary|itp_bonus_against_shield,'
coachgun_replace = '  ["coachgun","Coach_Gun", [("coachgun", 0),("coachgun_inv", ixmesh_inventory)], itp_type_crossbow|itp_merchandise|itp_two_handed|itp_primary|itp_bonus_against_shield|itp_next_item_as_melee,'
assert coachgun_search in content_items, "coachgun header not matched"
content_items = content_items.replace(coachgun_search, coachgun_replace)

c_idx = content_items.find('["coachgun","Coach_Gun"')
c_end = content_items.find("   ]],", c_idx) + len("   ]],")
coachgun_melee = """
  ["coachgun_melee", "Coach Gun (Gunstock)", [("coachgun", 0)], 
   itp_type_polearm|itp_two_handed|itp_primary|itp_wooden_parry|itp_can_knock_down|itp_offset_musket|itp_no_blur|itp_cant_use_on_horseback, 
   itc_parry_polearm|itcf_overswing_twohanded|itcf_slashright_twohanded|itcf_slashleft_twohanded|itcf_carry_spear, 2925, weight(3)|abundance(0)|difficulty(0)|spd_rtng(95)|weapon_length(80)|swing_damage(22, blunt)|thrust_damage(14, blunt), imodbits_none, []],"""
content_items = content_items[:c_end] + coachgun_melee + content_items[c_end:]

# 3. Henry A: add itp_next_item_as_melee, insert henry_a_melee right after
henry_search = '  ["henry_a","Henry_Repeating_Rifle", [("henry_a", 0),("henry_a_inv", ixmesh_inventory)], itp_type_crossbow|itp_merchandise|itp_two_handed|itp_primary|itp_bonus_against_shield,'
henry_replace = '  ["henry_a","Henry_Repeating_Rifle", [("henry_a", 0),("henry_a_inv", ixmesh_inventory)], itp_type_crossbow|itp_merchandise|itp_two_handed|itp_primary|itp_bonus_against_shield|itp_next_item_as_melee,'
assert henry_search in content_items, "henry header not matched"
content_items = content_items.replace(henry_search, henry_replace)

h_idx = content_items.find('["henry_a","Henry_Repeating_Rifle"')
h_end = content_items.find("   ]],", h_idx) + len("   ]],")
henry_melee = """
  ["henry_a_melee", "Henry Rifle (Gunstock)", [("henry_a", 0)], 
   itp_type_polearm|itp_two_handed|itp_primary|itp_wooden_parry|itp_can_knock_down|itp_offset_musket|itp_no_blur|itp_cant_use_on_horseback, 
   itc_parry_polearm|itcf_overswing_twohanded|itcf_slashright_twohanded|itcf_slashleft_twohanded|itcf_carry_spear, 5080, weight(4)|abundance(0)|difficulty(0)|spd_rtng(90)|weapon_length(100)|swing_damage(23, blunt)|thrust_damage(15, blunt), imodbits_none, []],"""
content_items = content_items[:h_end] + henry_melee + content_items[h_end:]

# 4. Winchester Carbine: add itp_next_item_as_melee, insert winchester_carbine_melee right after
winch_search = '  ["winchester_carbine","Winchester_Carbine", [("winchester_carbine", 0),("winchester_carbine_inv", ixmesh_inventory)], itp_type_crossbow|itp_merchandise|itp_two_handed|itp_primary|itp_bonus_against_shield,'
winch_replace = '  ["winchester_carbine","Winchester_Carbine", [("winchester_carbine", 0),("winchester_carbine_inv", ixmesh_inventory)], itp_type_crossbow|itp_merchandise|itp_two_handed|itp_primary|itp_bonus_against_shield|itp_next_item_as_melee,'
assert winch_search in content_items, "winchester header not matched"
content_items = content_items.replace(winch_search, winch_replace)

w_idx = content_items.find('["winchester_carbine","Winchester_Carbine"')
w_end = content_items.find("   ]],", w_idx) + len("   ]],")
winch_melee = """
  ["winchester_carbine_melee", "Winchester Carbine (Gunstock)", [("winchester_carbine", 0)], 
   itp_type_polearm|itp_two_handed|itp_primary|itp_wooden_parry|itp_can_knock_down|itp_offset_musket|itp_no_blur|itp_cant_use_on_horseback, 
   itc_parry_polearm|itcf_overswing_twohanded|itcf_slashright_twohanded|itcf_slashleft_twohanded|itcf_carry_spear, 5650, weight(4)|abundance(0)|difficulty(0)|spd_rtng(92)|weapon_length(95)|swing_damage(24, blunt)|thrust_damage(16, blunt), imodbits_none, []],"""
content_items = content_items[:w_end] + winch_melee + content_items[w_end:]

# 5. Springfield bayonet pairing
spring_search = '  ["springfield_z","Springfield_M1861", [("springfield_61", 0),("springfield_61_inv", ixmesh_inventory)], itp_type_crossbow|itp_merchandise|itp_cant_reload_on_horseback|itp_two_handed|itp_primary|itp_bonus_against_shield,'
spring_replace = '  ["springfield_z","Springfield M1861 (Bayonet Mounted)", [("springfield_61_bayonet", 0),("springfield_61_inv", ixmesh_inventory)], itp_type_crossbow|itp_merchandise|itp_cant_reload_on_horseback|itp_two_handed|itp_primary|itp_bonus_against_shield|itp_next_item_as_melee,'
assert spring_search in content_items, "springfield_z header not matched"
content_items = content_items.replace(spring_search, spring_replace)

bayonet_search = '  ["springfield_61_bayonet","Springfield_Bayonet", [("springfield_61_bayonet", 0)], itp_type_polearm|itp_two_handed|itp_primary, itc_poleaxe,400, weight(5)|abundance(100)|hit_points(20480)|spd_rtng(72)|weapon_length(154)|thrust_damage(25, pierce)|swing_damage(20, blunt), imodbit_cracked|imodbit_bent, []],'
bayonet_replace = '  ["springfield_61_bayonet","Springfield Bayonet (Melee)", [("springfield_61_bayonet", 0)], itp_type_polearm|itp_two_handed|itp_primary|itp_no_blur, itc_parry_polearm|itcf_overswing_spear|itcf_thrust_musket,400, weight(5)|abundance(0)|hit_points(20480)|spd_rtng(72)|weapon_length(154)|thrust_damage(30, pierce)|swing_damage(20, blunt), imodbit_cracked|imodbit_bent, []],'
assert bayonet_search in content_items, "springfield_61_bayonet not matched"
content_items = content_items.replace(bayonet_search, bayonet_replace)

# 6. Cowboy hat / Sombrero hair clipping fix
# Strip |itp_doesnt_cover_hair and |itp_covers_legs from all actual hats so engine hides hair mesh under hat
keep_hair_items = ["hat_cigarette_only", "hat_straw_only", "horns", "feather_a", "feather_b"]
hat_lines_patched = 0
new_item_lines = []
for line in content_items.splitlines():
    if "itp_type_head_armor" in line and "itp_doesnt_cover_hair" in line:
        is_keep = any(('["' + k + '"') in line for k in keep_hair_items)
        if not is_keep:
            line = line.replace("|itp_doesnt_cover_hair", "").replace("|itp_covers_legs", "")
            hat_lines_patched += 1
    new_item_lines.append(line)
content_items = "\\n".join(new_item_lines)
print("Patched %d hat items to prevent hair clipping." % hat_lines_patched)

# Append 165 new items at end
items_block = ["\\n  # ---------------------------------------------------------",
               "  # Merged 165 Superset Items from Reloaded 2025 & Few 2021",
               "  # ---------------------------------------------------------"]

for item in parsed_new_items:
    meshes_repr = repr(item["meshes"])
    stats_repr = ("weight(%.2f)|abundance(%d)|head_armor(%d)|body_armor(%d)|leg_armor(%d)|difficulty(%d)|hit_points(%d)|spd_rtng(%d)|shoot_speed(%d)|weapon_length(%d)|max_ammo(%d)|(%d << iwf_thrust_damage_bits)|(%d << iwf_swing_damage_bits)" % 
        (item["weight"], item["abundance"], item["head"], item["body"], item["leg"], item["diff"], item["hp"], item["spd"], item["shoot_spd"], item["wlen"], item["ammo"], item["thrust_raw"], item["swing_raw"]))
    
    if item["has_gun_trigger"]:
        trig_str = """[
    (ti_on_weapon_attack, [
      (play_sound, "snd_revolver_shot_033"),
      (position_move_x, pos1, 18),
      (position_move_y, pos1, 34),
      (particle_system_burst, "psys_pistol_smoke", pos1, 7),
      (particle_system_burst, "psys_muzzle_flash", pos1, 1),
      (call_script, "script_emit_bullet", 1, 160),
    ]),
   ]"""
    else:
        trig_str = "[]"
        
    line = '  ["%s", "%s", %s, %d, %d, %d, %s, %d, %s],' % (
        item["id"], item["name"], meshes_repr, item["flags"], item["cap"], item["val"], stats_repr, item["alt"], trig_str
    )
    items_block.append(line)

items_block.append('  ["items_end", "Items End", [("nothing", 0)], itp_type_hand_armor, 0, 0, 0, 0, []],')

new_items_code = "\\n".join(items_block)
idx_end = content_items.rfind("]")
content_items = content_items[:idx_end] + new_items_code + "\\n" + content_items[idx_end:]
open(p_items, "w").write(content_items)
print("Updated module_items.py successfully.")

# -------------------------------------------------------------
# Module Troops Patching
# -------------------------------------------------------------
print("--- [3] Appending 6 Troops + find_item_cheat to module_troops.py ---")
p_troops = os.path.join(MS_DIR, "module_troops.py")
shutil.copyfile(os.path.join(SRC_MASTER_MS, "module_troops.py"), p_troops)
content_troops = open(p_troops).read()

troops_code = """
  # ---------------------------------------------------------
  # Cheat Merchant Troop for Find an Item Menu
  # ---------------------------------------------------------
  ["find_item_cheat", "Find Item Cheat", "Find Item Cheat", tf_hero|tf_is_merchant, 0, 0, fac_commoners, [], strength(7)|agility(5)|intellect(4)|charisma(4)|level(5), wp(10), 0, 0],

  # ---------------------------------------------------------
  # 6 New Regular Military Troops from Reloaded 2025
  # ---------------------------------------------------------
  ["english_rifle_1", "Royal Rgmt. of Toronto Private", "Royal Rgmt. of Toronto Privates", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_ranged, 0, 0, fac_kingdom_1,
   [itm_steel_toed_boots, itm_leather_gloves, itm_enfield_3band, itm_cartridges_bolts, itm_rifleman_knife, itm_canadian_shako_1, itm_english_army_uniform_1],
   str_8|agi_5|int_4|cha_4|level(19), wp(120), knows_ironflesh_3|knows_power_strike_2|knows_athletics_3, 0],

  ["english_rifle_2", "Royal Rgmt. of Toronto Lance Corporal", "Royal Rgmt. of Toronto Lance Corporal", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_ranged, 0, 0, fac_kingdom_1,
   [itm_steel_toed_boots, itm_leather_gloves, itm_cartridges_bolts, itm_rifleman_knife, itm_enfield_3band, itm_english_army_uniform_1, itm_canadian_shako_1],
   str_8|agi_5|int_4|cha_4|level(24), wp(150), knows_ironflesh_4|knows_power_strike_3|knows_athletics_4, 0],

  ["berdans_shooter", "Berdan's Sharpshooter", "Berdan's Sharpshooter", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_ranged, 0, 0, fac_kingdom_1,
   [itm_steel_toed_boots, itm_leather_gloves, itm_sharps_rifle, itm_bowie, itm_cartridges_bolts_0, itm_berdans_cap, itm_berdans_uniform_dragoon],
   str_8|agi_5|int_4|cha_4|level(24), wp(180), knows_ironflesh_4|knows_power_strike_3|knows_athletics_5, 0],

  ["former_csa_lynchburg", "Lynchburg Rifles Private", "Lynchburg Rifles Private", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_ranged, 0, 0, fac_kingdom_2,
   [itm_steel_toed_boots, itm_cartridges_bolts, itm_rifleman_knife, itm_csa_lynchburg_rifles_uniform, itm_forage_hat, itm_mississippi_rifle, itm_forage_hat2],
   str_7|agi_5|int_4|cha_4|level(15), wp(110), knows_ironflesh_3|knows_power_strike_2|knows_athletics_3, 0],

  ["former_csa_alabama", "Alabama Ranged Cavalry", "Alabama Ranged Cavalry", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_ranged|tf_guarantee_horse, 0, 0, fac_kingdom_2,
   [itm_steel_toed_boots, itm_csa_hat_b, itm_leather_gloves, itm_quarter_brown, itm_mustang_brown, itm_csa_alabama_dragoon_uniform, itm_joslyn, itm_cartridges_bolts],
   str_7|agi_5|int_4|cha_4|level(15), wp(120), knows_riding_4|knows_horse_archery_3|knows_ironflesh_3, 0],

  ["former_csa_virginia", "Virginia Cavalry Private", "Virginia Cavalry Privates", tf_guarantee_boots|tf_guarantee_armor|tf_guarantee_horse, 0, 0, fac_kingdom_2,
   [itm_steel_toed_boots, itm_leather_gloves, itm_m1862_sabre, itm_quarter_bay, itm_mustang_black_1, itm_csa_virginia_cavalry_uniform, itm_bowler, itm_hat_brown],
   str_7|agi_5|int_4|cha_4|level(15), wp(120), knows_riding_4|knows_power_strike_3|knows_ironflesh_3, 0],
"""

idx_first_upgrade = content_troops.find("upgrade")
idx_bracket = content_troops.rfind("]", 0, idx_first_upgrade)
content_troops = content_troops[:idx_bracket] + troops_code + "\\n" + content_troops[idx_bracket:]

upgrades_code = """
upgrade(troops, "english_rifle_1", "english_rifle_2")
upgrade(troops, "former_csa_sergeant", "former_csa_lynchburg")
upgrade2(troops, "former_csa_scout", "former_csa_alabama", "former_csa_virginia")
"""
content_troops += "\\n" + upgrades_code + "\\n"
open(p_troops, "w").write(content_troops)
print("Updated module_troops.py successfully.")

# -------------------------------------------------------------
# Module Mission Templates Patching
# -------------------------------------------------------------
print("--- [4] Appending Tactical Crouch, Knockdown & Fixing Robbery Trigger ---")
p_mt = os.path.join(MS_DIR, "module_mission_templates.py")
shutil.copyfile(os.path.join(SRC_MASTER_MS, "module_mission_templates.py"), p_mt)
content_mt = open(p_mt).read()

triggers_def = """
# ---------------------------------------------------------
# 1860s Tactical Crouch Trigger (Press Z to Crouch/Stand)
# ---------------------------------------------------------
common_crouch_trigger = (
    0, 0, 0,
    [
      (key_clicked, key_z),
    ],
    [
      (get_player_agent_no, ":player"),
      (gt, ":player", -1),
      (agent_is_alive, ":player"),
      (agent_get_horse, ":horse", ":player"),
      (eq, ":horse", -1),
      (agent_get_slot, ":is_crouched", ":player", 95),
      (try_begin),
        (eq, ":is_crouched", 0),
        (agent_set_slot, ":player", 95, 1),
        (agent_set_stand_animation, ":player", "anim_stand_to_crouch"),
        (agent_set_walk_forward_animation, ":player", "anim_walk_forward_crouch"),
        (agent_set_animation, ":player", "anim_stand_to_crouch"),
        (display_message, "@[Tactical] Crouching..."),
      (else_try),
        (agent_set_slot, ":player", 95, 0),
        (agent_set_stand_animation, ":player", "anim_stand_man"),
        (agent_set_walk_forward_animation, ":player", "anim_run_forward"),
        (agent_set_animation, ":player", "anim_crouch_to_stand"),
        (display_message, "@[Tactical] Standing..."),
      (try_end),
    ])

# ---------------------------------------------------------
# 1860s Horse Charge Knockdown Trigger
# ---------------------------------------------------------
common_horse_knockdown_trigger = (
    ti_on_agent_hit, 0, 0, [],
    [
      (store_trigger_param_1, ":victim"),
      (store_trigger_param_2, ":attacker"),
      (store_trigger_param_3, ":damage"),
      (gt, ":attacker", -1),
      (agent_is_alive, ":attacker"),
      (agent_get_horse, ":horse", ":attacker"),
      (neq, ":horse", -1),
      (agent_is_human, ":victim"),
      (agent_get_horse, ":victim_horse", ":victim"),
      (eq, ":victim_horse", -1),
      (gt, ":damage", 8),
      (agent_set_animation, ":victim", "anim_strike_fall_back_rise"),
    ])
"""

idx_init = content_mt.find("common_battle_init_banner = (")
idx_end_init = content_mt.find("])", idx_init) + 2
content_mt = content_mt[:idx_end_init] + "\\n" + triggers_def + "\\n" + content_mt[idx_end_init:]
content_mt = content_mt.replace("common_battle_init_banner,", "common_battle_init_banner,\\n    common_crouch_trigger,\\n    common_horse_knockdown_trigger,")

# Fix town center robbery threat logic (prevent unarmed player from triggering robbery / stick_em_up panic)
robbery_search = """      (agent_get_wielded_item, ":var1", ":var0", 0),
      (assign, ":var2", 1),
      (this_or_next|is_between, ":var1", "itm_javelin", "itm_torch"),
      (assign, ":var2", 0),"""

robbery_replace = """      (agent_get_wielded_item, ":var1", ":var0", 0),
      (assign, ":var2", 0),
      (try_begin),
        (gt, ":var1", -1),
        (item_get_type, ":var21", ":var1"),
        (is_between, ":var21", itp_type_one_handed_wpn, itp_type_goods),
        (assign, ":var2", 1),
      (try_end),"""
assert robbery_search in content_mt, "robbery threat trigger not found in module_mission_templates"
content_mt = content_mt.replace(robbery_search, robbery_replace)

contagion_search = """          (try_for_agents, ":var19"),
            (eq, ":var18", 0),
            (neg|this_or_next|agent_is_alive, ":var19"),
            (agent_slot_eq, ":var19", 22, 1),
            (neq, ":var3", ":var19"),"""

contagion_replace = """          (try_for_agents, ":var19"),
            (eq, ":var18", 0),
            (agent_is_alive, ":var19"),
            (agent_slot_eq, ":var19", 22, 1),
            (neq, ":var3", ":var19"),"""
assert contagion_search in content_mt, "contagion_search not found in module_mission_templates"
content_mt = content_mt.replace(contagion_search, contagion_replace)

open(p_mt, "w").write(content_mt)
print("Updated module_mission_templates.py successfully.")

# -------------------------------------------------------------
# Module Game Menus Patching
# -------------------------------------------------------------
print("--- [5] Adding Find an Item cheat & Fixing Opcode 21 in module_game_menus.py ---")
p_menus = os.path.join(MS_DIR, "module_game_menus.py")
shutil.copyfile(os.path.join(SRC_MASTER_MS, "module_game_menus.py"), p_menus)
content_menus = open(p_menus).read()

# Fix opcode 21 missing parameter bug in camp_action_1
bad_call = '(call_script, "script_setup_random_scene"),'
good_call = '(call_script, "script_setup_random_scene", 0),'
assert bad_call in content_menus, "bad setup_random_scene call not found"
content_menus = content_menus.replace(bad_call, good_call)

cheat_find_item_menu = """
  ("cheat_find_item", 0,
   "{!}Current item range: {reg5} to {reg6}",
   "none",
   [
     (assign, reg5, "$cheat_find_item_range_begin"),
     (store_add, reg6, "$cheat_find_item_range_begin", 96),
     (val_min, reg6, "itm_items_end"),
     (val_sub, reg6, 1),
   ],
   [
     ("cheat_find_item_next_range", [], "{!}Move to next item range.",
      [
        (val_add, "$cheat_find_item_range_begin", 96),
        (try_begin),
          (ge, "$cheat_find_item_range_begin", "itm_items_end"),
          (assign, "$cheat_find_item_range_begin", 0),
        (try_end),
        (jump_to_menu, "mnu_cheat_find_item"),
      ]
      ),

     ("cheat_find_item_choose_this", [], "{!}Choose from this range.",
      [
        (troop_clear_inventory, "trp_find_item_cheat"),
        (store_add, ":max_item", "$cheat_find_item_range_begin", 96),
        (val_min, ":max_item", "itm_items_end"),
        (store_sub, ":num_items_to_add", ":max_item", "$cheat_find_item_range_begin"),
        (try_for_range, ":i_slot", 0, ":num_items_to_add"),
          (store_add, ":item_id", "$cheat_find_item_range_begin", ":i_slot"),
          (troop_add_items, "trp_find_item_cheat", ":item_id", 1),
        (try_end),
        (change_screen_trade, "trp_find_item_cheat"),
      ]
      ),

     ("camp_action_4", [], "{!}Back to camp menu.",
      [
        (jump_to_menu, "mnu_camp"),
      ]
      ),
   ]
  ),
"""

camp_cheat_target = """      ("camp_cheat",
      [
        (eq, "$cheat_mode", 1),
      ],
      "CHEAT_MENU!",
      [
        (jump_to_menu, "mnu_camp_cheat"),
      ]
      ),"""

camp_cheat_replace = """      ("camp_cheat",
      [
        (eq, "$cheat_mode", 1),
      ],
      "CHEAT_MENU!",
      [
        (jump_to_menu, "mnu_camp_cheat"),
      ]
      ),

      ("camp_find_item_direct",
      [
        (eq, "$cheat_mode", 1),
      ],
      "CHEAT:_Find_an_item...",
      [
        (jump_to_menu, "mnu_cheat_find_item"),
      ]
      ),"""
assert camp_cheat_target in content_menus, "camp_cheat_target not found"
content_menus = content_menus.replace(camp_cheat_target, camp_cheat_replace)

camp_cheat_1_target = """      ("camp_cheat_1",
      [],
      "Increase_player_renown.","""

camp_cheat_1_replace = """      ("camp_cheat_find_item",
      [],
      "Find_an_item...",
      [
        (jump_to_menu, "mnu_cheat_find_item"),
      ]
      ),

      ("camp_cheat_1",
      [],
      "Increase_player_renown.","""
assert camp_cheat_1_target in content_menus, "camp_cheat_1_target not found"
content_menus = content_menus.replace(camp_cheat_1_target, camp_cheat_1_replace)

idx_m_end = content_menus.rfind("]")
content_menus = content_menus[:idx_m_end] + cheat_find_item_menu + "\\n" + content_menus[idx_m_end:]
open(p_menus, "w").write(content_menus)
print("Updated module_game_menus.py successfully.")

# -------------------------------------------------------------
# Module Meshes Patching
# -------------------------------------------------------------
print("--- [5.5] Patching module_meshes.py ---")
p_meshes = os.path.join(MS_DIR, "module_meshes.py")
shutil.copyfile(os.path.join(SRC_MASTER_MS, "module_meshes.py"), p_meshes)
content_meshes = open(p_meshes).read()
meshes_extra = """
  ("status_ammo_ready", 0, "status_ammo_ready", 0, 0, 0, 0, 0, 0, 1, 1, 1),
  ("main_menu_background", 0, "main_menu_nord", 0, 0, 0, 0, 0, 0, 1, 1, 1),
  ("loading_background", 0, "load_screen_2", 0, 0, 0, 0, 0, 0, 1, 1, 1),
"""
idx_mesh_end = content_meshes.rfind("]")
content_meshes = content_meshes[:idx_mesh_end] + meshes_extra + "\\n" + content_meshes[idx_mesh_end:]
open(p_meshes, "w").write(content_meshes)
print("Updated module_meshes.py successfully.")

# -------------------------------------------------------------
# Module Animations Patching (Gunslinger Pistol & Surrender Fix)
# -------------------------------------------------------------
print("--- [5.6] Patching module_animations.py (Gunslinger Pistol & Hands-Up Surrender) ---")
p_anim = os.path.join(MS_DIR, "module_animations.py")
shutil.copyfile(os.path.join(SRC_MASTER_MS, "module_animations.py"), p_anim)
content_anim = open(p_anim).read()

# 1. Update stand_single to Gunslinger pistol idle stance
old_stand_single = """ ["stand_single", 0, amf_client_prediction,
   [9.0, "sword_loop01", 0, 200, arf_use_stand_progress|arf_cyclic, 0, (0, 0, 0), 0.25],
 ],"""
new_stand_single = """ ["stand_single", 0, amf_client_prediction,
   [4.0, "new_pistol_stand", 22500, 22600, arf_use_stand_progress|arf_cyclic, 0, (0, 0, 0), 0.25],
 ],"""
assert old_stand_single in content_anim, "old_stand_single not found"
content_anim = content_anim.replace(old_stand_single, new_stand_single)

# 2. STRICTLY Pistol animations: Gunslinger draw, aim, shoot and reload (DO NOT touch rifles/carbines!)
old_pistols = """ ["ready_pistol", acf_rot_vertical_sword|acf_anim_length(100), amf_priority_attack|amf_use_weapon_speed|amf_keep|amf_client_owner_prediction|amf_rider_rot_pistol,
   [0.3, "anim_human", combat+2500, combat+2515, arf_blend_in_8],
 ],
 ["release_pistol", acf_rot_vertical_sword|acf_anim_length(100), amf_priority_attack|amf_use_weapon_speed|amf_play|amf_client_owner_prediction|amf_rider_rot_pistol,
   [0.3, "anim_human", combat+2520, combat+2527, arf_blend_in_1],
 ],
 ["reload_pistol", 0, amf_priority_reload|amf_use_weapon_speed|amf_play,
   [2.0, "anim_human", combat+2650, combat+2860, arf_blend_in_8],
 ],"""

new_pistols = """ ["ready_pistol", acf_rot_vertical_sword|acf_anim_length(100), amf_priority_attack|amf_use_weapon_speed|amf_keep|amf_client_owner_prediction|amf_rider_rot_pistol,
   [0.3, "aim_sky_pistol", 14, 14, arf_blend_in_8],
 ],
 ["release_pistol", acf_rot_vertical_sword|acf_anim_length(100), amf_priority_attack|amf_use_weapon_speed|amf_play|amf_client_owner_prediction|amf_rider_rot_pistol,
   [2.8, "yeet_gunslinger", 0, 160, arf_blend_in_1],
 ],
 ["reload_pistol", 0, amf_priority_reload|amf_use_weapon_speed|amf_play,
   [2.9, "reload_pistol", 0, 43, arf_blend_in_8],
 ],"""
assert old_pistols in content_anim, "old_pistols not found in module_animations"
content_anim = content_anim.replace(old_pistols, new_pistols)

# 3. Append 16 Functional Animations (Chair sitting, drunkard sitting, brawling)
with open("/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866 Wsetern reload/actions.txt") as f:
    act_lines = f.readlines()

action_idx = 0
parsed_anims = []
i_act = 1
while i_act < len(act_lines):
    l = act_lines[i_act]
    if l.startswith(" ") and not l.startswith("  "):
        parts = l.strip().split()
        name = parts[0]
        f1 = int(parts[1])
        f2 = int(parts[2])
        num_sub = int(parts[3])
        subs = []
        for _ in range(num_sub):
            i_act += 1
            sparts = act_lines[i_act].strip().split()
            dur = float(sparts[0])
            res = sparts[1]
            sf = int(sparts[2])
            ef = int(sparts[3])
            fl = int(sparts[4])
            cs = int(sparts[5])
            dx = float(sparts[6])
            dy = float(sparts[7])
            dz = float(sparts[8])
            bl = float(sparts[9])
            subs.append([dur, res, sf, ef, fl, cs, (dx, dy, dz), bl])
        if action_idx >= 670:
            if name in ["stick_em_up", "surrender", "surrender_loop"]:
                # Map to clean Warband Native hands-up surrender (37120) to eliminate T-pose and Kamehameha!
                subs = [[5.0, "anim_human", 37120, 37120, 268435460, 0, (0.0, 0.0, 0.0), 0.0]]
            parsed_anims.append((name, f1, f2, subs))
        action_idx += 1
    i_act += 1

anim_code_lines = ["\\n  # ---------------------------------------------------------",
                   "  # Restored 16 Functional Animations (Chairs, Surrender, Brawling)",
                   "  # ---------------------------------------------------------"]
for name, f1, f2, subs in parsed_anims:
    anim_code_lines.append(' ["%s", %d, %d,' % (name, f1, f2))
    for s in subs:
        anim_code_lines.append('  [%f, "%s", %d, %d, %d, %d, %s, %f],' % (
            s[0], s[1], s[2], s[3], s[4], s[5], repr(s[6]), s[7]
        ))
    anim_code_lines.append(' ],')

anim_code = "\\n".join(anim_code_lines) + "\\n"
target_stub = ' ["unused_horse_anim_100", 0, 0, [1.0, "anim_horse", 0, 1, 0]],'
idx_stub = content_anim.find(target_stub)
assert idx_stub != -1, "animation target_stub not found"
end_stub = idx_stub + len(target_stub)
content_anim = content_anim[:end_stub] + "\\n" + anim_code + content_anim[end_stub:]
open(p_anim, "w").write(content_anim)
print("Updated module_animations.py with Gunslinger pistol + surrender + 16 functional actions.")

# -------------------------------------------------------------
# Module Parties Patching
# -------------------------------------------------------------
print("--- [6] Injecting 13 Bridges into module_parties.py ---")
p_parties = os.path.join(MS_DIR, "module_parties.py")
shutil.copyfile(os.path.join(SRC_MASTER_MS, "module_parties.py"), p_parties)
content_parties = open(p_parties).read()

bridges_code = """
  ("bridge_1", "{!}1", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (79.89, -57.83), [], 23.0),
  ("bridge_2", "{!}2", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (67.21, -40.48), [], 24.0),
  ("bridge_3", "{!}3", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (39.50, -1.00), [], 14.0),
  ("bridge_4", "{!}4", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (38.30, 2.00), [], 15.0),
  ("bridge_5", "{!}5", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (56.17, -25.16), [], 222.0),
  ("bridge_6", "{!}6", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (26.14, 43.96), [], 336.0),
  ("bridge_7", "{!}7", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (18.83, 72.92), [], 276.0),
  ("bridge_8", "{!}8", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (21.29, 72.59), [], 90.0),
  ("bridge_9", "{!}9", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (54.90, 84.00), [], 124.0),
  ("bridge_10", "{!}10", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (-51.50, 77.70), [], 336.0),
  ("bridge_11", "{!}11", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (-52.20, 75.30), [], 342.0),
  ("bridge_12", "{!}12", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (-138.25, 94.60), [], 359.7),
  ("bridge_13", "{!}13", icon_bridge_b|pf_is_static|pf_always_visible|pf_no_label, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (-63.80, -41.77), [], 43.0),
"""
z_target = '("zendar", "Zendar", icon_town|pf_village|pf_disabled, no_menu, pt_none, fac_neutral, 0, ai_bhvr_hold, 0, (16.07, 58.55), []),'
assert z_target in content_parties, "zendar not found in module_parties.py"
content_parties = content_parties.replace(z_target, z_target + "\\n" + bridges_code)
open(p_parties, "w").write(content_parties)
print("Updated module_parties.py successfully.")

# -------------------------------------------------------------
# Module Scripts Patching (Tavern Sitting & 47 Missing Scripts)
# -------------------------------------------------------------
print("--- [7] Patching module_scripts.py (Saloon Sitting & 47 Missing Scripts) ---")
p_proc_ops = os.path.join(MS_DIR, "process_operations.py")
content_po = open(p_proc_ops).read()
old_check = 'or ((opcode == call_script) and (statement[1].startswith("cf_", 7))))'
new_check = 'or ((opcode == call_script) and (type(statement[1]) == types.StringType and statement[1].startswith("cf_", 7))))'
if old_check in content_po:
    content_po = content_po.replace(old_check, new_check)
    open(p_proc_ops, "w").write(content_po)

p_scripts = os.path.join(MS_DIR, "module_scripts.py")
shutil.copyfile(os.path.join(SRC_MASTER_MS, "module_scripts.py"), p_scripts)
content_scripts = open(p_scripts).read()

# Expand Saloon Sitting in init_saloon_walker_agents and tick_saloon_walkers
saloon_chair_list = [
    "spr_woodchair", "spr_tavern_chair_a", "spr_tavern_chair_b",
    "spr_chair_trunk_a", "spr_chair_trunk_b", "spr_chair_trunk_c", "spr_chair_trestle"
]

init_chair_search_block = """        (agent_get_position, pos2, ":var0"),
        (assign, ":var8", 0),
"""
for ch_prop in saloon_chair_list:
    init_chair_search_block += """        (try_begin),
          (eq, ":var8", 0),
          (scene_prop_get_num_instances, ":var7", "%s"),
          (try_for_range, ":var9", 0, ":var7"),
            (eq, ":var8", 0),
            (scene_prop_get_instance, ":var10", "%s", ":var9"),
            (prop_instance_get_position, pos3, ":var10"),
            (get_distance_between_positions, ":var5", pos3, pos2),
            (lt, ":var5", 150),
            (assign, ":var8", 1),
            (try_for_agents, ":var11"),
              (neq, ":var11", ":var0"),
              (agent_get_position, pos4, ":var11"),
              (get_distance_between_positions, ":var5", pos3, pos4),
              (lt, ":var5", 100),
              (assign, ":var8", 0),
            (try_end),
            (eq, ":var8", 1),
            (copy_position, pos5, pos3),
          (try_end),
        (try_end),
""" % (ch_prop, ch_prop)

init_chair_search_block += """        (eq, ":var8", 1),
        (agent_set_position, ":var0", pos5),
        (try_begin),
          (eq, ":var2", "trp_saloon_walker_2"),
          (agent_set_stand_animation, ":var0", "anim_sit_drunkard"),
        (else_try),
          (agent_set_stand_animation, ":var0", "anim_sit"),
        (try_end),"""

orig_init_block = """        (agent_get_position, pos2, ":var0"),
        (scene_prop_get_num_instances, ":var7", "spr_barstool_no_col"),
        (assign, ":var8", 0),
        (try_for_range, ":var9", 0, ":var7"),
          (eq, ":var8", 0),
          (scene_prop_get_instance, ":var10", "spr_barstool_no_col", ":var9"),
          (prop_instance_get_position, pos3, ":var10"),
          (get_distance_between_positions, ":var5", pos3, pos2),
          (lt, ":var5", 100),
          (assign, ":var8", 1),
        (try_end),
        (try_for_agents, ":var11"),
          (neq, ":var11", ":var0"),
          (agent_get_position, pos4, ":var11"),
          (get_distance_between_positions, ":var5", pos3, pos4),
          (lt, ":var5", 100),
          (assign, ":var8", 0),
        (try_end),
        (eq, ":var8", 1),
        (agent_set_position, ":var0", pos3),
        (try_begin),
          (eq, ":var2", "trp_saloon_walker_2"),
          (agent_set_stand_animation, ":var0", "anim_sit_drunkard"),
        (else_try),
          (agent_set_stand_animation, ":var0", "anim_sit"),
        (try_end),"""
assert orig_init_block in content_scripts, "orig_init_block not found"
content_scripts = content_scripts.replace(orig_init_block, init_chair_search_block)

tick_chair_search_block = """        (agent_get_position, pos2, ":var0"),
        (entry_point_get_position, pos4, ":var3"),
        (gt, ":var3", 0),
        (agent_set_scripted_destination, ":var0", pos4, 0),
        (assign, ":var6", 999999),
"""
for ch_prop in saloon_chair_list:
    tick_chair_search_block += """        (scene_prop_get_num_instances, ":var5", "%s"),
        (try_for_range, ":var7", 0, ":var5"),
          (scene_prop_get_instance, ":var8", "%s", ":var7"),
          (prop_instance_get_position, pos3, ":var8"),
          (get_distance_between_positions, ":var9", pos3, pos2),
          (get_distance_between_positions, ":var10", pos4, pos2),
          (lt, ":var9", 200),
          (lt, ":var10", 200),
          (lt, ":var9", ":var6"),
          (assign, ":var6", ":var9"),
          (prop_instance_get_position, pos5, ":var8"),
        (try_end),
""" % (ch_prop, ch_prop)

tick_chair_search_block += """        (try_for_agents, ":var11"),
          (neq, ":var11", ":var0"),
          (agent_get_position, pos6, ":var11"),
          (get_distance_between_positions, ":var9", pos5, pos6),
          (lt, ":var9", 100),
          (assign, ":var6", 999999),
        (try_end),
        (try_begin),
          (neq, ":var6", 999999),
          (agent_set_position, ":var0", pos5),
          (try_begin),
            (eq, ":var1", "trp_saloon_walker_2"),
            (agent_set_stand_animation, ":var0", "anim_sit_drunkard"),
          (else_try),
            (agent_set_stand_animation, ":var0", "anim_sit"),
          (try_end),
        (try_end),"""

orig_tick_block = """        (agent_get_position, pos2, ":var0"),
        (entry_point_get_position, pos4, ":var3"),
        (gt, ":var3", 0),
        (agent_set_scripted_destination, ":var0", pos4, 0),
        (scene_prop_get_num_instances, ":var5", "spr_barstool_no_col"),
        (assign, ":var6", 999999),
        (try_for_range, ":var7", 0, ":var5"),
          (scene_prop_get_instance, ":var8", "spr_barstool_no_col", ":var7"),
          (prop_instance_get_position, pos3, ":var8"),
          (get_distance_between_positions, ":var9", pos3, pos2),
          (get_distance_between_positions, ":var10", pos4, pos2),
          (lt, ":var9", 200),
          (lt, ":var10", 200),
          (lt, ":var9", ":var6"),
          (assign, ":var6", ":var9"),
          (prop_instance_get_position, pos5, ":var8"),
        (try_end),
        (try_for_agents, ":var11"),
          (neq, ":var11", ":var0"),
          (agent_get_position, pos6, ":var11"),
          (get_distance_between_positions, ":var9", pos5, pos6),
          (lt, ":var9", 100),
          (assign, ":var6", 999999),
        (try_end),
        (try_begin),
          (neq, ":var6", 999999),
          (agent_set_position, ":var0", pos5),
          (try_begin),
            (eq, ":var1", "trp_saloon_walker_2"),
            (agent_set_stand_animation, ":var0", "anim_sit_drunkard"),
          (else_try),
            (agent_set_stand_animation, ":var0", "anim_sit"),
          (try_end),
        (try_end),"""
assert orig_tick_block in content_scripts, "orig_tick_block not found"
content_scripts = content_scripts.replace(orig_tick_block, tick_chair_search_block)

# 47 Missing scripts injection
missing_47 = [
    'game_get_use_string', 'game_quick_start', 'get_army_size_from_slider_value',
    'spawn_quick_battle_army', 'player_arrived', 'game_set_multiplayer_mission_end',
    'game_enable_cheat_menu', 'game_get_console_command',
    'game_get_faction_note', 'game_get_troop_note', 'game_check_party_sees_party',
    'game_get_party_speed_multiplier', 'game_missile_launch', 'game_missile_dives_into_water',
    'game_troop_upgrades_button_clicked', 'game_character_screen_requested',
    'game_get_upgrade_xp', 'game_get_upgrade_cost', 'game_get_morale_of_troops_from_faction',
    'game_get_center_note', 'game_get_quest_note', 'game_get_info_page_note',
    'game_get_scene_name', 'game_get_mission_template_name', 'game_receive_network_message',
    'game_get_cheat_mode', 'play_greeting', 'troop_tree_precurse', 'troop_tree_recurse',
    'change_into_cents', 'add_troop_to_cur_tableau_for_profile',
    'wse_multiplayer_message_received', 'wse_game_saved', 'wse_savegame_loaded',
    'wse_chat_message_received', 'wse_console_command_received', 'wse_get_agent_scale',
    'wse_window_opened', 'wse_get_server_info', 'wse_initial_window_start',
    'game_multiplayer_event_duel_offered', 'game_receive_url_response',
    'game_get_multiplayer_game_type_enum', 'game_multiplayer_get_game_type_mission_template',
    'game_multiplayer_server_option_for_mission_template_to_string',
    'game_get_multiplayer_server_option_for_mission_template', 'get_far_prop_instance'
]

with open("/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866 Wsetern reload/scripts.txt") as f:
    s_lines = f.readlines()

script_dict = {}
for i, l in enumerate(s_lines):
    name = l.strip().replace(' -1', '')
    if name in missing_47:
        body = s_lines[i+1].strip()
        tokens = [int(x) for x in body.split()]
        num_statements = tokens[0] if tokens else 0
        idx = 1
        stmts = []
        for _ in range(num_statements):
            op = tokens[idx]
            num_args = tokens[idx+1]
            args = tokens[idx+2:idx+2+num_args]
            stmts.append((op,) + tuple(args))
            idx += 2 + num_args
        script_dict[name] = stmts

def format_script(name, stmts):
    out = [f'  ("{name}", [']
    for s in stmts:
        out.append(f'    {repr(s)},')
    out.append('  ]),\\n')
    return '\\n'.join(out)

group_a_code = '\\n  # Group A: Early Engine Callbacks\\n'
for name in missing_47[:8]:
    group_a_code += format_script(name, script_dict[name])

group_bcd_code = '\\n  # Group B, C, D: Late Callbacks, WSE Hooks & 1866 Custom Scripts\\n'
for name in missing_47[8:]:
    group_bcd_code += format_script(name, script_dict[name])

gs_idx = content_scripts.find('("game_start",')
next_s = content_scripts.find('  #script_game_event_party_encounter', gs_idx)
if next_s == -1:
    next_s = content_scripts.find('("game_event_party_encounter"', gs_idx)

content_scripts = content_scripts[:next_s] + group_a_code + '\\n' + content_scripts[next_s:]
idx_end_s = content_scripts.rfind(']')
content_scripts = content_scripts[:idx_end_s] + group_bcd_code + '\\n' + content_scripts[idx_end_s:]
old_twitch_1 = """    (try_begin),
      (agent_slot_eq, ":var0", 24, -1),
      (agent_set_animation_progress, ":var0", 99),
      (agent_set_stand_animation, ":var0", anim_stand_man),
      (agent_set_speed_limit, ":var0", 999),
    (try_end),"""
new_twitch_1 = """    (try_begin),
      (agent_slot_eq, ":var0", 24, -1),
      (agent_set_stand_animation, ":var0", anim_stand_man),
      (agent_set_speed_limit, ":var0", 999),
    (try_end),"""
assert old_twitch_1 in content_scripts, "old_twitch_1 not found"
content_scripts = content_scripts.replace(old_twitch_1, new_twitch_1)

old_twitch_2 = """      (try_begin),
        (agent_slot_eq, ":var0", 24, 3),
        (agent_set_animation_progress, ":var0", 99),
      (try_end),"""
new_twitch_2 = """      # Violent animation progress warp removed to prevent distortion"""
assert old_twitch_2 in content_scripts, "old_twitch_2 not found"
content_scripts = content_scripts.replace(old_twitch_2, new_twitch_2)

open(p_scripts, "w").write(content_scripts)
print("Updated module_scripts.py with saloon chair sitting + 47 missing scripts.")

# -------------------------------------------------------------
# Module.ini Patching
# -------------------------------------------------------------
print("--- [8] Patching module.ini (Resources, Meshes, Animations) ---")
p_ini = os.path.join(REBOOT_DIR, "module.ini")
content_ini = open(p_ini).read()

# 1. Shields & helmets
content_ini = content_ini.replace("#load_resource = shields\\n", "load_resource = shields\\n")
if "load_resource = helmets_e" not in content_ini:
    content_ini = content_ini.replace("load_resource = helmets\\n", "load_resource = helmets\\nload_resource = helmets_e\\n")

# 2. Dual BRF for melee & gunslinger animations
if "load_module_resource = 1866_melee_reloaded" not in content_ini:
    content_ini = content_ini.replace("load_module_resource = 1866_melee", "load_module_resource = 1866_melee\\nload_module_resource = 1866_melee_reloaded")

if "load_module_resource = darth_mongol_animations" not in content_ini:
    content_ini += "\\nload_module_resource = darth_mongol_animations"

# 3. Extra resources
extra_ini_resources = """
load_module_resource = updated_1866_outfits
load_module_resource = materials_grounds
load_module_resource = extra_anims
load_resource = ani_attacks
load_resource = ani_attacks_single
load_resource = ani_defends
load_resource = ani_jump
load_resource = ani_kicks
load_resource = ani_lancer
load_resource = ani_low_walk
load_resource = ani_parry_attack
load_resource = ani_run_lookingsides
load_resource = ani_stand
load_resource = ani_turn_man
load_resource = ani_walk_backward
load_resource = ani_walk_lookingsides
load_resource = ani_wedding
"""
for line in extra_ini_resources.strip().split("\\n"):
    res_line = line.strip()
    if res_line and res_line not in content_ini:
        content_ini += "\\n" + res_line

if "load_resource = user_interface_c" not in content_ini:
    content_ini = content_ini.replace("load_resource = user_interface_b", "load_resource = user_interface_b\\nload_resource = user_interface_c")

open(p_ini, "w").write(content_ini)
if not os.path.samefile(p_ini, os.path.join(WB_DIR, "module.ini")):
    shutil.copyfile(p_ini, os.path.join(WB_DIR, "module.ini"))
print("Updated and synchronized module.ini successfully.")

# Ensure game_variables.txt tab_item_size_x is aligned with text and mouse event hitbox
p_gv = os.path.join(REBOOT_DIR, "game_variables.txt")
content_gv = open(p_gv).read()
if "tab_item_size_x = 0.118" in content_gv:
    content_gv = content_gv.replace("tab_item_size_x = 0.118", "tab_item_size_x = 0.222")
    open(p_gv, "w").write(content_gv)
    if not os.path.samefile(p_gv, os.path.join(WB_DIR, "game_variables.txt")):
        shutil.copyfile(p_gv, os.path.join(WB_DIR, "game_variables.txt"))
    print("Updated game_variables.txt with tab_item_size_x = 0.222.")

# Clean font overrides to prevent text gibberish
for root_dir in [REBOOT_DIR, WB_DIR]:
    for f_rel in ["Data/font_data.xml", "Textures/font.dds", "Textures/font.dds.bak", "Data/languages/cns/font_data.xml", "Textures/languages/cns/font.dds"]:
        target_f = os.path.join(root_dir, f_rel)
        if os.path.exists(target_f):
            os.remove(target_f)

# -------------------------------------------------------------
# Patch 1866_materials.brf (Converting Clothing to agent_shader)
# -------------------------------------------------------------
print("--- [9] Patching 1866_materials.brf (Converting Clothing to agent_shader) ---")
target_clothing_mats = {
    '1866_costumes2', '1866_costumes4',
    '1866_cs_1lt_unif', '1866_cs_2lt_unif', '1866_cs_cpt_unif', '1866_cs_nco_1sgt_cav_unif',
    '1866_cs_nco_1sgt_unif', '1866_cs_nco_cpl_cav_unif', '1866_cs_nco_cpl_unif',
    '1866_cs_nco_rct_cav_unif', '1866_cs_nco_rct_unif',
    '1866_us_1lt_unif', '1866_us_2lt_unif', '1866_us_bg_unif', '1866_us_col_unif', '1866_us_cpt_unif',
    '1866_us_ltc_unif', '1866_us_ltg_unif', '1866_us_maj_unif', '1866_us_mg_unif',
    '1866_us_nco_1sgt_cav_unif', '1866_us_nco_1sgt_unif', '1866_us_nco_cpl_cav_unif',
    '1866_us_nco_cpl_unif', '1866_us_nco_rct_cav_unif', '1866_us_nco_rct_unif',
    'bavaria_dragoon', 'berdans_uniform', 'black_overcoat', 'browncoat',
    'chinese_costume_1', 'chinese_costume_2', 'chinese_shirt_1', 'chinese_shirt_2',
    'clothing_13', 'clothing_5', 'clothing_55', 'clothing_56', 'clothing_58', 'clynch_rifles',
    'cowboy_jacket_1', 'cowboy_jacket_2', 'cowboy_jacket_3',
    'cowboy_shirt_a', 'cowboy_shirt_b', 'cowboy_shirt_c', 'cowboy_shirt_d',
    'cowboy_shirt_da', 'cowboy_shirt_db', 'cowboy_shirt_dc', 'cowboy_shirt_dd',
    'cowboy_shirt_e', 'cowboy_shirt_f', 'cowboy_shirt_g', 'cowboy_shirt_h',
    'cowboy_uniform_a', 'cowboy_uniform_b',
    'csa_alabama_dragoon_uniform', 'csa_virginia_cavalry_uniform', 'dueling_shirt',
    'english_light_dragoon', 'english_officer',
    'female_clothing_1', 'female_clothing_10', 'female_clothing_2', 'female_clothing_3',
    'female_clothing_4', 'female_clothing_5', 'female_clothing_6', 'female_clothing_7', 'female_clothing_8',
    'french_carabinier', 'french_foreign_legion_cav', 'french_foreign_legion_inf', 'french_infantry',
    'frock_coat_long_a', 'greycoat', 'hussar', 'indian_leather_shirt', 'infantry',
    'lynchburg_rifles_uniform', 'mexican_rurales_uniform',
    'mexican_uniform_a', 'mexican_uniform_b', 'mexican_uniform_c', 'mexican_uniform_d',
    'mexican_uniform_e', 'mexican_uniform_f', 'mexican_uniform_supremos_poderes',
    'nassau_officer', 'overcoat_civilian', 'overcoat_csa', 'overcoat_marshal',
    'overcoat_police', 'overcoat_union', 'poncho_b', 'prisoner_suit', 'pw_friar_robe',
    'shirt_e', 'steam_punk_body_red_force_trench_coat', 'tancoat',
    'us_marines', 'usa_zouave_officer1', 'vest_b', 'vest_fancy_a', 'vest_fancy_c', 'vest_fancy_d',
    'waistcoat_1', 'waistcoat_2', 'waistcoat_3', 'waistcoattexture', 'western_costumes', 'zouave_officer'
}

def patch_brf_materials(brf_file, target_mats):
    if not os.path.exists(brf_file): return
    with open(brf_file, "rb") as f:
        data = f.read()
    pos_mat = data.find(struct.pack("<I", 8) + b"material")
    if pos_mat == -1: return
    header_texture = data[:pos_mat]
    pos = pos_mat + 12
    num_entries = struct.unpack("<I", data[pos:pos+4])[0]
    pos += 4
    rebuilt_mats = bytearray()
    patched_count = 0
    for _ in range(num_entries):
        name_len = struct.unpack("<I", data[pos:pos+4])[0]
        pos += 4
        mat_name = data[pos:pos+name_len].decode("latin1")
        pos += name_len
        flags = struct.unpack("<I", data[pos:pos+4])[0]
        pos += 4
        shader_len = struct.unpack("<I", data[pos:pos+4])[0]
        pos += 4
        shader = data[pos:pos+shader_len].decode("latin1")
        pos += shader_len
        textures = []
        for _ in range(5):
            t_len = struct.unpack("<I", data[pos:pos+4])[0]
            pos += 4
            t_bytes = data[pos:pos+t_len]
            pos += t_len
            textures.append(t_bytes)
        spec_data = data[pos:pos+16]
        pos += 16
        if mat_name in target_mats:
            shader = "agent_shader"
            flags = flags & ~0x0720
            patched_count += 1
        mat_bytes = mat_name.encode("latin1")
        shader_bytes = shader.encode("latin1")
        entry_bytes = bytearray()
        entry_bytes.extend(struct.pack("<I", len(mat_bytes)))
        entry_bytes.extend(mat_bytes)
        entry_bytes.extend(struct.pack("<I", flags))
        entry_bytes.extend(struct.pack("<I", len(shader_bytes)))
        entry_bytes.extend(shader_bytes)
        for t_bytes in textures:
            entry_bytes.extend(struct.pack("<I", len(t_bytes)))
            entry_bytes.extend(t_bytes)
        entry_bytes.extend(spec_data)
        rebuilt_mats.extend(entry_bytes)
    new_data = header_texture + data[pos_mat:pos_mat+16] + rebuilt_mats + data[pos:]
    with open(brf_file, "wb") as f:
        f.write(new_data)
    print("Patched %d clothing materials to agent_shader in %s." % (patched_count, brf_file))

for brf_dir in [os.path.join(REBOOT_DIR, "Resource"), os.path.join(WB_DIR, "Resource")]:
    patch_brf_materials(os.path.join(brf_dir, "1866_materials.brf"), target_clothing_mats)

# Ensure 1866_melee_reloaded.brf exists in both directories
for dst_dir in [os.path.join(REBOOT_DIR, "Resource"), os.path.join(WB_DIR, "Resource")]:
    dst_reloaded = os.path.join(dst_dir, "1866_melee_reloaded.brf")
    if not os.path.exists(dst_reloaded):
        shutil.copyfile("/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Reloaded_WB/Resource/1866_melee.brf", dst_reloaded)

# -------------------------------------------------------------
# Patch item_kinds.csv (Dual Mode Weapon & Bayonet Naming)
# -------------------------------------------------------------
print("--- [9.5] Patching Chinese Translations for Dual-Mode Firearms ---")
cns_replacements = {
    "itm_coachgun": "马车霰弹枪 (双管/X键枪托)",
    "itm_coachgun_pl": "马车霰弹枪 (双管/X键枪托)",
    "itm_coachgun_melee": "马车霰弹枪 (枪托近战模式)",
    "itm_coachgun_melee_pl": "马车霰弹枪 (枪托近战模式)",
    "itm_springfield_z": "春田 M1861式 步枪 (带刺刀/X键近战)",
    "itm_springfield_z_pl": "春田 M1861式 步枪 (带刺刀/X键近战)",
    "itm_springfield_61_bayonet": "春田 M1861式 刺刀 (刺刀近战模式)",
    "itm_springfield_61_bayonet_pl": "春田 M1861式 刺刀 (刺刀近战模式)",
    "itm_henry_a": "亨利连发步枪 (X键枪托近战)",
    "itm_henry_a_pl": "亨利连发步枪 (X键枪托近战)",
    "itm_henry_a_melee": "亨利连发步枪 (枪托近战模式)",
    "itm_henry_a_melee_pl": "亨利连发步枪 (枪托近战模式)",
    "itm_winchester_carbine": "温彻斯特卡宾枪 (X键枪托近战)",
    "itm_winchester_carbine_pl": "温彻斯特卡宾枪 (X键枪托近战)",
    "itm_winchester_carbine_melee": "温彻斯特卡宾枪 (枪托近战模式)",
    "itm_winchester_carbine_melee_pl": "温彻斯特卡宾枪 (枪托近战模式)",
}

for root_dir in [REBOOT_DIR, WB_DIR]:
    csv_path = os.path.join(root_dir, "languages/cns/item_kinds.csv")
    if os.path.exists(csv_path):
        lines = open(csv_path, encoding="utf-8").readlines()
        existing_keys = set()
        new_lines = []
        for l in lines:
            if "|" in l:
                k, v = l.strip().split("|", 1)
                existing_keys.add(k)
                if k in cns_replacements:
                    new_lines.append(k + "|" + cns_replacements[k] + chr(10))
                else:
                    new_lines.append(l)
            else:
                new_lines.append(l)
        for k, v in cns_replacements.items():
            if k not in existing_keys:
                new_lines.append(k + "|" + v + chr(10))
        open(csv_path, "w", encoding="utf-8").writelines(new_lines)
print("Updated languages/cns/item_kinds.csv successfully.")

# -------------------------------------------------------------
# Module Build
# -------------------------------------------------------------
print("===========================================================")
print("=== [10] Running build_module.sh                        ===")
print("===========================================================")
ret = subprocess.call(["./build_module.sh"], cwd=MS_DIR)
assert ret == 0, "Module build failed!"
print("Build module completed successfully!")

print("===========================================================")
print("=== Pipeline execution complete and verified!          ===")
print("===========================================================")
''')
print("Wrote apply_reboot_pipeline.py directly.")
