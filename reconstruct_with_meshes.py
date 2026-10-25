import sys
import os
import json
import bpy
import mathutils

# --- Configuration ---
MODULE_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
GAME_DIR = "/home/wxm/项目/1011-1866/1866_RESURRECTED.1"
JSON_PATH = os.path.join(MODULE_DIR, "SceneObj/scn_town_9_center/mission_objects.json")
ADDON_PATH = "/home/wxm/.config/blender/4.0/scripts/addons"

if ADDON_PATH not in sys.path:
    sys.path.append(ADDON_PATH)

import blender_warband_sco as bw

def parse_module_ini(module_dir):
    ini_path = os.path.join(module_dir, "module.ini")
    if not os.path.isfile(ini_path): return []
    resources = []
    with open(ini_path, 'r', encoding='cp1252', errors='replace') as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith('#'): continue
            if line.startswith('load_resource') or line.startswith('load_mod_resource'):
                parts = line.split('=')
                if len(parts) > 1: resources.append(parts[1].strip())
    return resources

def build_indices(module_dir, game_dir):
    resources = parse_module_ini(module_dir)
    mesh_to_brf, mesh_to_mat, mat_to_tex = {}, {}, {}
    search_dirs = [os.path.join(game_dir, "CommonRes"), os.path.join(game_dir, "Resource"), os.path.join(module_dir, "Resource")]
    res_map = {}
    for d in search_dirs:
        if os.path.isdir(d):
            for fn in os.listdir(d):
                if fn.lower().endswith(".brf"): res_map[os.path.splitext(fn)[0]] = os.path.join(d, fn)
    
    for res_name in resources:
        p = res_map.get(res_name)
        if p and os.path.isfile(p):
            try:
                _, mesh_mats, materials = bw.parse_brf(p, wanted=set())
                for name, mat in mesh_mats.items():
                    mesh_to_brf[name], mesh_to_mat[name] = p, mat
                mat_to_tex.update(materials)
            except Exception: pass
    return mesh_to_brf, mesh_to_mat, mat_to_tex

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def reconstruct():
    print("Starting reconstruction...")
    clear_scene()
    if not os.path.exists(JSON_PATH):
        print(f"Error: {JSON_PATH} not found."); return

    with open(JSON_PATH, 'r') as f: objs = json.load(f)
    
    # Load scene props mapping
    sp_path = os.path.join(MODULE_DIR, "scene_props.txt")
    prop_meshes = []
    if os.path.exists(sp_path):
        prop_meshes, _ = bw.parse_scene_props_txt(sp_path)

    mesh_to_brf, mesh_to_mat, mat_to_tex = build_indices(MODULE_DIR, GAME_DIR)
    tex_dirs = [os.path.join(MODULE_DIR, "Textures"), os.path.join(GAME_DIR, "Textures")]
    
    blender_meshes = {}
    # Placeholder cube
    bpy.ops.mesh.primitive_cube_add(size=1)
    cube_me = bpy.context.active_object.data
    cube_me.name = "WB_Placeholder_Cube"
    bpy.data.objects.remove(bpy.context.active_object)

    for i, o in enumerate(objs):
        wtype = o.get("type")
        orig_id = o.get("id")
        orig_str = o.get("str")
        
        mesh_name = None
        if wtype == "prop":
            if isinstance(orig_id, int) and orig_id < len(prop_meshes):
                mesh_name = prop_meshes[orig_id]
            elif orig_str:
                mesh_name = orig_str
        elif wtype == "entry":
            # For entries, we'll use an Empty
            ob = bpy.data.objects.new(f"Entry_{i:03d}", None)
            ob.empty_display_type = 'ARROWS'
            ob.empty_display_size = 2.0
            col = bpy.context.collection
            col.objects.link(ob)
            ob.location = o.get("pos", [0,0,0])
            ob["orig_index"] = i
            ob["warband_type"] = wtype
            continue
        else:
            # Fallback for plants/items if they appear as other types
            mesh_name = orig_str

        # If no mesh_name resolved, or it's '0'/'None'
        if not mesh_name or mesh_name in ("0", "None"):
            me = cube_me
        else:
            if mesh_name not in blender_meshes:
                parts = bw.resolve_mesh_parts(mesh_name, mesh_to_brf)
                if not parts:
                    blender_meshes[mesh_name] = cube_me
                else:
                    part_list = []
                    for pname, ppath in parts:
                        try:
                            ms, _, _ = bw.parse_brf(ppath, wanted={pname})
                            if pname in ms: part_list.append((pname, ms[pname]))
                        except Exception: pass
                    if part_list:
                        blender_meshes[mesh_name] = bw.make_blender_mesh_merged(mesh_name, part_list, mesh_to_mat, mat_to_tex, tex_dirs)
                    else:
                        blender_meshes[mesh_name] = cube_me
            me = blender_meshes[mesh_name]

        ob = bpy.data.objects.new(f"{mesh_name or wtype}_{i:03d}", me)
        pos = o.get("pos", [0.0, 0.0, 0.0])
        ob.location = (pos[0], pos[1], pos[2])
        
        # Matrix or Rot
        rm = o.get("rotation_matrix")
        if rm:
            ob.rotation_euler = mathutils.Matrix(rm).to_euler()
        
        sc = o.get("scale", [1.0, 1.0, 1.0])
        ob.scale = (sc[0], sc[1], sc[2])
        
        bpy.context.collection.objects.link(ob)
        ob["orig_index"] = i
        ob["warband_type"] = wtype
        if mesh_name: ob["warband_mesh"] = mesh_name
        if me == cube_me: ob.show_instancer_for_viewport = True # Marker

    output_path = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/reconstructed_scene.blend"
    bpy.ops.wm.save_as_mainfile(filepath=output_path)
    print(f"DONE: Processed {len(objs)} objects. Saved to {output_path}")

if __name__ == "__main__":
    reconstruct()
