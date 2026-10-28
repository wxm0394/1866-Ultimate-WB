#!/usr/bin/env python3
"""Install dual native entrances (1755 Old Frontier and American Civil War) into 1866_Ultimate_WB:
1. 1755 Old Frontier: 5 Tribal Capital Towns (8 subscenes each) + 9 Native Fortresses (3 subscenes each) = 67 scenes
2. American Civil War: 4 Plains Indian Towns (8 subscenes each) + 7 Native Fortresses (3 subscenes each) = 53 scenes
Total: 25 Settlements, 120 Subscenes. No villages.
"""
import os, shutil, re

P1755 = '/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1755 Old Frontier v. 3.2'
PACW = '/home/wxm/GOG Games/Mount Blade Warband/game/Modules/The American Civil War Mod Revived'
ULT = '/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB'

SH = 56
T_SCENE = 10
T_MENU = 12
T_MT = 11

SCENE_BASE = T_SCENE << SH
MENU_BASE = T_MENU << SH
MT_LEAD_CHARGE = T_MT << SH

MENU_UNIMP = 267
menu_unimp_code = MENU_BASE + MENU_UNIMP

of_towns = [
    ('chickasaw', 'Chickasaw_(Chickasaw_Nation_Capital_-_Mississippi)', 'town_3'),
    ('cherokee', 'Cherokee_(Cherokee_Nation_Capital_-_Southern_Appalachians)', 'town_5'),
    ('choctaw', 'Choctaw_(Choctaw_Nation_Capital_-_Central_Mississippi)', 'town_15'),
    ('pickawillany', 'Pickawillany_(Miami_Nation_Capital_-_Ohio_Frontier)', 'town_7'),
    ('venango', 'Venango_(Delaware-Iroquois_Trading_Capital_-_Allegheny)', 'town_6'),
]

of_castles = [
    ('keowee', 'Keowee_(Cherokee_Lower_Towns_Citadel)', 'castle_1'),
    ('natchez', 'Natchez_(Natchez_Grand_Village_Mound_Fortress)', 'castle_9'),
    ('thronateeska', 'Thronateeska_(Flint_River_Creek_Fortress)', 'castle_14'),
    ('overhill', 'Overhill_(Overhill_Cherokee_Mountain_Redoubt)', 'castle_15'),
    ('tourima', 'Tourima_(Quapaw_Arkansas_River_Stronghold)', 'castle_16'),
    ('chicafaw', 'Chicafaw_(Chickasaw_Warrior_Defense_Palisade)', 'castle_21'),
    ('cowachitow', 'Cowachitow_(Choctaw_Border_Fortress)', 'castle_28'),
    ('etowah', 'Etowah_(Etowah_Mounds_Sacred_Fortress)', 'castle_33'),
    ('shawnoah', 'Shawnoah_(Shawnee_Nation_Ohio_Great_Town_Fort)', 'castle_35'),
]

acw_towns = [
    ('sioux_falls', 'Sioux_Falls_(Dakota_Sioux_River_Capital)', 'town_10'),
    ('omaha', 'Omaha_(Omaha_Nation_Council_Capital)', 'town_14'),
    ('oklahoma', 'Oklahoma_(Indian_Territory_Capital_Basin)', 'town_17'),
    ('wichita', 'Wichita_(Wichita_Nation_Plains_Capital)', 'town_18'),
]

acw_castles = [
    ('tulsa', 'Tulsa_(Muscogee_Creek_Arkansas_River_Fort)', 'castle_2'),
    ('caddo', 'Caddo_(Caddo_Confederation_Fortress)', 'castle_7'),
    ('sand_hills', 'Sand_Hills_(Cheyenne-Arapaho_Plains_Redoubt)', 'castle_17'),
    ('council_bluffs', 'Council_Bluffs_(Historic_Tribal_Council_Bluff)', 'castle_22'),
    ('wood_lake', 'Wood_Lake_(Dakota_Sioux_Wood_Lake_Fortress)', 'castle_30'),
    ('kiowa_red_hills', 'Kiowa_Red_Hills_(Kiowa_Red_Hills_Stronghold)', 'castle_38'),
    ('muskogee', 'Muskogee_(Muscogee_Creek_National_Redoubt)', 'castle_40'),
]

subscenes_town = ['center', 'castle', 'tavern', 'store', 'arena', 'prison', 'walls', 'alley']
subscenes_castle = ['exterior', 'interior', 'prison']

