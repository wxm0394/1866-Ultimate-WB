#!/usr/bin/env python3
"""Install the 4 major 1860s categories into 1866_Ultimate_WB:
1. Reorganized 16 Cultural Towns (8 subscenes each)
2. 14 Independent Castles & Fortresses (3 subscenes each)
3. 71 Independent Villages & Camps (5-page submenu)
4. 15 Quick Battles & Multiplayer Battlefields
"""
import os, shutil

OA = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1860s Old America 1.5"
ULT = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"

SH = 56
T_SCENE = 10
T_MENU = 12
T_MT = 11

SCENE_BASE = T_SCENE << SH
MENU_BASE = T_MENU << SH
MT_LEAD_CHARGE = T_MT << SH

# -------------------------------------------------------------
# 1. Definitions of the 4 Categories
# -------------------------------------------------------------

# 16 Towns: (town_id, town_display, center, castle, tavern, store, arena, prison, walls, alley)
TOWNS = [
    ('nyc', 'New_York_City_(US_Northeast_Metropolis)',
     'town_9_center', 'town_9_castle', 'town_9_tavern', 'town_11_store', 'multi_scene_12', 'town_8_prison', 'town_9_walls', 'town_9_center'),
    ('boston', 'Boston_(New_England_Maritime_Capital)',
     'town_9_center', 'town_9_castle', 'town_11_tavern', 'town_11_store', 'multi_scene_12', 'town_8_prison', 'town_9_walls', 'town_9_walls'),
    ('cincinnati', 'Cincinnati_(Ohio_River_Industrial_Hub)',
     'town_8_center', 'town_8_castle', 'town_8_tavern', 'town_8_store', 'training_ground_ranged_melee_4', 'town_8_prison', 'town_8_center', 'town_1_alley'),
    ('richmond', 'Richmond_/_Washington_(Potomac_Frontier_Capital)',
     'town_1_center', 'town_9_castle', 'town_13_tavern', 'town_1_store', 'town_1_arena', 'castle_10_prison', 'town_1_walls', 'village_96'),
    ('st_louis', 'Saint_Louis_(Mississippi_Gateway_to_the_West)',
     'town_1_center', 'town_6_castle', 'town_7_tavern', 'town_6_store', 'town_7_arena', 'town_6_prison', 'town_1_center', 'village_96'),
    ('denver', 'Denver_(Rocky_Mountain_Timber_Boomtown)',
     'town_4_center', 'town_9_castle', 'town_4_tavern', 'town_6_store', 'town_4_center', 'town_4_prison', 'town_4_center', 'town_4_center'),
    ('santa_fe', 'Santa_Fe_(Southwest_Adobe_Historic_Pueblo)',
     'town_16_center', 'castle_41_interior', 'town_16_tavern', 'town_15_store', 'town_16_arena', 'town_15_prison', 'town_16_arena', 'town_16_center'),
    ('lakota', 'Lakota_Sioux_Trading_Camp_(Northern_Great_Plains)',
     'town_10_center', 'town_10_castle', 'town_10_tavern', 'town_10_store', 'town_10_arena', 'castle_40_prison', 'castle_40_exterior', 'village_46'),
    ('cheyenne', 'Northern_Cheyenne_Camp_(High_Plains_Warband)',
     'town_10_center', 'town_10_castle', 'town_14_tavern', 'town_18_store', 'village_106', 'castle_30_prison', 'village_106', 'village_106'),
    ('dakota', 'Dakota_Sioux_Camp_(Minnesota_Woodland_Camp)',
     'town_10_center', 'town_10_castle', 'town_17_tavern', 'town_17_store', 'town_10_arena', 'castle_40_prison', 'castle_40_exterior', 'town_10_center'),
    ('mexico_city', 'Mexico_City_(Imperial_Palacio_Nacional)',
     'town_22_center', 'town_22_castle', 'town_22_tavern', 'town_15_store', 'town_22_center', 'castle_21_prison', 'town_22_center', 'town_22_center'),
    ('puebla', 'Puebla_(Central_Highland_Colonial_City)',
     'town_15_center', 'town_21_castle', 'town_21_tavern', 'town_15_store', 'town_15_center', 'town_15_prison', 'town_15_center', 'town_15_center'),
    ('veracruz', 'Veracruz_(Gulf_Harbor_Naval_Bastion)',
     'town_19_center', 'town_19_castle', 'town_19_tavern', 'town_20_store', 'town_19_center', 'castle_43_prison', 'town_19_center', 'town_19_center'),
    ('hijote', 'Hijote_(Northern_Arid_Colonial_Town)',
     'town_15_center', 'castle_11_interior', 'town_15_tavern', 'town_15_store', 'town_15_center', 'town_15_prison', 'town_15_center', 'town_15_center'),
    ('peten', 'Peten_(Yucatan_Rainforest_Stronghold)',
     'town_3_center', 'castle_11_interior', 'town_3_tavern', 'town_5_store', 'training_ground_ranged_melee_4', 'castle_43_prison', 'castle_43_exterior', 'town_3_center'),
    ('cancun', 'Cancun_(Caribbean_Coast_Peninsula_Town)',
     'quick_battle_scene_2', 'town_20_castle', 'town_20_tavern', 'town_20_store', 'quick_battle_scene_2', 'castle_43_prison', 'quick_battle_scene_2', 'quick_battle_scene_2')
]

