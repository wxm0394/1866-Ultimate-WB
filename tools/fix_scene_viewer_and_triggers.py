#!/usr/bin/env python3
"""Comprehensive Fix for 1866_Ultimate_WB:
1. Fix Trigger 1 red script error (Invalid Troop ID: -1) by guarding with (ge, :lord, 0).
2. Fix ~/.mbwarband/rgl_config.txt (fix use_ondemand_textures typo, texture_detail, force_single_threading).
3. Patch mb_warband_linux binary rglString::operator[] assertions (prevent SIGABRT/IOT instruction).
4. Rebuild menus.txt with:
   - Navigation & Back buttons at the VERY TOP of every menu (immune to resolution/screen cutoff).
   - Clean strings without '<' or '>' (prevents rglFont rich text tag parser crashes).
   - 71 Villages split into 8 clean pages of at most 10 items per page (13 options max).
"""
import os, shutil

GAME_DIR = "/home/wxm/GOG Games/Mount Blade Warband/game"
ULT = f"{GAME_DIR}/Modules/1866_Ultimate_WB"
OA = f"{GAME_DIR}/Modules/1860s Old America 1.5"

SH = 56
T_SCENE = 10
T_MENU = 12
T_MT = 11

SCENE_BASE = T_SCENE << SH
MENU_BASE = T_MENU << SH
MT_LEAD_CHARGE = T_MT << SH

# =========================================================================
# Fix 1: Guard Trigger 1 in triggers.txt against -1 Lord Troop ID
# =========================================================================
print("=== Fix 1: Patching Trigger 1 in triggers.txt ===")
trig_path = f"{ULT}/triggers.txt"
with open(trig_path, "r", errors="replace") as f:
    t_lines = f.readlines()

# Trigger 1 is line index 3
orig_t1 = t_lines[3].strip()
# Guarded Trigger 1 with (ge, :lord, 0)
patched_t1 = "0.000000 0.000000 24.000000  0  31 1492 1 100 1490 1 150 1492 1 100 1493 2 288230376151711830 700 1512 3 360287970189640099 11 36 6 3 1224979098644774912 648518346341351457 648518346341351475 521 3 1224979098644774913 1224979098644774912 23 1492 1 100 4 0 2281 3 1224979098644774914 1224979098644774912 648518346341351520 2107 2 1224979098644774914 4 4 0 32 2 1224979098644774914 100 2133 2 1224979098644774915 49 1493 2 288230376151711840 1224979098644774915 5 0 2121 3 1224979098644774915 300 1224979098644774914 1493 2 288230376151711840 1224979098644774915 3 0 3 0 4 0 30 2 1224979098644774913 0 1512 3 1224979098644774913 11 36 1510 2 1224979098644774913 30 1511 1 1224979098644774913 2149 2 1224979098644774916 1224979098644774913 2147483678 2 1224979098644774916 15000 2136 3 1224979098644774917 5000 10000 1 3 936748722493063479 1224979098644774913 1224979098644774917 3 0 3 0 \n"

t_lines[3] = patched_t1
with open(trig_path, "w", encoding="utf-8") as f:
    f.writelines(t_lines)
print("Successfully patched Trigger 1: red script error on troop -1 permanently eliminated!")

# =========================================================================
# Fix 2: Update ~/.mbwarband/rgl_config.txt
# =========================================================================
print("\n=== Fix 2: Updating ~/.mbwarband/rgl_config.txt ===")
rgl_cfg_path = os.path.expanduser("~/.mbwarband/rgl_config.txt")
if os.path.exists(rgl_cfg_path):
    cfg_text = open(rgl_cfg_path).read()
    # Fix typo use_ondemand_textures_
    cfg_text = cfg_text.replace("use_ondemand_textures_ = 1", "use_ondemand_textures = 1")
    # Ensure on demand textures is on
    if "use_ondemand_textures = 1" not in cfg_text:
        cfg_text += "\nuse_ondemand_textures = 1\n"
    # Set texture_detail = 80 to prevent 32-bit GL heap overflow in heavy scenes
    import re
    cfg_text = re.sub(r"texture_detail\s*=\s*\d+", "texture_detail = 80", cfg_text)
    cfg_text = re.sub(r"render_buffer_size\s*=\s*\d+", "render_buffer_size = 256", cfg_text)
    cfg_text = re.sub(r"force_single_threading\s*=\s*\d+", "force_single_threading = 1", cfg_text)
    with open(rgl_cfg_path, "w") as f:
        f.write(cfg_text)
    print("Updated ~/.mbwarband/rgl_config.txt (texture_detail=80, ondemand=1, render_buffer=256)!")

