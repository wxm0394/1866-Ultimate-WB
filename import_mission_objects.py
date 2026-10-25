import bpy
import json
import os
import mathutils

def import_mission_objects(json_path):
    if not os.path.exists(json_path):
        print(f"File not found: {json_path}")
        return

    with open(json_path, 'r') as f:
        data = json.load(f)

    # Create a collection for the mission objects
    collection_name = "Wuren Town Mission Objects"
    if collection_name in bpy.data.collections:
        # Clear existing objects in the collection if it exists
        mission_col = bpy.data.collections[collection_name]
        for obj in mission_col.objects:
            bpy.data.objects.remove(obj, do_unlink=True)
    else:
        mission_col = bpy.data.collections.new(collection_name)
        bpy.context.scene.collection.children.link(mission_col)

    for obj_data in data:
        obj_type = obj_data.get("type", "unknown")
        obj_id = obj_data.get("id", 0)
        pos = obj_data.get("pos", [0, 0, 0])
        rot_mat = obj_data.get("rotation_matrix", [[1,0,0],[0,1,0],[0,0,1]])
        
        # Determine name
        if obj_type == "prop":
            name = f"{obj_data.get('str', 'prop')}_{obj_id}"
        else:
            name = f"{obj_type}_{obj_id}"
            
        # Create an empty as placeholder
        obj = bpy.data.objects.new(name, None)
        mission_col.objects.link(obj)
        
        # Set position
        obj.location = (pos[0], pos[1], pos[2])
        
        # Set rotation matrix (3x3 to 4x4)
        matrix = mathutils.Matrix.Identity(4)
        for i in range(3):
            for j in range(3):
                matrix[i][j] = rot_mat[i][j]
        
        # Apply matrix (keeping location)
        obj.matrix_world = mathutils.Matrix.Translation(obj.location) @ matrix.to_4x4()
        
        # Add custom properties
        # Use strings for IDs to avoid OverflowError with large unsigned ints (e.g. 4294967292)
        obj["instance_type"] = str(obj_type)
        obj["instance_id"] = str(obj_id)
        if "str" in obj_data:
            obj["prop_str"] = str(obj_data["str"])
        if "entry_no" in obj_data:
            obj["entry_no"] = int(obj_data["entry_no"])

    print(f"Imported {len(data)} objects.")

# Path to the JSON file
json_path = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/SceneObj/scn_town_9_center/mission_objects.json"
import_mission_objects(json_path)