# 14 Castles: (cas_id, cas_display, exterior, interior, prison)
CASTLES = [
    ('petersburg', '01._Petersburg_&_Monroe_Fortress_Complex_(Heavy_Trenches_&_Bastions)',
     'castle_11_exterior', 'castle_11_interior', 'castle_10_prison'),
    ('fredericksburg', '02._Fredericksburg_Maryes_Heights_(Sunken_Stone_Wall_&_Redoubts)',
     'castle_10_exterior', 'castle_10_interior', 'castle_10_prison'),
    ('fisher', '03._Fort_Fisher_&_Pulaski_(Giant_Earthwork_Coastal_Batteries)',
     'castle_12_exterior', 'castle_11_interior', 'castle_10_prison'),
    ('western_stockade', '04._Standard_Western_Frontier_Stockade_Forts_(Laramie,_Leavenworth)',
     'castle_13_exterior', 'castle_11_interior', 'castle_10_prison'),
    ('henry_donelson', '05._Fort_Henry_&_Donelson_(Twin_River_Defense_Bastions)',
     'castle_5_exterior', 'castle_11_interior', 'castle_10_prison'),
    ('niagara', '06._Fort_Niagara_(Great_Lakes_Brick_&_Stone_Star_Fort)',
     'castle_8_exterior', 'castle_11_interior', 'castle_10_prison'),
    ('knox', '07._Fort_Knox_(Heavy_Inland_Garrison_&_Munitions_Fort)',
     'castle_19_exterior', 'castle_11_interior', 'castle_10_prison'),
    ('butler', '08._Camp_Butler_Forward_Assault_Earthworks_(Abatis_&_Trenches)',
     'hiner_fort_stedman', 'castle_11_interior', 'castle_10_prison'),
    ('vicksburg', '09._Fort_Vicksburg_River_Bluff_Redoubts_(Terraced_Trench_System)',
     'quick_battle_scene_4', 'castle_21_interior', 'castle_21_prison'),
    ('chapultepec', '10._Castillo_de_Chapultepec_(Historic_Hilltop_Stone_Castle)',
     'castle_41_exterior', 'castle_41_interior', 'castle_21_prison'),
    ('edzna', '11._Fort_Edzna_&_Sonsonate_(Tropical_Colonial_&_Maya_Fort)',
     'castle_43_exterior', 'castle_43_interior', 'castle_43_prison'),
    ('cerro_gordo', '12._Cerro_Gordo_&_El_Camaron_Mountain_Pass_Stronghold',
     'multi_scene_battlefield', 'castle_45_interior', 'castle_43_prison'),
    ('sitting_bull', '13._Sioux_Sitting_Bulls_War_Party_Camp_(Circle_Lager_Defense)',
     'castle_40_exterior', 'town_10_castle', 'castle_40_prison'),
    ('black_kettle', '14._Cheyenne_Black_Kettles_War_Camp_(River_Valley_Log_Abatis)',
     'castle_30_exterior', 'town_10_castle', 'castle_30_prison')
]