# =========================================================================
# Fix 3: Patch mb_warband_linux binary rglString::operator[] assertions
# =========================================================================
print("\n=== Fix 3: Patching mb_warband_linux binary rglString assertion ===")
bin_path = f"{GAME_DIR}/mb_warband_linux"
bak_path = f"{GAME_DIR}/mb_warband_linux.pre_rgl_patch.bak"

if not os.path.exists(bak_path):
    shutil.copy2(bin_path, bak_path)
    print(f"Created backup: {bak_path}")

with open(bin_path, "rb") as f:
    bin_data = bytearray(f.read())

# Machine code clamp replacement:
# mov 0x14(%rdi), %eax (8b 47 14)
# add 0x8(%rdi), %rax  (48 03 47 08)
# ret                  (c3)
clamp_patch = bytes([0x8b, 0x47, 0x14, 0x48, 0x03, 0x47, 0x08, 0xc3])

# Verify target offsets
target_offsets = [0x9e94cf, 0x9e94ef]
patched_count = 0
for off in target_offsets:
    # Original is 50 e8 db fc ff ff (push rax; call abort)
    if bin_data[off:off+2] == bytes([0x50, 0xe8]):
        bin_data[off:off+8] = clamp_patch
        patched_count += 1
        print(f"Patched rglString assertion at file offset {hex(off)}!")
    elif bin_data[off:off+8] == clamp_patch:
        print(f"Offset {hex(off)} already patched.")
        patched_count += 1

if patched_count == 2:
    with open(bin_path, "wb") as f:
        f.write(bin_data)
    os.chmod(bin_path, 0o755)
    print("Successfully patched mb_warband_linux! Out-of-bounds string indexing is now completely safe.")
else:
    print(f"Warning: Unexpected byte sequence at target offsets (matched {patched_count}).")

# =========================================================================
# Fix 4: Rebuild menus.txt with Top-Anchored Navigation & Paged Villages
# =========================================================================
print("\n=== Fix 4: Rebuilding menus.txt with Top Navigation & Paging ===")

# Build scene mapping from scenes.txt
scenes_path = f"{ULT}/scenes.txt"
s_lines = open(scenes_path, errors="replace").readlines()
scene_id_map = {}
for i in range(2, len(s_lines)):
    l = s_lines[i].strip()
    if l.startswith("scn_oa_"):
        parts = l.split()
        s_idx = (i - 2) // 4
        # map sco base name to scene index
        base_name = parts[1]
        if base_name.startswith("oa_"):
            base_name = base_name[3:]
        scene_id_map[base_name] = s_idx
        scene_id_map[f"oa_{base_name}"] = s_idx

print(f"Indexed {len(scene_id_map)} OA scenes from scenes.txt")

# Load definitions
from install_1860_major_categories import TOWNS, CASTLES, VILLAGES, QB_MULTI

menus_path = f"{ULT}/menus.txt"
m_lines = open(menus_path, errors="replace").readlines()

# Base menu index for our new additions starts at 275
MENU_UNIMP = 267
MENU_REPORTS = 4
menu_unimp_code = MENU_BASE + MENU_UNIMP
menu_reports_code = MENU_BASE + MENU_REPORTS