town_subscene_titles = [
    'Town_Center_(Council_Grounds_&_Settlement)',
    'Hall_of_Assembly_/_Chief's_Lodge',
    'Trading_Post_&_Saloon',
    'General_Merchant_Store',
    'Warrior_Training_Ground_&_Arena',
    'Stockade_Jail_&_Prison',
    'Palisade_Walls_&_Siege_Ramparts',
    'Alleyways_&_Outskirts'
]

castle_sub_titles = [
    'Exterior_Siege_Position_&_Ramparts',
    'Keep_Great_Hall_&_Council_Post',
    'Fortress_Dungeon_&_Holding_Cells'
]

def load_source_scenes(path):
    scns = {}
    with open(path, 'r', encoding='latin-1') as f:
        lines = f.readlines()
    i = 2
    while i < len(lines):
        l = lines[i].strip()
        if l.startswith('scn_'):
            sname = l.split()[0]
            scns[sname] = (lines[i], lines[i+1], lines[i+2], lines[i+3])
            i += 4
        else:
            i += 1
    return scns

def main():
    src_1755 = load_source_scenes(f'{P1755}/scenes.txt')
    src_acw = load_source_scenes(f'{PACW}/scenes.txt')

    with open(f'{ULT}/scenes.txt', 'r', encoding='latin-1') as f:
        ult_scenes_content = f.read()

    ult_outers = set(re.findall(r'^\s*([a-zA-Z0-9_]+)\s*$', ult_scenes_content, re.MULTILINE))
    ult_outers = {x for x in ult_outers if 'outer' in x or 'terrain' in x or x == 'none'}

    scenes_to_add = []
    for tid, tdisp, base in of_towns:
        for sub in subscenes_town:
            new_id = f'of1755_town_{tid}_{sub}'
            src_scn = f'scn_{base}_{sub}'
            src_sco = f'{src_scn}.sco'
            scenes_to_add.append((new_id, '1755', P1755, src_1755, src_scn, src_sco))

    for cid, cdisp, base in of_castles:
        for sub in subscenes_castle:
            new_id = f'of1755_castle_{cid}_{sub}'
            src_scn = f'scn_{base}_{sub}'
            src_sco = f'{src_scn}.sco'
            scenes_to_add.append((new_id, '1755', P1755, src_1755, src_scn, src_sco))

    for tid, tdisp, base in acw_towns:
        for sub in subscenes_town:
            new_id = f'acw_town_{tid}_{sub}'
            src_scn = f'scn_{base}_{sub}'
            src_sco = f'{src_scn}.sco'
            scenes_to_add.append((new_id, 'ACW', PACW, src_acw, src_scn, src_sco))

    for cid, cdisp, base in acw_castles:
        for sub in subscenes_castle:
            new_id = f'acw_castle_{cid}_{sub}'
            src_scn = f'scn_{base}_{sub}'
            src_sco = f'{src_scn}.sco'
            scenes_to_add.append((new_id, 'ACW', PACW, src_acw, src_scn, src_sco))

    print(f'Total scenes to add: {len(scenes_to_add)}')

    with open(f'{ULT}/scenes.txt', 'r', encoding='latin-1') as f:
        ult_scenes_lines = f.readlines()

    curr_scene_count = int(ult_scenes_lines[1].strip())
    start_scene_idx = curr_scene_count
    scene_id_map = {}
    new_scene_blocks = []
    copied_sco = 0

    for idx, (new_id, mod_label, src_dir, src_dict, src_scn, src_sco) in enumerate(scenes_to_add):
        s_idx = start_scene_idx + idx
        scene_id_map[new_id] = s_idx
        
        src_file = f'{src_dir}/SceneObj/{src_sco}'
        dst_file = f'{ULT}/SceneObj/scn_{new_id}.sco'
        if os.path.exists(src_file) and not os.path.exists(dst_file):
            shutil.copy2(src_file, dst_file)
            copied_sco += 1
            
        src_rec = src_dict.get(src_scn)
        line0_parts = src_rec[0].strip().split()
        outer = src_rec[3].strip()
        if outer not in ult_outers:
            outer = 'outer_terrain_plain'
            
        line0 = f'scn_{new_id} {new_id} ' + ' '.join(line0_parts[2:]) + ' 
'
        block = line0 + '  0 
  0 
 ' + outer + ' 
'
        new_scene_blocks.append(block)

    print(f'Ensured {copied_sco} SCO files copied.')

if __name__ == '__main__':
    main()