# 71 Villages: (sco_base, village_display)
VILLAGES = [
    ('hiner_fort_stedman', '01._Raleigh_Fortifications_(Fortified_Village)'),
    ('multi_scene_16', '02._CSA_Fortified_Village_(Charlottesville_&_Rincon)'),
    ('multi_scene_battlefield', '03._Toluca_Village_(Mexican_Valley_Defensive_Post)'),
    ('quick_battle_scene_1', '04._Bowling_Green_Village_(Kentucky_Frontier)'),
    ('town_1_center', '05._Baton_Rouge_&_Philadelphia_Suburbs'),
    ('town_1_walls', '06._Albany_Suburbs_Outer_Fortifications'),
    ('town_4_center', '07._Independence_Frontier_Settlement'),
    ('town_8_center', '08._New_Jersey_&_Buffalo_Rural_District'),
    ('town_9_center', '09._Chicago_&_Detroit_Suburban_Outskirts'),
    ('town_15_center', '10._Monterrey_Northern_Pueblo'),
    ('town_16_center', '11._Dodge_City_&_Kansas_City_Pioneer_Town'),
    ('town_19_center', '12._Galveston_Bay_Coastal_Port_Village'),
    ('town_22_center', '13._Monclova_Mexican_Frontier_Village'),
    ('village_1', '14._Campeche_Village_(Gulf_Hacienda)'),
    ('village_3', '15._Leon_Colonial_Village'),
    ('village_4', '16._Orizaba_Mountain_Hamlet'),
    ('village_6', '17._Cancun_Fisherman_Village'),
    ('village_7', '18._Villa_Hermosa_Riverbank_Settlement'),
    ('village_8', '19._Zamora_Agricultural_Village'),
    ('village_9', '20._Alvarez_Colonial_Hamlet'),
    ('village_10', '21._Colima_Pacific_Slope_Pueblo'),
    ('village_11', '22._Hidalgo_Mining_Settlement'),
    ('village_12', '23._Tampico_Bay_Settlement'),
    ('village_13', '24._Toledo_Inland_Farming_Village'),
    ('village_14', '25._Tuxtla_Southern_Highland_Pueblo'),
    ('village_17', '26._Fortified_Mexican_Hacienda'),
    ('village_20', '27._Xlapak_Maya_Ruins_Settlement'),
    ('village_21', '28._Alta_Verapaz_Highland_Village'),
    ('village_22', '29._Tula_&_Salamanca_Central_Settlement'),
    ('village_24', '30._Lubbock_&_Houston_Prairie_Suburbs'),
    ('village_25', '31._Small_Frontier_Settlement'),
    ('village_29', '32._Quintana_Caribbean_Settlement'),
    ('village_30', '33._Lamanai_Jungle_Creek_Village'),
    ('village_31', '34._Camden_Timber_Settlement'),
    ('village_32', '35._Salama_Valley_Hamlet'),
    ('village_33', '36._Lago_Izabal_Lakeside_Village'),
    ('village_34', '37._Hochob_Mayan_Outpost'),
    ('village_36', '38._Little_Rock_Arkansas_Settlement'),
    ('village_37', '39._Lexington_&_Jefferson_City_Settlement'),
    ('village_39', '40._Gold_Rush_Miners_Camp'),
    ('village_40', '41._Birch_Coulee_Native_Camp'),
    ('village_43', '42._Crow_Creek_Village'),
    ('village_46', '43._Snake_River_Village_&_Narhunta'),
    ('village_48', '44._Zacapa_Valley_Settlement'),
    ('village_50', '45._Sioux_Indian_Agency_Post'),
    ('village_53', '46._Little_Bighorn_Encampment'),
    ('village_55', '47._Wounded_Knee_Creek_Camp'),
    ('village_57', '48._Neusiok_Woodland_Settlement'),
    ('village_59', '49._Washita_River_Cheyenne_Camp'),
    ('village_64', '50._Idaho_Falls_Trappers_Camp'),
    ('village_65', '51._Native_Hunters_Camp_&_Kenta'),
    ('village_66', '52._Wichita_Indian_Agency'),
    ('village_69', '53._Platte_Bridge_Fortified_Crossing'),
    ('village_75', '54._Augusta_Southern_Hamlet'),
    ('village_77', '55._Indian_Rock_Hilltop_Camp'),
    ('village_79', '56._Montpelier_Northern_Village'),
    ('village_80', '57._Harpers_Ferry_Arsenal_Settlement'),
    ('village_87', '58._Southern_Cotton_Plantation_Village'),
    ('village_89', '59._Seyba_Playa_Coastal_Fishing_Village'),
    ('village_92', '60._Pullisha_Maya_Forest_Hamlet'),
    ('village_93', '61._Snake_Cayes_Island_Camp'),
    ('village_95', '62._Cedar_Shoals_River_Village'),
    ('village_96', '63._Lynchsburg_&_Big_Shanty_Forest_Camp'),
    ('village_97', '64._Springfield_&_New_Bern_Village'),
    ('village_98', '65._Chunhubhub_Jungle_Settlement'),
    ('village_99', '66._Luna_Verdes_Hacienda'),
    ('village_103', '67._Manassas_Bull_Run_Hamlet'),
    ('village_104', '68._Council_Bluffs_Missouri_Camp'),
    ('village_106', '69._Indian_Rocky_Canyon_Hideout'),
    ('village_107', '70._Tulum_Maya_Coastal_Ruins'),
    ('village_108', '71._Naranjo_Deep_Forest_Settlement')
]