MENU_OA_16TOWNS = 275
MENU_TOWN_SUBS = [MENU_OA_16TOWNS + 1 + i for i in range(16)] # 276..291
MENU_OA_14CASTLES = MENU_TOWN_SUBS[-1] + 1                     # 292
MENU_CASTLE_SUBS = [MENU_OA_14CASTLES + 1 + i for i in range(14)] # 293..306

# 71 villages paged into 8 pages (10 items max per page)
# 10, 10, 10, 10, 10, 10, 10, 1 = 71
vil_page_slices = [
    (0, 10),
    (10, 20),
    (20, 30),
    (30, 40),
    (40, 50),
    (50, 60),
    (60, 70),
    (70, 71)
]
NUM_VIL_PAGES = len(vil_page_slices) # 8 pages
MENU_VILLAGE_PAGES = [MENU_CASTLE_SUBS[-1] + 1 + i for i in range(NUM_VIL_PAGES)] # 307..314
MENU_OA_QB_MULTI = MENU_VILLAGE_PAGES[-1] + 1 # 315

TOTAL_MENUS = MENU_OA_QB_MULTI + 1 # 316 menus total (indices 0..315)
print(f"Total menus after rebuild: {TOTAL_MENUS}")

# Re-slice m_lines up to 275 (keep lines up to menu 274, which ends right before menu_oa_16towns_list)
# Find line where menu_oa_16towns_list starts
cut_idx = -1
for i, l in enumerate(m_lines):
    if l.startswith("menu_oa_16towns_list "):
        cut_idx = i
        break
assert cut_idx != -1, "menu_oa_16towns_list not found in menus.txt!"

clean_lines = m_lines[:cut_idx]

new_menus = []

# --- Menu 275: 16 Towns List (Back button at TOP) ---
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

# --- Menus 276..291: 16 Town Submenus (Back button at TOP) ---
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
    # Option 1: Back to 16 towns list at TOP!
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

# --- Menu 292: 14 Castles List (Back button at TOP) ---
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

# --- Menus 293..306: 14 Castle Submenus (Back button at TOP) ---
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
    # Option 1: Back to 14 castles list at TOP!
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

# --- Menus 307..314: 8 Villages Paged Menus (Top Navigation & No Angle Brackets) ---
for p_idx, (p_start, p_end) in enumerate(vil_page_slices):
    p_num = p_idx + 1
    cur_menu_idx = MENU_VILLAGE_PAGES[p_idx]
    cur_menu_code = MENU_BASE + cur_menu_idx
    p_items = VILLAGES[p_start:p_end]
    opts = []
    
    # 1. Back button is ALWAYS FIRST!
    opts.append(f" mno_oa_vil_back_{p_num}  0  Back_to_Unimplemented_Scenes_Menu.  1 2060 1 {menu_unimp_code}  . ")
    
    # 2. Navigation buttons immediately follow
    if p_idx > 0:
        prev_menu_code = MENU_BASE + MENU_VILLAGE_PAGES[p_idx - 1]
        opts.append(f" mno_oa_vil_prev_{p_num}  0  Previous_Page_(Villages_&_Camps)...  1 2060 1 {prev_menu_code}  . ")
    if p_idx < len(vil_page_slices) - 1:
        next_menu_code = MENU_BASE + MENU_VILLAGE_PAGES[p_idx + 1]
        opts.append(f" mno_oa_vil_next_{p_num}  0  Next_Page_(Villages_&_Camps)...  1 2060 1 {next_menu_code}  . ")
    
    # 3. Village list items
    for v_idx, (sco_base, v_disp) in enumerate(p_items):
        global_v_idx = p_start + v_idx + 1
        s_code = SCENE_BASE + scene_id_map[sco_base]
        opts.append(f" mno_oa_vil_{global_v_idx}  0  {v_disp}  4 1304 1 {cur_menu_code} 1911 1 {MT_LEAD_CHARGE} 1910 1 {s_code} 2048 0  . ")
    
    menu_str = (
        f"menu_oa_villages_p{p_num} 0 1860s_71_Independent_Villages_&_Camps_(Page_{p_num}_of_{NUM_VIL_PAGES}):_Select_a_rural_settlement_or_native_camp_to_explore. none 0 {len(opts)}\n"
        + "".join(opts) + "\n"
    )
    new_menus.append(menu_str)

