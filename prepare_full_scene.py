
import json
import re

def parse_scene_props(path):
    with open(path, 'r') as f:
        lines = f.readlines()
    
    # Line 0: version
    # Line 1: count
    count = int(lines[1].strip())
    
    mapping = {}
    current_line = 2
    for _ in range(count):
        while current_line < len(lines) and not lines[current_line].strip():
            current_line += 1
        if current_line >= len(lines):
            break
        
        parts = lines[current_line].strip().split()
        if len(parts) >= 4:
            prop_name = parts[0]
            mesh_name = parts[3]
            mapping[prop_name] = mesh_name
        
        current_line += 3 # Each entry usually takes 3 lines (entry, 2 empty lines) or more
    return mapping

def generate_blender_script(mission_json_path, props_txt_path, output_py_path):
    prop_to_mesh = parse_scene_props(props_txt_path)
    
    with open(mission_json_path, 'r') as f:
        mission_data = json.load(f)
    
    scene_objects = []
    for obj in mission_data:
        if obj.get('type') == 'prop':
            prop_str = obj.get('str')
            mesh_name = prop_to_mesh.get(prop_str, "cube") # fallback
            
            scene_objects.append({
                "name": f"{prop_str}_{obj.get('id')}",
                "mesh": mesh_name,
                "pos": obj.get('pos'),
                "rot_mat": obj.get('rotation_matrix')
            })
            
    # Generate the Blender script with embedded data
    script_content = f"""
import bpy
import mathutils

data = {json.dumps(scene_objects, indent=4)}

def setup_scene(objects):
    collection_name = "Warband Scene"
    if collection_name in bpy.data.collections:
        col = bpy.data.collections[collection_name]
    else:
        col = bpy.data.collections.new(collection_name)
        bpy.context.scene.collection.children.link(col)
        
    for obj_data in objects:
        name = obj_data['name']
        mesh_name = obj_data['mesh']
        pos = obj_data['pos']
        rot_mat = obj_data['rot_mat']
        
        # Create cube placeholder for now
        bpy.ops.mesh.primitive_cube_add(size=1.0)
        obj = bpy.context.active_object
        obj.name = name
        obj["mesh_name"] = mesh_name
        
        # Move to collection
        for old_col in obj.users_collection:
            old_col.objects.unlink(obj)
        col.objects.link(obj)
        
        # Set transform
        obj.location = (pos[0], pos[1], pos[2])
        
        matrix = mathutils.Matrix.Identity(4)
        for i in range(3):
            for j in range(3):
                matrix[i][j] = rot_mat[i][j]
        
        obj.matrix_world = mathutils.Matrix.Translation(obj.location) @ matrix.to_4x4()

setup_scene(data)
"""
    with open(output_py_path, 'w') as f:
        f.write(script_content)

if __name__ == "__main__":
    generate_blender_script(
        "/home/wxm/项目/1011-1866/1866_ultimate_reboot/SceneObj/scn_town_9_center/mission_objects.json",
        "./scene_props.txt",
        "/tmp/run_full_scene.py"
    )
