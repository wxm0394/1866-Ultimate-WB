import bpy
import os
import struct
import mathutils

def parse_scene_props(file_path):
    props = []
    with open(file_path, 'r') as f:
        lines = f.readlines()
        for line in lines:
            parts = line.split()
            if len(parts) >= 4 and parts[0].startswith('spr_'):
                props.append({'id': parts[0], 'mesh': parts[3]})
    return props

def parse_sco(file_path):
    with open(file_path, 'rb') as f:
        # Header (68 bytes for SCO version 33fd ffff?)
        # Let's adjust based on the hex dump
        magic = f.read(4) # 33fd ffff
        obj_count = struct.unpack('<I', f.read(4))[0] # 0400 0000 -> 4 objects
        f.seek(16) # Skip to first object based on pattern observation (3800 0000 might be start of prop)
        
        # M&B SCO Object entry is usually ~80-100 bytes
        # Looking at hex: 0x10 has 38 00 00 00, 0x64 has 38 00 00 00...
        # Distance is 0x64 - 0x10 = 0x54 = 84 bytes.
        
        objects = []
        for i in range(obj_count):
            start_pos = 0x10 + i * 84
            f.seek(start_pos)
            
            # The pattern suggests the object data starts here
            # But let's look for Kind ID. 0x48 has 0a 00 00 00 (Kind 10?)
            # 0x98 has 09 00 00 00 (Kind 9?)
            
            # Let's try to grab the pos/rot from the surrounding bytes
            f.seek(start_pos + 4) # Skip 38 00 00 00
            # Rot (9 floats)
            rot = struct.unpack('<9f', f.read(36))
            # Pos (3 floats)
            pos = struct.unpack('<3f', f.read(12))
            # Kind (1 int)
            kind = struct.unpack('<I', f.read(4))[0]
            
            # Matrix (Row Major)
            mat = mathutils.Matrix((
                (rot[0], rot[3], rot[6], pos[0]),
                (rot[1], rot[4], rot[7], pos[1]),
                (rot[2], rot[5], rot[8], pos[2]),
                (0, 0, 0, 1)
            ))
            
            # Scale is likely the next 3 floats
            scale = struct.unpack('<3f', f.read(12))
            scale_mat = mathutils.Matrix.Diagonal((scale[0], scale[1], scale[2], 1.0))
            mat = mat @ scale_mat

            objects.append({'kind': kind, 'matrix': mat, 'orig_index': i})
            
        return objects

def main():
    props_file = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/scene_props.txt"
    sco_file = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/SceneObj/scn_town_9_center.sco"
    output_blend = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/BlenderFiles/scn_town_9_center_reconstructed.blend"
    
    props = parse_scene_props(props_file)
    objects = parse_sco(sco_file)
    
    bpy.ops.wm.read_factory_settings(use_empty=True)
    coll = bpy.data.collections.new("Warband Scene")
    bpy.context.scene.collection.children.link(coll)
    
    mesh_cache = {}

    for obj in objects:
        kind = obj['kind']
        if kind < len(props):
            prop_info = props[kind]
            name = f"{prop_info['id']}_{obj['orig_index']}"
            mesh_name = prop_info['mesh']
        else:
            name = f"entry_{kind}_{obj['orig_index']}"
            mesh_name = "None"

        if mesh_name not in mesh_cache:
            m = bpy.data.meshes.new(mesh_name)
            import bmesh
            bm = bmesh.new()
            bmesh.ops.create_cube(bm, size=1.0)
            bm.to_mesh(m)
            bm.free()
            mesh_cache[mesh_name] = m
        
        blender_obj = bpy.data.objects.new(name, mesh_cache[mesh_name])
        coll.objects.link(blender_obj)
        blender_obj.matrix_world = obj['matrix']
        blender_obj["warband_type"] = name.split('_')[0]
        blender_obj["orig_index"] = obj['orig_index']
        blender_obj["mesh_res"] = mesh_name

    os.makedirs(os.path.dirname(output_blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=output_blend)
    print(f"Successfully reconstructed {len(objects)} objects from SCO.")

if __name__ == "__main__":
    main()
