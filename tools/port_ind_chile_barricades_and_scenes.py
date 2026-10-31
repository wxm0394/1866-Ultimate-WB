#!/usr/bin/env python3
"""
Port IND_CHILE_5 Barricades & Covers assets and the 4 Master Historical Battlefields
into 1866 Ultimate Reboot:
  1. Barricades & Covers BRF + Scene BRFs (casas, muros, etc.)
  2. Sanitized 1866_ind_chile_materials.brf (CommonRes shaders, Linux OpenGL safe)
  3. All needed DDS textures synced with exact casing.
  4. 100 Scene Props registered in module_scene_props.py.
  5. Historical scenes registered in module_scenes.py.
  6. SCO files copied and prop indices remapped to 1866 scene_props.txt.
  7. Sub-category menu mnu_ind_chile_scenes registered in module_game_menus.py.
"""
import os
import shutil
import struct
import sys

sys.path.append("/home/wxm/.config/blender/4.0/scripts/addons")
import blender_warband_sco as bw

IND = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/IND_CHILE_5"
REPO = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
ULT = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"
MS = os.path.join(REPO, "ModuleSystem")

# 100 target props
BARRICADE_PROPS = [
    'spr_barricada1', 'spr_barricada1_destruida', 'spr_reducto_centro', 'spr_reducto2_centro',
    'spr_reducto_centro_destruido', 'spr_reducto_centro_destruido2', 'spr_reducto2_centro_destruido2',
    'spr_reducto_esq', 'spr_reducto_fin', 'spr_sacos_apilados', 'spr_sacos_apilados2', 'spr_sacos_apilados3',
    'spr_sacos_destruidos', 'spr_sacos_destruidos2', 'spr_sacos_destruidos3', 'spr_tabla'
]

SCENE_MISSING_PROPS = [
    'spr_asedio_artilleria', 'spr_asedio_artilleria2', 'spr_asedio_artilleria3', 'spr_asedio_gravilla',
    'spr_asedio_trinchera_mimbre', 'spr_asedio_trinchera_mimbre1', 'spr_asedio_trinchera_mimbre4',
    'spr_barraca4', 'spr_barril_de_polvora', 'spr_caja', 'spr_caja_destruida', 'spr_casa_gc', 'spr_casa_ge',
    'spr_casa_taberna', 'spr_casona2_chica1', 'spr_casona2_chica1B', 'spr_casona3_larga4', 'spr_casonaL',
    'spr_casonaL2', 'spr_casonaL2B', 'spr_casonaL3', 'spr_casonaL4', 'spr_casonaL5', 'spr_casona_2piso4',
    'spr_casona_talca', 'spr_casona_velasco_plano2', 'spr_casona_velasco_plano3', 'spr_casona_velazco_ampliacion',
    'spr_cerco_maderaA', 'spr_escombros2', 'spr_escombros3', 'spr_escombros4', 'spr_escombros5',
    'spr_escombros6', 'spr_escombros7', 'spr_explosion_falsa', 'spr_explosion_falsa2', 'spr_explosion_falsa3',
    'spr_explosion_falsa4', 'spr_explosion_falsa5', 'spr_explosion_falsa6', 'spr_fake_edificio1',
    'spr_fake_edificio1B_x3', 'spr_fake_edificio1C_x3', 'spr_fake_edificio1_x1', 'spr_fake_edificio1_x2',
    'spr_fake_edificio1_x3', 'spr_fake_edificio2', 'spr_fake_edificio2_x1', 'spr_fake_edificio3',
    'spr_fake_edificio3_x2', 'spr_fake_edificio4', 'spr_fake_edificio4_x2', 'spr_iglesia', 'spr_iglesia1',
    'spr_iglesia4', 'spr_letrero_taverna', 'spr_letrero_tienda', 'spr_mesa_ado1', 'spr_muro_chico_g',
    'spr_muro_largo_d', 'spr_muro_largo_e', 'spr_muro_largo_g', 'spr_muro_largo_h', 'spr_muro_largo_i',
    'spr_muro_largo_p', 'spr_muro_techado1B', 'spr_muro_techado4B', 'spr_nuevo_muro_grande_1B',
    'spr_nuevo_sp_cannon_3lb', 'spr_nuevo_sp_cannon_3lb2', 'spr_pabellon_ch', 'spr_pabellon_solo',
    'spr_porton_carcel', 'spr_puerta2', 'spr_rejas_carcel', 'spr_sp_cannon_3lb_pile',
    'spr_sp_cannon_3lb_pile_no', 'spr_tienda_rancagua', 'spr_torre_iglesia', 'spr_torre_iglesia1',
    'spr_torre_iglesia_nueva1', 'spr_water', 'spr_water_puerta'
]