# 15 Quick Battles & Multiplayer: (sco_base, qb_display)
QB_MULTI = [
    # 5 Quick Battles
    ('quick_battle_scene_1', '01._QB1:_Bowling_Green_Farmstead_Assault'),
    ('quick_battle_scene_2', '02._QB2:_Cancun_Beach_Defense_Line'),
    ('village_24', '03._QB3:_Lubbock_Prairie_Frontier_Skirmish'),
    ('quick_battle_scene_4', '04._QB4:_Vicksburg_River_Bluff_Redoubts'),
    ('village_96', '05._QB5:_Big_Shanty_Deep_Forest_Battleground'),
    # 10 Multiplayer
    ('multi_scene_9', '06._MP:_Snow_Mountain_Fortress_Siege'),
    ('multi_scene_12', '07._MP:_Urban_Militia_Combat_Arena'),
    ('multi_scene_14', '08._MP:_Border_Canyon_Defensive_Outpost'),
    ('multi_scene_16', '09._MP:_CSA_Red_Clay_Fortified_Village'),
    ('multi_scene_battlefield', '10._MP:_Cerro_Gordo_Desert_Battlefield'),
    ('multi_scene_hazel', '11._MP:_Hazel_Valley_Wilderness_Battle'),
    ('multi_scene_motherland', '12._MP:_Motherland_Winter_Fortress'),
    ('multi_scene_pirate', '13._MP:_Pirate_Cove_Coastal_Stronghold'),
    ('multi_scene_trenches', '14._MP:_Deep_Multi-Level_Trench_Complex'),
    ('multi_scene_trenches2', '15._MP:_Secondary_Dugouts_&_Timber_Line')
]

# Collect all unique SCO base names
all_unique_scos = set()
for t in TOWNS:
    all_unique_scos.update(t[2:])
for c in CASTLES:
    all_unique_scos.update(c[2:])
for v in VILLAGES:
    all_unique_scos.add(v[0])
for q in QB_MULTI:
    all_unique_scos.add(q[0])

sorted_unique_scos = sorted(list(all_unique_scos))
print(f"Total unique SCO base names: {len(sorted_unique_scos)}")

