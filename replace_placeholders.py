import bpy
import mathutils

def replace_placeholders(mapping):
    """
    mapping: dict of {placeholder_prefix: high_poly_obj_name}
    """
    scene_collection = bpy.data.collections.get("Warband Scene")
    if not scene_collection:
        print("Error: 'Warband Scene' collection not found.")
        return

    # Find high poly source objects
    sources = {}
    for prefix, source_name in mapping.items():
        obj = bpy.data.objects.get(source_name)
        if obj:
            sources[prefix] = obj
        else:
            print(f"Warning: Source object '{source_name}' not found.")

    # Iterate through objects in the collection
    to_replace = []
    for obj in scene_collection.objects:
        for prefix in sources.keys():
            if obj.name.lower().startswith(prefix.lower()) or (obj.get("warband_type") and prefix.lower() in obj["warband_type"].lower()):
                to_replace.append((obj, sources[prefix]))

    print(f"Found {len(to_replace)} objects to replace.")

    for old_obj, source_obj in to_replace:
        # Create a new instance of the source object's mesh
        new_obj = bpy.data.objects.new(name=f"HP_{old_obj.name}", object_data=source_obj.data)
        
        # Link to collection
        scene_collection.objects.link(new_obj)
        
        # Copy transforms
        new_obj.matrix_world = old_obj.matrix_world.copy()
        
        # Copy metadata
        for key, value in old_obj.items():
            new_obj[key] = value
        
        # Optional: Hide old object instead of deleting
        old_obj.hide_viewport = True
        old_obj.hide_render = True
        # Or delete:
        # bpy.data.objects.remove(old_obj, do_unlink=True)

    print("Replacement complete.")

# Define mapping
# Example: {'spr_snowy_barrel_a': 'wooden_barrels_01_barrel01', 'snowy_pine': 'fir_tree_01'}
asset_mapping = {
    'spr_snowy_barrel_a': 'wooden_barrels_01_barrel01',
    'snowy_pine': 'fir_tree_01'
}

# replace_placeholders(asset_mapping)