ALL_TARGET_PROPS = sorted(set(BARRICADE_PROPS + SCENE_MISSING_PROPS))

RESOURCE_BRFS_TO_COPY = [
    "barricadas.brf", "casas.brf", "casas2.brf", "casas3.brf", "muros.brf",
    "nuevos_edificios.brf", "ado_wood_props.brf", "NW_objects1.brf",
    "objetosV41.brf", "fornituras.brf", "artillery.brf", "armas_de_fuego_blancas.brf",
    "banners3.brf", "misc_a.brf", "nuevos_objetos.brf"
]

HISTORICAL_SCENES = [
    ("bt_rancagua", "scn_bt_rancagua.sco", "0x00000000300005000006cd3b0000780800005c67000030db", "outer_terrain_plain"),
    ("bt_toma_de_talca", "scn_bt_toma_de_talca.sco", "0x0000000030024e108003fd0100007bd300006c31000061aa", "outer_terrain_steppe"),
    ("bt_chacabuco", "scn_bt_chacabuco.sco", "0x00000000200005000006653b0000780800005c67000030db", "outer_terrain_steppe"),
    ("island", "scn_island.sco", "0x00000000200005000006cd3b0000780800005c67000030db", "outer_terrain_plain"),
    ("bt_cancharayada", "scn_bt_cancharayada.sco", "0x00000000200005000006cd3b0000780800005c67000030db", "outer_terrain_plain2"),
    ("bt_maipu", "scn_bt_maipu.sco", "0x00000000200005000006653b0000780800005c67000030db", "outer_terrain_steppe"),
]