# -------------------------------------------------------------
# 2. Step A: Copy SCO Files to ULT/SceneObj as scn_oa_{base}.sco
# -------------------------------------------------------------
print(f"\n=== Step A: Copying {len(sorted_unique_scos)} SCO files ===")
for base in sorted_unique_scos:
    src = f"{OA}/SceneObj/scn_{base}.sco"
    dst = f"{ULT}/SceneObj/scn_oa_{base}.sco"
    assert os.path.exists(src), f"Missing source SCO: {src}"
    shutil.copy2(src, dst)
print(f"Successfully copied {len(sorted_unique_scos)} SCO files as scn_oa_*.sco!")

# -------------------------------------------------------------
# 3. Step B: Register Scenes in scenes.txt
# -------------------------------------------------------------
print("\n=== Step B: Registering Scenes in scenes.txt ===")
# Parse 1860s scenes.txt for terrain codes and outer terrain
oa_scene_data = {}
with open(f"{OA}/scenes.txt", errors="replace") as f:
    s_lines = f.readlines()
i = 2
while i < len(s_lines):
    line = s_lines[i].strip()
    if not line: i += 1; continue
    parts = line.split()
    if parts and parts[0].startswith("scn_"):
        scn_id = parts[0][4:]
        sco_name = parts[1]
        terrain = parts[10] if len(parts) > 10 else "0"
        outer = s_lines[i+3].strip() if i+3 < len(s_lines) else "outer_terrain_plain"
        entry = (parts[2], terrain, outer)
        if sco_name not in oa_scene_data: oa_scene_data[sco_name] = entry
        if scn_id not in oa_scene_data: oa_scene_data[scn_id] = entry
        i += 4
    else: i += 1

# Load ULT scenes.txt
scenes_path = f"{ULT}/scenes.txt"
lines = open(scenes_path, errors="replace").readlines()
curr_count = int(lines[1].strip())
print(f"Current scene count: {curr_count}")

scene_id_map = {}
new_scene_blocks = []
for offset, base in enumerate(sorted_unique_scos):
    s_idx = curr_count + offset
    scene_id_map[base] = s_idx
    # lookup terrain
    flags, terrain, outer = oa_scene_data.get(base, ("256", "0", "outer_terrain_plain"))
    block = f"scn_oa_{base} oa_{base} 256 none none 0.000000 0.000000 100.000000 100.000000 -100.000000 {terrain} \n  0 \n  0 \n {outer} \n"
    new_scene_blocks.append(block)

new_total_scenes = curr_count + len(sorted_unique_scos)
lines[1] = f" {new_total_scenes}\n"
lines.extend(new_scene_blocks)

with open(scenes_path, "w", encoding="utf-8") as f:
    f.writelines(lines)
print(f"Updated scenes.txt: {curr_count} -> {new_total_scenes} scenes successfully!")

# -------------------------------------------------------------
# 4. Step C: Build Menus in menus.txt
# -------------------------------------------------------------
print("\n=== Step C: Building Menus in menus.txt ===")
menus_path = f"{ULT}/menus.txt"
m_lines = open(menus_path, errors="replace").readlines()
curr_menu_count = int(m_lines[1].strip())
print(f"Current menu count: {curr_menu_count}")

# Assign menu indices sequentially starting from curr_menu_count (275)
MENU_UNIMP = 267
MENU_REPORTS = 4
menu_unimp_code = MENU_BASE + MENU_UNIMP
menu_reports_code = MENU_BASE + MENU_REPORTS

# Menu 275: 16 Towns List
MENU_OA_16TOWNS = curr_menu_count       # 275
# Menus 276..291: 16 Town Submenus
MENU_TOWN_SUBS = [MENU_OA_16TOWNS + 1 + i for i in range(16)] # 276..291
# Menu 292: 14 Castles List
MENU_OA_14CASTLES = MENU_TOWN_SUBS[-1] + 1                     # 292
# Menus 293..306: 14 Castle Submenus
MENU_CASTLE_SUBS = [MENU_OA_14CASTLES + 1 + i for i in range(14)] # 293..306
# Menus 307..311: 5 Villages Paged Menus
MENU_VILLAGE_PAGES = [MENU_CASTLE_SUBS[-1] + 1 + i for i in range(5)] # 307..311
# Menu 312: Quick Battles & Multiplayer
MENU_OA_QB_MULTI = MENU_VILLAGE_PAGES[-1] + 1                  # 312