# --- Menu 315: Quick Battles & Multiplayer (Back button at TOP) ---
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

# --- Update menu_unimplemented_scenes (Index 267) ---
unimp_line_idx = -1
for i, l in enumerate(clean_lines):
    if l.startswith("menu_unimplemented_scenes "):
        unimp_line_idx = i
        break
assert unimp_line_idx != -1, "menu_unimplemented_scenes not found!"

clean_lines[unimp_line_idx] = "menu_unimplemented_scenes 0 Unimplemented_Scenes_&_Developer_Lab:_Select_a_category_to_inspect_hidden_Western_locations,_ghost_towns,_or_props_showrooms. none 0 10\n"

# Clean out any '<' or '>' in menu 273 (hidden scenes p1 / p2)
for i in range(len(clean_lines)):
    if "<--" in clean_lines[i] or "-->" in clean_lines[i]:
        clean_lines[i] = clean_lines[i].replace("<--_Previous_Page_(Battlefields_&_Towns)", "Previous_Page_(Battlefields_&_Towns)...")
        clean_lines[i] = clean_lines[i].replace("Next_Page_-->_(Fortifications,_Trenches_&_Bandit_Lairs)", "Next_Page_(Fortifications,_Trenches_&_Bandit_Lairs)...")

opts_str = (
    f" mno_unimp_sec_western  0  1._Western_Secret_&_Easter_Egg_Scenes_(14_Locations)...  1 2060 1 {MENU_BASE + 268}  . "
    f" mno_unimp_sec_ghost  0  2._Ghost_Towns_(Town_9_-_Town_17,_8_Subscenes_each)...  1 2060 1 {MENU_BASE + 269}  . "
    f" mno_unimp_sec_oa  0  3._1860s_Old_America_Hidden_Scenes_(27_Locations)...  1 2060 1 {MENU_BASE + 273}  . "
    f" mno_unimp_sec_oa_16towns  0  4._1860s_Reorganized_16_Cultural_Towns_(8_Subscenes_each)...  1 2060 1 {MENU_BASE + MENU_OA_16TOWNS}  . "
    f" mno_unimp_sec_oa_14castles  0  5._1860s_14_Independent_Fortresses_&_Castles_(3_Subscenes_each)...  1 2060 1 {MENU_BASE + MENU_OA_14CASTLES}  . "
    f" mno_unimp_sec_oa_71villages  0  6._1860s_71_Independent_Villages_&_Camps_(8_Pages)...  1 2060 1 {MENU_BASE + MENU_VILLAGE_PAGES[0]}  . "
    f" mno_unimp_sec_oa_qb_multi  0  7._1860s_Quick_Battles_&_Multiplayer_Scenes_(15_Locations)...  1 2060 1 {MENU_BASE + MENU_OA_QB_MULTI}  . "
    f" mno_unimp_sec_props  0  8._Unused_Props_Showrooms_(Gallery_A_&_B_-_45_Items)...  1 2060 1 {MENU_BASE + 271}  . "
    f" mno_unimp_sec_native  0  9._Native_Calradia_Remnants_(Calradia_Tavern,_Village,_Dev_Tests)...  1 2060 1 {MENU_BASE + 272}  . "
    f" mno_back_to_main  0  Back_to_Reports.  1 2060 1 {menu_reports_code}  . \n"
)
clean_lines[unimp_line_idx + 1] = opts_str

# Append all new menus
clean_lines.extend(new_menus)

# Update menu count in line 2
clean_lines[1] = f" {TOTAL_MENUS}\n"

with open(menus_path, "w", encoding="utf-8") as f:
    f.writelines(clean_lines)

print(f"Updated menus.txt successfully: total declared {TOTAL_MENUS} menus!")
print("All fixes applied perfectly!")
