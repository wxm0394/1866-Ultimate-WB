#!/usr/bin/env python3
import os, sys, struct, shutil

OA = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1860s Old America 1.5"
ULT = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"
REPO = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"

SH = 56
T_SCENE = 10
T_MENU = 12
T_MT = 11

SCENE_BASE = T_SCENE << SH
MENU_BASE = T_MENU << SH
MT_LEAD_CHARGE = T_MT << SH

# -------------------------------------------------------------
# Definitions
# -------------------------------------------------------------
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

QB_MULTI = [
    ('quick_battle_scene_1', '01._QB1:_Bowling_Green_Farmstead_Assault'),
    ('quick_battle_scene_2', '02._QB2:_Cancun_Beach_Defense_Line'),
    ('village_24', '03._QB3:_Lubbock_Prairie_Frontier_Skirmish'),
    ('quick_battle_scene_4', '04._QB4:_Vicksburg_River_Bluff_Redoubts'),
    ('village_96', '05._QB5:_Big_Shanty_Deep_Forest_Battleground'),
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

all_unique_scos = set()
for t in TOWNS: all_unique_scos.update(t[2:])
for c in CASTLES: all_unique_scos.update(c[2:])
for v in VILLAGES: all_unique_scos.add(v[0])
for q in QB_MULTI: all_unique_scos.add(q[0])
sorted_unique_scos = sorted(list(all_unique_scos))

# -------------------------------------------------------------
# 1. Assets: 1866_items.brf & Textures
# -------------------------------------------------------------
print("=== 1. Copying 1866_items.brf & Missing Textures ===")
src_brf = f"{OA}/Resource/1866_items.brf"
for dst_dir in [f"{ULT}/Resource", f"{REPO}/Resource"]:
    shutil.copy2(src_brf, f"{dst_dir}/1866_items.brf")
print(f"Copied 1866_items.brf ({os.path.getsize(src_brf)//1024} KB)")

ult_tex = set([f.lower() for f in os.listdir(f"{ULT}/Textures")])
copied_tex = 0
for f in os.listdir(f"{OA}/Textures"):
    if f.lower() not in ult_tex:
        src = f"{OA}/Textures/{f}"
        shutil.copy2(src, f"{ULT}/Textures/{f}")
        shutil.copy2(src, f"{REPO}/Textures/{f}")
        copied_tex += 1
print(f"Copied {copied_tex} missing textures from 1860s to Textures/!")

# -------------------------------------------------------------
# 2. Update module.ini
# -------------------------------------------------------------
print("\n=== 2. Updating module.ini ===")
new_res_block = """
# --- Sarranid/Warband Native & Western Items Required by 1860s Scenes ---
load_mod_resource = 1866_items
load_resource = arabian_castle
load_resource = arabian_houses
load_resource = arabian_village
load_resource = interiors_arabian
load_resource = town_houses_e
load_resource = gatehouse
load_resource = castle_i
load_resource = wb_mp_objects_a
load_resource = ship
"""
for ini_p in [f"{ULT}/module.ini", f"{REPO}/module.ini"]:
    content = open(ini_p).read()
    if "load_mod_resource = 1866_items" not in content:
        content += new_res_block
        with open(ini_p, "w") as f:
            f.write(content)
        print(f"Updated {ini_p}")
    else:
        print(f"Already up to date: {ini_p}")

# -------------------------------------------------------------
# 3. Prop ID Remapping on all 177 SCO Files
# -------------------------------------------------------------
print("\n=== 3. In-Place Binary Remapping 177 SCO Files (Props, Items, Flora) ===")
reg_1866 = {}
with open(f"{ULT}/scene_props.txt", errors="replace") as f:
    idx = 0
    for l in f:
        parts = l.strip().split()
        if parts and parts[0].startswith("spr_"):
            reg_1866[parts[0]] = idx
            idx += 1
print(f"Loaded {len(reg_1866)} props from 1866 scene_props.txt")

reg_items = {}
with open(f"{ULT}/item_kinds1.txt", errors="replace") as f:
    lines = f.readlines()
idx = 0
for l in lines[2:]:
    parts = l.strip().split()
    if parts and parts[0].startswith("itm_"):
        reg_items[parts[0]] = idx
        idx += 1
print(f"Loaded {len(reg_items)} items from 1866 item_kinds1.txt")

item_aliases = {
    'itm_mustang_horse': reg_items.get('itm_mustang_bay', 149),
    'itm_indian_shield_b': reg_items.get('itm_native_shield_b', 376),
    'itm_hunting_knife': reg_items.get('itm_knife', 402),
    'itm_hunter_musket': reg_items.get('itm_winchester_musket', 499),
    'itm_rifled_musket': reg_items.get('itm_winchester_musket', 499),
    'itm_arena_rifle': reg_items.get('itm_winchester_musket', 499),
    'itm_hunter_pistol_pair': reg_items.get('itm_volcanic_pistol', 474),
    'itm_WDestrierPalomino': reg_items.get('itm_indian_light_bay_a', 132),
    'itm_saxon_light_dragoon_horse': reg_items.get('itm_mustang_bay', 149),
    'itm_officer_horse_black': reg_items.get('itm_mustang_bay', 149),
    'itm_officer_horse_white': reg_items.get('itm_mustang_bay', 149),
    'itm_british_officer_horse': reg_items.get('itm_mustang_bay', 149),
    'itm_WSteppeChestnutappy': reg_items.get('itm_mustang_bay', 149),
    'itm_civilian_horse': reg_items.get('itm_mustang_bay', 149),
    'itm_indianboots': reg_items.get('itm_black_boots', 187),
    'itm_inf_boots_black': reg_items.get('itm_black_boots', 187),
    'itm_highlander_boots_brown': reg_items.get('itm_black_boots', 187),
    'itm_sombrero_a_1_1': reg_items.get('itm_sombrero_a_1_1', 297),
    'itm_hat_cigarette_only': reg_items.get('itm_hat_cigarette_only', 349),
    'itm_hat_black': reg_items.get('itm_hat_black', 342),
    'itm_black_boots': reg_items.get('itm_black_boots', 187),
    'itm_enfield_scoped': reg_items.get('itm_enfield_scoped', 534),
}

reg_flora = {}
with open(f"{ULT}/Data/flora_kinds.txt", errors="replace") as f:
    lines = [l.strip() for l in f if l.strip()]
idx = 1
while idx < len(lines):
    parts = lines[idx].split()
    if len(parts) >= 3 and parts[2].isdigit():
        name = parts[0]
        count = int(parts[2])
        reg_flora[name] = len(reg_flora)
        idx += 1 + count
    else:
        idx += 1
print(f"Loaded {len(reg_flora)} floras from Data/flora_kinds.txt")

scos = [f for f in os.listdir(f"{ULT}/SceneObj") if f.startswith("scn_oa_") and f.endswith(".sco")]
total_props_remapped = 0
total_items_remapped = 0
total_floras_remapped = 0

for s_file in scos:
    p_ult = f"{ULT}/SceneObj/{s_file}"
    with open(p_ult, "rb") as f:
        data = bytearray(f.read())
    
    magic, ver, count = struct.unpack_from("<III", data, 0)
    pos = 12
    p_rem = 0
    i_rem = 0
    f_rem = 0
    for _ in range(count):
        t, pid, unk = struct.unpack_from("<III", data, pos)
        tag_len = struct.unpack_from("<I", data, pos + 60)[0]
        tag = data[pos+64:pos+64+tag_len].decode("utf-8", errors="ignore")
        if t == 0 and tag in reg_1866:
            new_id = reg_1866[tag]
            if new_id != pid:
                struct.pack_into("<I", data, pos + 4, new_id)
                p_rem += 1
        elif t == 2:
            new_id = reg_items.get(tag, item_aliases.get(tag, 0))
            if new_id >= len(reg_items):
                new_id = 0
            if new_id != pid:
                struct.pack_into("<I", data, pos + 4, new_id)
                i_rem += 1
        elif t == 4:
            new_id = reg_flora.get(tag, pid if pid < len(reg_flora) else 0)
            if new_id >= len(reg_flora):
                new_id = 0
            if new_id != pid:
                struct.pack_into("<I", data, pos + 4, new_id)
                f_rem += 1
        pos = pos + 64 + tag_len + 20
    
    with open(p_ult, "wb") as f:
        f.write(data)
    with open(f"{REPO}/SceneObj/{s_file}", "wb") as f:
        f.write(data)
    total_props_remapped += p_rem
    total_items_remapped += i_rem
    total_floras_remapped += f_rem

print(f"SCO Remap Complete: {total_props_remapped} props, {total_items_remapped} items, {total_floras_remapped} floras across {len(scos)} scenes!")

def patch_1866_flora_brf(brf_path):
    with open(brf_path, "rb") as f:
        data = bytearray(f.read())
    dummy_bytes = b"\x0f\x00\x00\x00bo_rock_snowy_b\t\x00\x00\x00composite\x00\x00\x00\x00"
    dummy_idx = data.find(dummy_bytes)
    if dummy_idx == -1:
        print(f"bo_rock_snowy_b dummy already removed in {brf_path}")
        return
    body_idx = data.find(b"\x04\x00\x00\x00body")
    assert body_idx != -1
    count = struct.unpack_from("<I", data, body_idx + 8)[0]
    old_tag = b"\x13\x00\x00\x00bo_rock_snowy_b_old\x08\x00\x00\x00manifold"
    next_idx = dummy_idx + len(dummy_bytes)
    assert data[next_idx:next_idx+len(old_tag)] == old_tag
    new_tag = b"\x0f\x00\x00\x00bo_rock_snowy_b\x08\x00\x00\x00manifold"
    new_data = (
        data[:body_idx+8]
        + struct.pack("<I", count - 1)
        + data[body_idx+12:dummy_idx]
        + new_tag
        + data[next_idx+len(old_tag):]
    )
    with open(brf_path, "wb") as f:
        f.write(new_data)
    print(f"Patched {brf_path}: restored bo_rock_snowy_b manifold (body count {count}->{count-1})")

for b_path in [f"{ULT}/Resource/1866_flora.brf", f"{REPO}/Resource/1866_flora.brf"]:
    patch_1866_flora_brf(b_path)

# -------------------------------------------------------------
# 4. Rebuild scenes.txt
# -------------------------------------------------------------
print("\n=== 4. Rebuilding scenes.txt with Authentic Indoor/Outdoor Definitions ===")
oa_scenes = {}
with open(f"{OA}/scenes.txt", errors="replace") as f:
    oa_lines = f.readlines()

i = 2
while i < len(oa_lines):
    l = oa_lines[i].strip()
    if l.startswith("scn_"):
        parts = l.split()
        scn_name = parts[0][4:]
        sco_name = parts[1]
        block = [oa_lines[i+j] for j in range(4)]
        if scn_name not in oa_scenes: oa_scenes[scn_name] = block
        if sco_name not in oa_scenes: oa_scenes[sco_name] = block
        i += 4
    else: i += 1

aliases = {
    "multi_scene_hazel": "quick_battle_scene_1",
    "multi_scene_motherland": "town_1_walls",
    "multi_scene_pirate": "lair_sea_raiders",
    "multi_scene_trenches": "multi_scene_16",
    "town_3_center": "coahuila"
}

with open(f"{ULT}/scenes.txt", errors="replace") as f:
    orig_scenes = f.readlines()

clean_scenes = orig_scenes[:1382]
assert len(clean_scenes) == 1382
assert clean_scenes[1378].strip().split()[0] == "scn_oa_lair_sea_raiders"

# Sanitize river seeds in clean_scenes for underground water (water <= -50.0)
for idx, line in enumerate(clean_scenes):
    if line.startswith("scn_"):
        parts = line.strip().split()
        if len(parts) >= 11:
            water = float(parts[9])
            terrain = parts[10]
            if water <= -50.0 and len(terrain) >= 42:
                terrain = terrain[:34] + "00000000" + terrain[42:]
                parts[10] = terrain
                clean_scenes[idx] = " ".join(parts) + " \n"

START_SCENE_IDX = 345
scene_id_map = {}
new_scene_blocks = []
indoors_count = 0

for offset, base in enumerate(sorted_unique_scos):
    s_idx = START_SCENE_IDX + offset
    scene_id_map[base] = s_idx
    scene_id_map[f"oa_{base}"] = s_idx
    
    target = aliases.get(base, base)
    assert target in oa_scenes, f"Missing {target} in OA scenes!"
    tmpl = oa_scenes[target]
    l0_parts = tmpl[0].strip().split()
    flags = l0_parts[2]
    mesh = l0_parts[3]
    bo = l0_parts[4]
    min_x = l0_parts[5]
    min_y = l0_parts[6]
    max_x = l0_parts[7]
    max_y = l0_parts[8]
    water = l0_parts[9]
    terrain = l0_parts[10]
    
    # Fix Terrain_generator::build_manifold crash:
    # On dry/underground water (water <= -50.0), river generation produces invalid
    # manifold vertices (0x80000001) causing rglScene::insert_manifold SIGSEGV.
    # Zero out the river generator chunk (index 34..42) to eliminate the manifold crash.
    if float(water) <= -50.0 and len(terrain) >= 42:
        terrain = terrain[:34] + "00000000" + terrain[42:]
    
    l0 = f"scn_oa_{base} oa_{base} {flags} {mesh} {bo} {min_x} {min_y} {max_x} {max_y} {water} {terrain} \n"
    l1 = tmpl[1]
    l2 = tmpl[2]
    l3 = tmpl[3]
    new_scene_blocks.append(l0 + l1 + l2 + l3)
    if flags == "1" or mesh != "none":
        indoors_count += 1

TOTAL_SCENES = START_SCENE_IDX + len(new_scene_blocks)
clean_scenes[1] = f" {TOTAL_SCENES}\n"
clean_scenes.extend(new_scene_blocks)

with open(f"{ULT}/scenes.txt", "w", encoding="utf-8") as f:
    f.writelines(clean_scenes)
with open(f"{REPO}/scenes.txt", "w", encoding="utf-8") as f:
    f.writelines(clean_scenes)

print(f"Rebuilt scenes.txt: exactly {TOTAL_SCENES} scenes ({indoors_count} indoors with authentic room meshes)!")

# -------------------------------------------------------------
# 5. Rebuild menus.txt Cleanly
# -------------------------------------------------------------
print("\n=== 5. Rebuilding menus.txt Cleanly ===")
with open(f"{ULT}/menus.txt", errors="replace") as f:
    orig_menus = f.readlines()

clean_menus = orig_menus[:552]
assert clean_menus[550].strip().split()[0] == "menu_oa_hidden_scenes_p2"

START_MENU_IDX = 275
MENU_UNIMP = 267
menu_unimp_code = MENU_BASE + MENU_UNIMP

MENU_OA_16TOWNS = START_MENU_IDX # 275
MENU_TOWN_SUBS = [MENU_OA_16TOWNS + 1 + i for i in range(16)] # 276..291
MENU_OA_14CASTLES = MENU_TOWN_SUBS[-1] + 1                     # 292
MENU_CASTLE_SUBS = [MENU_OA_14CASTLES + 1 + i for i in range(14)] # 293..306

vil_page_slices = [
    (0, 10), (10, 20), (20, 30), (30, 40), (40, 50), (50, 60), (60, 70), (70, 71)
]
NUM_VIL_PAGES = len(vil_page_slices) # 8
MENU_VILLAGE_PAGES = [MENU_CASTLE_SUBS[-1] + 1 + i for i in range(NUM_VIL_PAGES)] # 307..314
MENU_OA_QB_MULTI = MENU_VILLAGE_PAGES[-1] + 1 # 315

TOTAL_MENUS = MENU_OA_QB_MULTI + 1 # 316
clean_menus[1] = f" {TOTAL_MENUS}\n"

new_menus = []

# --- Menu 275: 16 Towns List ---
m16_opts = []
m16_opts.append(f" mno_oa_towns_back  0  Back_to_Unimplemented_Scenes_Menu.  1 2060 1 {menu_unimp_code}  . ")
for i, (t_id, t_disp, *_) in enumerate(TOWNS):
    t_menu_code = MENU_BASE + MENU_TOWN_SUBS[i]
    m16_opts.append(f" mno_oa_town_{i+1}  0  {t_disp}  1 2060 1 {t_menu_code}  . ")

m16_menu = (
    f"menu_oa_16towns_list 0 1860s_Reorganized_16_Cultural_Towns:_Select_a_town_to_explore_its_8_internal_subscenes. none 0 {len(m16_opts)}\n"
    + "".join(m16_opts) + "\n"
)
new_menus.append(m16_menu)

# --- Menus 276..291: 16 Town Submenus ---
subscene_names = [
    "Town_Center_(Street_View)",
    "Hall_of_Assembly_/_Governors_Residence",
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
    opts.append(f" mno_oa_tsub_back_{t_id}  0  Back_to_16_Towns_List.  1 2060 1 {MENU_BASE + MENU_OA_16TOWNS}  . ")
    for s_idx, sco_base in enumerate(sub_scos):
        s_code = SCENE_BASE + scene_id_map[sco_base]
        s_title = f"{s_idx+1}._Explore_{subscene_names[s_idx]}"
        opts.append(f" mno_oa_tsub_{t_id}_{s_idx+1}  0  {s_title}  4 1304 1 {cur_menu_code} 1911 1 {MT_LEAD_CHARGE} 1910 1 {s_code} 2048 0  . ")
    menu_str = (
        f"menu_oa_town_{i+1}_sub 0 {t_disp}:_Select_a_subscene_to_enter_and_inspect. none 0 {len(opts)}\n"
        + "".join(opts) + "\n"
    )
    new_menus.append(menu_str)

# --- Menu 292: 14 Castles List ---
m14_opts = []
m14_opts.append(f" mno_oa_cas_back  0  Back_to_Unimplemented_Scenes_Menu.  1 2060 1 {menu_unimp_code}  . ")
for i, (c_id, c_disp, *_) in enumerate(CASTLES):
    c_menu_code = MENU_BASE + MENU_CASTLE_SUBS[i]
    m14_opts.append(f" mno_oa_cas_{i+1}  0  {c_disp}  1 2060 1 {c_menu_code}  . ")

m14_menu = (
    f"menu_oa_14castles_list 0 1860s_14_Independent_Fortresses_&_Castles:_Select_a_fortress_to_inspect_its_siege_lines_and_interior_halls. none 0 {len(m14_opts)}\n"
    + "".join(m14_opts) + "\n"
)
new_menus.append(m14_menu)

# --- Menus 293..306: 14 Castle Submenus ---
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
    opts.append(f" mno_oa_csub_back_{c_id}  0  Back_to_14_Castles_List.  1 2060 1 {MENU_BASE + MENU_OA_14CASTLES}  . ")
    for s_idx, sco_base in enumerate(sub_scos):
        s_code = SCENE_BASE + scene_id_map[sco_base]
        s_title = f"{s_idx+1}._Enter_{cas_sub_labels[s_idx]}"
        opts.append(f" mno_oa_csub_{c_id}_{s_idx+1}  0  {s_title}  4 1304 1 {cur_menu_code} 1911 1 {MT_LEAD_CHARGE} 1910 1 {s_code} 2048 0  . ")
    menu_str = (
        f"menu_oa_castle_{i+1}_sub 0 {c_disp}:_Select_a_fortification_area_to_inspect. none 0 {len(opts)}\n"
        + "".join(opts) + "\n"
    )
    new_menus.append(menu_str)

# --- Menus 307..314: 8 Villages Paged Menus ---
for p_idx, (p_start, p_end) in enumerate(vil_page_slices):
    p_num = p_idx + 1
    cur_menu_idx = MENU_VILLAGE_PAGES[p_idx]
    cur_menu_code = MENU_BASE + cur_menu_idx
    p_items = VILLAGES[p_start:p_end]
    opts = []
    
    opts.append(f" mno_oa_vil_back_{p_num}  0  Back_to_Unimplemented_Scenes_Menu.  1 2060 1 {menu_unimp_code}  . ")
    if p_idx > 0:
        prev_menu_code = MENU_BASE + MENU_VILLAGE_PAGES[p_idx - 1]
        opts.append(f" mno_oa_vil_prev_{p_num}  0  Previous_Page_(Villages_&_Camps)...  1 2060 1 {prev_menu_code}  . ")
    if p_idx < len(vil_page_slices) - 1:
        next_menu_code = MENU_BASE + MENU_VILLAGE_PAGES[p_idx + 1]
        opts.append(f" mno_oa_vil_next_{p_num}  0  Next_Page_(Villages_&_Camps)...  1 2060 1 {next_menu_code}  . ")
    
    for v_idx, (sco_base, v_disp) in enumerate(p_items):
        global_v_idx = p_start + v_idx + 1
        s_code = SCENE_BASE + scene_id_map[sco_base]
        opts.append(f" mno_oa_vil_{global_v_idx}  0  {v_disp}  4 1304 1 {cur_menu_code} 1911 1 {MT_LEAD_CHARGE} 1910 1 {s_code} 2048 0  . ")
    
    menu_str = (
        f"menu_oa_villages_p{p_num} 0 1860s_71_Independent_Villages_&_Camps_(Page_{p_num}_of_{NUM_VIL_PAGES}):_Select_a_rural_settlement_or_native_camp_to_explore. none 0 {len(opts)}\n"
        + "".join(opts) + "\n"
    )
    new_menus.append(menu_str)

# --- Menu 315: Quick Battles & Multiplayer ---
cur_menu_code = MENU_BASE + MENU_OA_QB_MULTI
qb_opts = []
qb_opts.append(f" mno_oa_qb_back  0  Back_to_Unimplemented_Scenes_Menu.  1 2060 1 {menu_unimp_code}  . ")
for q_idx, (sco_base, q_disp) in enumerate(QB_MULTI):
    s_code = SCENE_BASE + scene_id_map[sco_base]
    qb_opts.append(f" mno_oa_qb_{q_idx+1}  0  {q_disp}  4 1304 1 {cur_menu_code} 1911 1 {MT_LEAD_CHARGE} 1910 1 {s_code} 2048 0  . ")

qb_menu = (
    f"menu_oa_qb_multi_list 0 1860s_Quick_Battles_&_Multiplayer_Scenes:_Explore_15_tactical_skirmishes_and_epic_multiplayer_battlegrounds. none 0 {len(qb_opts)}\n"
    + "".join(qb_opts) + "\n"
)
new_menus.append(qb_menu)

# Update menu_unimplemented_scenes (Index 267) to jump to the 4 categories
menu_267_idx = -1
for i, l in enumerate(clean_menus):
    if l.startswith("menu_unimplemented_scenes "):
        menu_267_idx = i
        break
assert menu_267_idx != -1

# Restore ALL categories in Menu 267:
# 1-4: Original Western Easter Eggs, Ghost Towns, Props Showrooms, Native Calradia Remnants
# 5-10: 1860s Hidden P1, Hidden P2, 16 Towns, 14 Castles, 71 Villages, Quick Battles & MP
# 11: Back to Camp Menu
opt_western = f" mno_unimp_sec_western  0  1._Western_Secret_&_Easter_Egg_Scenes_(14_Locations)...  1 2060 1 {MENU_BASE + 268}  . "
opt_ghost   = f" mno_unimp_sec_ghost    0  2._Ghost_Towns_(Town_9_-_Town_17,_8_Subscenes_each)...  1 2060 1 {MENU_BASE + 269}  . "
opt_props   = f" mno_unimp_sec_props    0  3._Unused_Props_Showrooms_(Gallery_A_&_B_-_45_Items)...  1 2060 1 {MENU_BASE + 271}  . "
opt_native  = f" mno_unimp_sec_native   0  4._Native_Calradia_Remnants_(Calradia_Tavern,_Village,_Dev_Tests)...  1 2060 1 {MENU_BASE + 272}  . "
opt_p1      = f" mno_oa_p1              0  5._1860s_Hidden_Scenes_Part_1_(Battlefields_&_Frontier)  1 2060 1 {MENU_BASE + 273}  . "
opt_p2      = f" mno_oa_p2              0  6._1860s_Hidden_Scenes_Part_2_(Trenches_&_Bandit_Lairs)  1 2060 1 {MENU_BASE + 274}  . "
opt_16t     = f" mno_oa_16t             0  7._1860s_Reorganized_16_Cultural_Towns_(8_Subscenes_each)  1 2060 1 {MENU_BASE + MENU_OA_16TOWNS}  . "
opt_14c     = f" mno_oa_14c             0  8._1860s_14_Independent_Fortresses_&_Castles_(3_Subscenes_each)  1 2060 1 {MENU_BASE + MENU_OA_14CASTLES}  . "
opt_71v     = f" mno_oa_71v             0  9._1860s_71_Independent_Villages_&_Camps_(8-Page_Catalog)  1 2060 1 {MENU_BASE + MENU_VILLAGE_PAGES[0]}  . "
opt_qb      = f" mno_oa_qb              0  10._1860s_Quick_Battles_&_Multiplayer_Scenes_(15_Battlegrounds)  1 2060 1 {MENU_BASE + MENU_OA_QB_MULTI}  . "
opt_back    = f" mno_unimplemented_scenes_back  0  Back_to_Camp_Menu.  1 2060 1 {MENU_BASE + 4}  . "

all_267_opts = [
    opt_western, opt_ghost, opt_props, opt_native,
    opt_p1, opt_p2, opt_16t, opt_14c, opt_71v, opt_qb,
    opt_back
]
clean_menus[menu_267_idx] = (
    f"menu_unimplemented_scenes 0 Unimplemented_Scenes_&_Developer_Showroom:_Explore_all_hidden_Western_locations,_ghost_towns,_native_remnants_and_1860s_assets. none 0 {len(all_267_opts)}\n"
)
clean_menus[menu_267_idx + 1] = "".join(all_267_opts) + "\n"

clean_menus.extend(new_menus)

with open(f"{ULT}/menus.txt", "w", encoding="utf-8") as f:
    f.writelines(clean_menus)
with open(f"{REPO}/menus.txt", "w", encoding="utf-8") as f:
    f.writelines(clean_menus)

print(f"Rebuilt menus.txt: exactly {TOTAL_MENUS} menus!")
print("ALL SYSTEM FIXES APPLIED SUCCESSFULLY!")