TOTAL_NEW_MENUS = 1 + 16 + 1 + 14 + 5 + 1 # 38
FINAL_MENU_COUNT = curr_menu_count + TOTAL_NEW_MENUS
print(f"Assigning menu indices {curr_menu_count} to {FINAL_MENU_COUNT - 1} ({TOTAL_NEW_MENUS} new menus)")

new_menu_strings = []

# --- Menu 275: 16 Towns List ---
m16_opts = []
for i, (t_id, t_disp, *_) in enumerate(TOWNS):
    t_menu_code = MENU_BASE + MENU_TOWN_SUBS[i]
    m16_opts.append(f" mno_oa_town_{i+1}  0  {t_disp}  1 2060 1 {t_menu_code}  . ")
m16_opts.append(f" mno_oa_towns_back  0  Back_to_Unimplemented_Scenes_Menu.  1 2060 1 {menu_unimp_code}  . ")
m16_menu = (
    f"menu_oa_16towns_list 0 1860s_Reorganized_16_Cultural_Towns:_Select_a_town_to_explore_its_8_internal_subscenes. none 0 {len(m16_opts)}\n"
    + "".join(m16_opts) + "\n"
)
new_menu_strings.append(m16_menu)

# --- Menus 276..291: 16 Town Submenus (8 subscenes each) ---
subscene_names = [
    "Town_Center_(Street_View)",
    "Hall_of_Assembly_/_Governor's_Residence",
    "Saloon_&_Tavern",
    "General_Merchant_Store",
    "Shooting_Range_&_Arena",
    "City_Jail_&_Prison",
    "Fortification_Walls_&_Siege_Line",
    "Dark_Alley_&_Backstreet"
]
for i, (t_id, t_disp, center, castle, tavern, store, arena, prison, walls, alley) in enumerate(TOWNS):
    sub_scos = [center, castle, tavern, store, arena, prison, walls, alley]
    cur_menu_idx = MENU_TOWN_SUBS[i]
    cur_menu_code = MENU_BASE + cur_menu_idx
    opts = []
    for s_idx, sco_base in enumerate(sub_scos):
        s_code = SCENE_BASE + scene_id_map[sco_base]
        s_title = f"{s_idx+1}._Explore_{subscene_names[s_idx]}"
        opts.append(f" mno_oa_tsub_{t_id}_{s_idx+1}  0  {s_title}  4 1304 1 {cur_menu_code} 1911 1 {MT_LEAD_CHARGE} 1910 1 {s_code} 2048 0  . ")
    opts.append(f" mno_oa_tsub_back_{t_id}  0  Back_to_16_Towns_List.  1 2060 1 {MENU_BASE + MENU_OA_16TOWNS}  . ")
    menu_str = (
        f"menu_oa_town_{i+1}_sub 0 {t_disp}:_Select_a_subscene_to_enter_and_inspect. none 0 {len(opts)}\n"
        + "".join(opts) + "\n"
    )
    new_menu_strings.append(menu_str)

# --- Menu 292: 14 Castles List ---
m14_opts = []
for i, (c_id, c_disp, *_) in enumerate(CASTLES):
    c_menu_code = MENU_BASE + MENU_CASTLE_SUBS[i]
    m14_opts.append(f" mno_oa_cas_{i+1}  0  {c_disp}  1 2060 1 {c_menu_code}  . ")
m14_opts.append(f" mno_oa_cas_back  0  Back_to_Unimplemented_Scenes_Menu.  1 2060 1 {menu_unimp_code}  . ")
m14_menu = (
    f"menu_oa_14castles_list 0 1860s_14_Independent_Fortresses_&_Castles:_Select_a_fortress_to_inspect_its_siege_lines_and_interior_halls. none 0 {len(m14_opts)}\n"
    + "".join(m14_opts) + "\n"
)
new_menu_strings.append(m14_menu)