def pack_tag(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack("<I", len(b)) + b

def strip_dds(tex_name: str) -> str:
    if not tex_name or tex_name.lower() == "none":
        return "none"
    if tex_name.lower().endswith(".dds"):
        return tex_name[:-4]
    return tex_name

def step1_copy_brfs():
    print("=== Step 1: Copying Resource BRFs ===")
    os.makedirs(os.path.join(REPO, "Resource"), exist_ok=True)
    os.makedirs(os.path.join(ULT, "Resource"), exist_ok=True)
    for bf in RESOURCE_BRFS_TO_COPY:
        src = os.path.join(IND, "Resource", bf)
        if os.path.exists(src):
            for d in [os.path.join(REPO, "Resource"), os.path.join(ULT, "Resource")]:
                dst = os.path.join(d, bf)
                if not os.path.exists(dst):
                    shutil.copy2(src, dst)

    # Sanitize custom DirectX Windows shaders (e.g. Swyter flag shader) in banners3.brf for Linux OpenGL
    for d in [os.path.join(REPO, "Resource"), os.path.join(ULT, "Resource")]:
        b3_path = os.path.join(d, "banners3.brf")
        if os.path.exists(b3_path):
            with open(b3_path, "rb") as f:
                bdata = f.read()
            old_str = b"standart_shader_bump_nospec_high_swy_flag"
            new_str = b"standart_shader_bump_nospec_high"
            old_pat = struct.pack("<I", len(old_str)) + old_str
            new_pat = struct.pack("<I", len(new_str)) + new_str
            if old_pat in bdata:
                bdata = bdata.replace(old_pat, new_pat)
                with open(b3_path, "wb") as f:
                    f.write(bdata)
                print("  [OK] Sanitized banners3.brf shader to standart_shader_bump_nospec_high for Linux Native.")
            print(f"  [OK] Copied {bf} ({os.path.getsize(src)//1024} KB)")

def step2_build_sanitized_materials():
    print("=== Step 2: Building Sanitized 1866_ind_chile_materials.brf ===")
    ind_res = os.path.join(IND, "Resource")
    ind_tex = os.path.join(IND, "Textures")
    ind_tex_map = {f.lower(): f for f in os.listdir(ind_tex)}

    # Scan material definitions in IND_CHILE
    ind_mat_defs = {}
    for bf in ["materiales.brf", "materiales2.brf", "materiales3.brf", "mat_armas.brf", "casas.brf"]:
        p = os.path.join(ind_res, bf)
        if not os.path.exists(p): continue
        with open(p, "rb") as f: d = f.read()
        r = bw._R(d)
        if r.tag() != "rfver ": continue
        r.u32()
        while r.o < len(r.b):
            sec = r.tag()
            if not sec or sec == "end": break
            cnt = r.u32()
            if sec == "material":
                for _ in range(cnt):
                    mn = r.tag(); fl = r.u32(); sh = r.tag()
                    da = r.tag(); db = r.tag(); bmp = r.tag(); env = r.tag(); spc = r.tag()
                    coeff = r.f32(); rgb = (r.f32(), r.f32(), r.f32())
                    ind_mat_defs[mn] = (fl, sh, da, bmp, spc, coeff, rgb)
                break
            elif sec == "texture":
                for _ in range(cnt): r.tag(); r.u32()
            else:
                break

    # Materials list needed by the 89 meshes
    needed_mats = [
      '3ventana1', 'acero', 'acero2', 'acero3', 'ado_wood_props', 'ado_wood_props_1', 'adove11',
      'adove11b', 'adove12', 'adove16', 'adove17', 'adove8', 'adove9', 'adove_46', 'adove_47',
      'adove_48', 'adove_49', 'adove_50', 'adove_51', 'adove_55', 'adove_a', 'adove_azul',
      'adove_b', 'adove_f', 'adove_h', 'adove_rojoA', 'adove_verde2', 'bala_3lb', 'brick_wall1_ext',
      'brick_wall4_ext', 'brick_wall4b', 'building_1b_alpha', 'building_alpha', 'casa_velasco_plano2',
      'casa_velasco_plano3', 'concreto', 'details_fronton_b', 'detalle_ventana', 'exterior_adove9',
      'floor_1', 'letrero_taberna', 'letrero_tienda', 'madera_elab',
      'mp_flags_rbw_shaded', 'muralla_cemento', 'objects', 'oim_tyn', 'oim_voz_b', 'pabellones',
      'pared1', 'pared_b', 'pared_c', 'pebbles', 'piso14_ext', 'piso17', 'piso19', 'piso23',
      'piso23b', 'puertas', 'puertas_int', 'roof1',
      'roof_normal', 'roof_tiles_oim1', 'socalo2', 'socalo2B', 'socaloB', 'stone_wall_8b', 'stucco_3',
      'stucco_7', 'techo_tejas', 'techo_tejas10', 'techo_tejas8', 'techo_tejas_b', 'techo_tejas_rojas',
      'techo_tejash', 'tile_whitewoshing_b', 'wall3', 'wall4', 'whitewoshing_yellow', 'wood_new5'
    ]

    textures_needed = {}
    materials_out = []

    for mn in sorted(needed_mats):
        if mn in ind_mat_defs:
            fl, sh, da, bmp, spc, coeff, rgb = ind_mat_defs[mn]
        else:
            # Fallback material definition if missing from brf
            fl, sh, da, bmp, spc, coeff, rgb = (0, "standart_shader_nobump_nospec", mn, "none", "none", 0.0, (0.0, 0.0, 0.0))

        da_clean = strip_dds(da)
        # Check if texture is in IND_CHILE/Textures
        tex_key = (da_clean + ".dds").lower()
        if tex_key in ind_tex_map:
            exact_dds = ind_tex_map[tex_key]
            exact_stem = exact_dds[:-4]
            textures_needed[exact_dds] = 0
            resolved_da = exact_stem
        else:
            resolved_da = da_clean

        # Sanitize Shaders for Linux OpenGL 32-bit:
        # Never allow skin shaders or custom DX9 shaders on static props!
        is_alpha = "alpha" in mn.lower() or "alpha" in resolved_da.lower() or (fl & 0x100)
        if is_alpha:
            sh = "agent_shader"
            fl = 0x100
        else:
            if coeff > 0.1:
                sh = "specular_shader"
            else:
                sh = "standart_shader_nobump_nospec"
            fl = 0

        materials_out.append((
            mn, fl, sh,
            resolved_da, "none", "none", "none", "none",
            coeff, rgb
        ))

    # Pack 1866_ind_chile_materials.brf
    out = bytearray()
    out += pack_tag("rfver ") + struct.pack("<I", 1)

    tex_list = sorted(textures_needed.items())
    out += pack_tag("texture") + struct.pack("<I", len(tex_list))
    for exact_dds, tflags in tex_list:
        out += pack_tag(exact_dds) + struct.pack("<I", tflags)

    out += pack_tag("material") + struct.pack("<I", len(materials_out))
    for mn, fl, sh, da, db, bmp, env, spc, coeff, rgb in materials_out:
        out += pack_tag(mn) + struct.pack("<I", fl) + pack_tag(sh)
        out += pack_tag(da) + pack_tag(db) + pack_tag(bmp) + pack_tag(env) + pack_tag(spc)
        out += struct.pack("<4f", coeff, rgb[0], rgb[1], rgb[2])

    out += pack_tag("end")
    raw_bytes = bytes(out)

    mat_brf_name = "1866_ind_chile_materials.brf"
    for d in [os.path.join(REPO, "Resource"), os.path.join(ULT, "Resource")]:
        with open(os.path.join(d, mat_brf_name), "wb") as f:
            f.write(raw_bytes)
    print(f"  [OK] Built {mat_brf_name}: {len(raw_bytes)} bytes, {len(materials_out)} sanitized materials.")

    # Sync textures
    copied_tex = 0
    for exact_dds in sorted(textures_needed.keys()):
        src_t = os.path.join(ind_tex, exact_dds)
        for dst_d in [os.path.join(REPO, "Textures"), os.path.join(ULT, "Textures")]:
            dst_t = os.path.join(dst_d, exact_dds)
            if not os.path.exists(dst_t):
                shutil.copy2(src_t, dst_t)
        copied_tex += 1
    print(f"  [OK] Synced {copied_tex} DDS textures with exact casing.")

def step3_update_module_ini():
    print("=== Step 3: Registering BRFs in module.ini ===")
    mod_ini_path = os.path.join(REPO, "module.ini")
    with open(mod_ini_path, "r", encoding="utf-8") as f:
        content = f.read()

    new_entries = ["load_module_resource = 1866_ind_chile_materials"]
    for bf in RESOURCE_BRFS_TO_COPY:
        stem = bf[:-4] if bf.endswith(".brf") else bf
        new_entries.append(f"load_module_resource = {stem}")

    added = 0
    lines = content.splitlines()
    for ne in new_entries:
        if ne not in content:
            lines.append(ne)
            added += 1

    if added > 0:
        new_content = "\n".join(lines) + "\n"
        with open(mod_ini_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        with open(os.path.join(ULT, "module.ini"), "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"  [OK] Added {added} load_module_resource entries to module.ini")
    else:
        print("  [OK] module.ini already has all entries.")

def step4_register_scene_props():
    print("=== Step 4: Registering 100 Scene Props in module_scene_props.py ===")
    ind_sp_file = os.path.join(IND, "scene_props.txt")
    ind_props = {}
    with open(ind_sp_file, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            if line.startswith("spr_"):
                p = line.split()
                ind_props[p[0]] = (p[1], p[2], p[3], p[4] if len(p) > 4 else "0")

    msp_path = os.path.join(MS, "module_scene_props.py")
    with open(msp_path, "r", encoding="utf-8") as f:
        msp_content = f.read()

    # Read existing props in module_scene_props.py
    existing_props = set()
    for line in msp_content.splitlines():
        line = line.strip()
        if line.startswith('("'):
            p_id = line[2:].split('"')[0]
            existing_props.add("spr_" + p_id)
            existing_props.add(p_id)

    props_to_append = []
    for sp_full in ALL_TARGET_PROPS:
        if sp_full in existing_props:
            continue
        short_id = sp_full[4:] if sp_full.startswith("spr_") else sp_full
        fl, bfl, mesh, bo = ind_props[sp_full]
        
        # Convert numeric flags or use 0
        sokf = "0"
        if int(fl) & 0x080000:
            sokf = "sokf_destructible"
        elif int(fl) & 0x100000:
            sokf = "sokf_moveable"
            
        entry_str = f'  ("{short_id}", {sokf}, "{mesh}", "{bo}", []),'
        props_to_append.append(entry_str)

    if props_to_append:
        # Insert before closing bracket of scene_props
        idx = msp_content.rfind("]")
        if idx != -1:
            insertion = "\n  # --- IND_CHILE_5 Barricades, Fortifications & Historical Scene Props ---\n" + "\n".join(props_to_append) + "\n"
            new_msp = msp_content[:idx] + insertion + msp_content[idx:]
            with open(msp_path, "w", encoding="utf-8") as f:
                f.write(new_msp)
            print(f"  [OK] Injected {len(props_to_append)} new scene props into module_scene_props.py")
    else:
        print("  [OK] All scene props already present in module_scene_props.py")

def step5_register_scenes():
    print("=== Step 5: Registering Historical Scenes in module_scenes.py ===")
    msc_path = os.path.join(MS, "module_scenes.py")
    with open(msc_path, "r", encoding="utf-8") as f:
        msc_content = f.read()

    scenes_to_append = []
    for scn_id, sco_fn, t_code, outer in HISTORICAL_SCENES:
        if f'("{scn_id}",' not in msc_content:
            line = f'  ("{scn_id}", sf_generate, "none", "none", (0, 0), (100, 100), -100, "{t_code}", [], [], "{outer}"),'
            scenes_to_append.append(line)

    if scenes_to_append:
        idx = msc_content.rfind("]")
        if idx != -1:
            insertion = "\n  # --- IND_CHILE_5 Historical Battlefields ---\n" + "\n".join(scenes_to_append) + "\n"
            new_msc = msc_content[:idx] + insertion + msc_content[idx:]
            with open(msc_path, "w", encoding="utf-8") as f:
                f.write(new_msc)
            print(f"  [OK] Registered {len(scenes_to_append)} historical scenes in module_scenes.py")
    else:
        print("  [OK] Historical scenes already registered in module_scenes.py")

def step6_copy_and_remap_scos():
    print("=== Step 6: Copying and Remapping SCO files ===")
    os.makedirs(os.path.join(REPO, "SceneObj"), exist_ok=True)
    os.makedirs(os.path.join(ULT, "SceneObj"), exist_ok=True)

    # Read compiled or baseline scene_props from 1866
    sp_1866_file = os.path.join(ULT, "scene_props.txt")
    if not os.path.exists(sp_1866_file):
        sp_1866_file = os.path.join(REPO, "scene_props.txt")
    
    prop_1866_map = {}
    if os.path.exists(sp_1866_file):
        with open(sp_1866_file, "r", encoding="utf-8", errors="ignore") as f:
            idx = 0
            for line in f:
                line = line.strip()
                if line.startswith("spr_"):
                    p = line.split()[0]
                    prop_1866_map[p] = idx
                    idx += 1
    print(f"  Mapped {len(prop_1866_map)} props in 1866 scene_props.txt")

    for scn_id, sco_fn, _, _ in HISTORICAL_SCENES:
        src = os.path.join(IND, "SceneObj", sco_fn)
        if not os.path.exists(src):
            print(f"  [WARN] {src} not found!")
            continue

        with open(src, "rb") as f:
            d = bytearray(f.read())

        magic, ver, num_objs = struct.unpack_from("<iii", d, 0)
        idx = 12
        remapped = 0
        for _ in range(num_objs):
            if idx >= len(d): break
            obj_type, prop_idx, flags = struct.unpack_from("<iii", d, idx)
            obj_start = idx
            idx += 12 + 48
            str_len = struct.unpack_from("<i", d, idx)[0]
            idx += 4
            s_name = ""
            if str_len > 0:
                s_name = d[idx:idx+str_len].decode('latin1', errors='ignore')
                idx += str_len
            idx += 8 + 12

            if obj_type == 0 and s_name in prop_1866_map:
                new_idx = prop_1866_map[s_name]
                struct.pack_into("<i", d, obj_start + 4, new_idx)
                remapped += 1

        dst_fn = f"scn_{scn_id}.sco"
        for d_dir in [os.path.join(REPO, "SceneObj"), os.path.join(ULT, "SceneObj")]:
            with open(os.path.join(d_dir, dst_fn), "wb") as f:
                f.write(d)
        print(f"  [OK] Saved & Remapped {dst_fn}: {len(d)//1024} KB ({remapped}/{num_objs} props indexed)")

def step7_hook_menus():
    print("=== Step 7: Hooking Menus in module_game_menus.py ===")
    mgm_path = os.path.join(MS, "module_game_menus.py")
    with open(mgm_path, "r", encoding="utf-8") as f:
        mgm_content = f.read()

    new_menu_str = '''
  ("ind_chile_scenes", 0,
   "Chile Independence War: Master Historical Battlegrounds (IND CHILE 5): Select a battleground to explore.",
   "none",
   [],
   [
     ("rancagua", [], "1. Rancagua Urban Siege (scn_bt_rancagua - 432 KB, Streets, Barricades & Church)",
     [
       (set_passage_menu, "mnu_ind_chile_scenes"),
       (set_jump_mission, "mt_town_default"),
       (jump_to_scene, "scn_bt_rancagua"),
       (change_screen_mission),
     ]),
     ("talca", [], "2. Talca Fortress Assault (scn_bt_toma_de_talca - 232 KB, Earthworks & Cannons)",
     [
       (set_passage_menu, "mnu_ind_chile_scenes"),
       (set_jump_mission, "mt_town_default"),
       (jump_to_scene, "scn_bt_toma_de_talca"),
       (change_screen_mission),
     ]),
     ("chacabuco", [], "3. Chacabuco Mountain Pass (scn_bt_chacabuco - 181 KB, Andean Canyon & Riverbed)",
     [
       (set_passage_menu, "mnu_ind_chile_scenes"),
       (set_jump_mission, "mt_town_default"),
       (jump_to_scene, "scn_bt_chacabuco"),
       (change_screen_mission),
     ]),
     ("island", [], "4. Coastal Island Fortress & Port (scn_island - 675 KB, Bastions & Pier)",
     [
       (set_passage_menu, "mnu_ind_chile_scenes"),
       (set_jump_mission, "mt_town_default"),
       (jump_to_scene, "scn_island"),
       (change_screen_mission),
     ]),
     ("cancharayada", [], "5. Cancharayada Plain Encampment (scn_bt_cancharayada - 222 KB, Night Raid)",
     [
       (set_passage_menu, "mnu_ind_chile_scenes"),
       (set_jump_mission, "mt_town_default"),
       (jump_to_scene, "scn_bt_cancharayada"),
       (change_screen_mission),
     ]),
     ("maipu", [], "6. Maipu Arid Plains (scn_bt_maipu - 163 KB, Big Battle Open Ground)",
     [
       (set_passage_menu, "mnu_ind_chile_scenes"),
       (set_jump_mission, "mt_town_default"),
       (jump_to_scene, "scn_bt_maipu"),
       (change_screen_mission),
     ]),
     ("ind_chile_back", [], "Back to Scene Viewer.",
     [
       (jump_to_menu, "mnu_unimplemented_scenes"),
     ]),
   ]
  ),
'''

    # 1. Add mnu_ind_chile_scenes if not present
    if '("ind_chile_scenes",' not in mgm_content:
        # Find position after mnu_unimplemented_scenes
        unimp_idx = mgm_content.find('("unimplemented_scenes",')
        if unimp_idx != -1:
            # Find the end of this menu record
            next_m = mgm_content.find('\n  ("', unimp_idx + 10)
            if next_m != -1:
                mgm_content = mgm_content[:next_m] + new_menu_str + mgm_content[next_m:]
                print("  [OK] Injected mnu_ind_chile_scenes into module_game_menus.py")
        else:
            # Append before closing
            idx = mgm_content.rfind("]")
            mgm_content = mgm_content[:idx] + new_menu_str + mgm_content[idx:]
            print("  [OK] Appended mnu_ind_chile_scenes")

    # 2. Add entrance into mnu_unimplemented_scenes
    opt_entrance = '''       ("ind_chile_hub", [], "13. Chile Independence: Historical Battlefields (IND CHILE 5)...",
       [
         (jump_to_menu, "mnu_ind_chile_scenes"),
       ]),
'''
    if '"ind_chile_hub"' not in mgm_content:
        target = '("acw_hub",'
        idx = mgm_content.find(target)
        if idx != -1:
            end_opt = mgm_content.find(']),', idx) + 3
            mgm_content = mgm_content[:end_opt] + "\n" + opt_entrance + mgm_content[end_opt:]
            print("  [OK] Added option 13 entrance in mnu_unimplemented_scenes")

    # 3. Add entrance into mnu_scene_access (cheat scene test)
    cheat_entrance = '''      ("scene_enter_ind_chile",
      [],
      "=== Chile Independence: Historical Battlefields (IND CHILE 5) ===",
      [
        (jump_to_menu, "mnu_ind_chile_scenes"),
      ]
      ),
'''
    if '"scene_enter_ind_chile"' not in mgm_content:
        target = '("scene_access", 0,'
        idx = mgm_content.find(target)
        if idx != -1:
            first_opt = mgm_content.find('("leave",', idx)
            if first_opt != -1:
                mgm_content = mgm_content[:first_opt] + cheat_entrance + mgm_content[first_opt:]
                print("  [OK] Added top entrance in mnu_scene_access")

    with open(mgm_path, "w", encoding="utf-8") as f:
        f.write(mgm_content)

def main():
    step1_copy_brfs()
    step2_build_sanitized_materials()
    step3_update_module_ini()
    step4_register_scene_props()
    step5_register_scenes()
    step7_hook_menus()
    # Step 6 will be run after initial compilation so prop_1866_map is up to date!
    print("=== Pipeline Step 1-5 & 7 completed. Ready for compilation and SCO remapping. ===")

if __name__ == "__main__":
    main()