# --- Menus 293..306: 14 Castle Submenus (3 subscenes each) ---
cas_sub_labels = [
    "Exterior_Siege_Position_&_Ramparts",
    "Keep_Great_Hall_&_Command_Post",
    "Fortress_Dungeon_&_Prisoner_Cells"
]
for i, (c_id, c_disp, exterior, interior, prison) in enumerate(CASTLES):
    sub_scos = [exterior, interior, prison]
    cur_menu_idx = MENU_CASTLE_SUBS[i]
    cur_menu_code = MENU_BASE + cur_menu_idx
    opts = []
    for s_idx, sco_base in enumerate(sub_scos):
        s_code = SCENE_BASE + scene_id_map[sco_base]
        s_title = f"{s_idx+1}._Enter_{cas_sub_labels[s_idx]}"
        opts.append(f" mno_oa_csub_{c_id}_{s_idx+1}  0  {s_title}  4 1304 1 {cur_menu_code} 1911 1 {MT_LEAD_CHARGE} 1910 1 {s_code} 2048 0  . ")
    opts.append(f" mno_oa_csub_back_{c_id}  0  Back_to_14_Castles_List.  1 2060 1 {MENU_BASE + MENU_OA_14CASTLES}  . ")
    menu_str = (
        f"menu_oa_castle_{i+1}_sub 0 {c_disp}:_Select_a_fortification_area_to_inspect. none 0 {len(opts)}\n"
        + "".join(opts) + "\n"
    )
    new_menu_strings.append(menu_str)

# --- Menus 307..311: 5 Villages Paged Menus ---
# Page slicing: 15, 15, 15, 15, 11 (Total 71)
page_slices = [
    (0, 15),
    (15, 30),
    (30, 45),
    (45, 60),
    (60, 71)
]
for p_idx, (p_start, p_end) in enumerate(page_slices):
    p_num = p_idx + 1
    cur_menu_idx = MENU_VILLAGE_PAGES[p_idx]
    cur_menu_code = MENU_BASE + cur_menu_idx
    p_items = VILLAGES[p_start:p_end]
    opts = []
    for v_idx, (sco_base, v_disp) in enumerate(p_items):
        global_v_idx = p_start + v_idx + 1
        s_code = SCENE_BASE + scene_id_map[sco_base]
        opts.append(f" mno_oa_vil_{global_v_idx}  0  {v_disp}  4 1304 1 {cur_menu_code} 1911 1 {MT_LEAD_CHARGE} 1910 1 {s_code} 2048 0  . ")
    
    # Navigation buttons
    if p_idx > 0:
        prev_menu_code = MENU_BASE + MENU_VILLAGE_PAGES[p_idx - 1]
        opts.append(f" mno_oa_vil_prev_{p_num}  0  <--_Previous_Page_(Villages_&_Camps)  1 2060 1 {prev_menu_code}  . ")
    if p_idx < len(page_slices) - 1:
        next_menu_code = MENU_BASE + MENU_VILLAGE_PAGES[p_idx + 1]
        opts.append(f" mno_oa_vil_next_{p_num}  0  Next_Page_-->_(Villages_&_Camps)  1 2060 1 {next_menu_code}  . ")
    opts.append(f" mno_oa_vil_back_{p_num}  0  Back_to_Unimplemented_Scenes_Menu.  1 2060 1 {menu_unimp_code}  . ")
    
    menu_str = (
        f"menu_oa_villages_p{p_num} 0 1860s_71_Independent_Villages_&_Camps_(Page_{p_num}_of_5):_Select_a_rural_settlement_or_native_camp_to_explore. none 0 {len(opts)}\n"
        + "".join(opts) + "\n"
    )
    new_menu_strings.append(menu_str)

# --- Menu 312: Quick Battles & Multiplayer Scenes (15 Locations) ---
cur_menu_code = MENU_BASE + MENU_OA_QB_MULTI
qb_opts = []
for q_idx, (sco_base, q_disp) in enumerate(QB_MULTI):
    s_code = SCENE_BASE + scene_id_map[sco_base]
    qb_opts.append(f" mno_oa_qb_{q_idx+1}  0  {q_disp}  4 1304 1 {cur_menu_code} 1911 1 {MT_LEAD_CHARGE} 1910 1 {s_code} 2048 0  . ")
qb_opts.append(f" mno_oa_qb_back  0  Back_to_Unimplemented_Scenes_Menu.  1 2060 1 {menu_unimp_code}  . ")
qb_menu = (
    f"menu_oa_qb_multi_list 0 1860s_Quick_Battles_&_Multiplayer_Scenes:_Explore_15_tactical_skirmishes_and_epic_multiplayer_battlegrounds. none 0 {len(qb_opts)}\n"
    + "".join(qb_opts) + "\n"
)
new_menu_strings.append(qb_menu)

# --- Update menu_unimplemented_scenes (Index 267) ---
unimp_line_idx = -1
for i, l in enumerate(m_lines):
    if l.startswith("menu_unimplemented_scenes "):
        unimp_line_idx = i
        break
assert unimp_line_idx != -1, "menu_unimplemented_scenes not found!"

m_lines[unimp_line_idx] = "menu_unimplemented_scenes 0 Unimplemented_Scenes_&_Developer_Lab:_Select_a_category_to_inspect_hidden_Western_locations,_ghost_towns,_or_props_showrooms. none 0 10\n"

# Reconstruct options line with all 10 options
opts_str = (
    f" mno_unimp_sec_western  0  1._Western_Secret_&_Easter_Egg_Scenes_(14_Locations)...  1 2060 1 {MENU_BASE + 268}  . "
    f" mno_unimp_sec_ghost  0  2._Ghost_Towns_(Town_9_-_Town_17,_8_Subscenes_each)...  1 2060 1 {MENU_BASE + 269}  . "
    f" mno_unimp_sec_oa  0  3._1860s_Old_America_Hidden_Scenes_(27_Locations)...  1 2060 1 {MENU_BASE + 273}  . "
    f" mno_unimp_sec_oa_16towns  0  4._1860s_Reorganized_16_Cultural_Towns_(8_Subscenes_each)...  1 2060 1 {MENU_BASE + MENU_OA_16TOWNS}  . "
    f" mno_unimp_sec_oa_14castles  0  5._1860s_14_Independent_Fortresses_&_Castles_(3_Subscenes_each)...  1 2060 1 {MENU_BASE + MENU_OA_14CASTLES}  . "
    f" mno_unimp_sec_oa_71villages  0  6._1860s_71_Independent_Villages_&_Camps_(5_Pages)...  1 2060 1 {MENU_BASE + MENU_VILLAGE_PAGES[0]}  . "
    f" mno_unimp_sec_oa_qb_multi  0  7._1860s_Quick_Battles_&_Multiplayer_Scenes_(15_Locations)...  1 2060 1 {MENU_BASE + MENU_OA_QB_MULTI}  . "
    f" mno_unimp_sec_props  0  8._Unused_Props_Showrooms_(Gallery_A_&_B_-_45_Items)...  1 2060 1 {MENU_BASE + 271}  . "
    f" mno_unimp_sec_native  0  9._Native_Calradia_Remnants_(Calradia_Tavern,_Village,_Dev_Tests)...  1 2060 1 {MENU_BASE + 272}  . "
    f" mno_back_to_main  0  Back_to_Reports.  1 2060 1 {menu_reports_code}  . \n"
)
m_lines[unimp_line_idx + 1] = opts_str

# Append all 38 new menus
m_lines.extend(new_menu_strings)

# Update menu count in line 2
m_lines[1] = f" {FINAL_MENU_COUNT}\n"

with open(menus_path, "w", encoding="utf-8") as f:
    f.writelines(m_lines)

print(f"Updated menus.txt: {curr_menu_count} -> {FINAL_MENU_COUNT} menus successfully!")
print("All 4 major 1860s categories successfully installed into Scene Viewer!")
