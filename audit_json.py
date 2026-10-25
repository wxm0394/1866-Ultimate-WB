import json
import os

json_path = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/SceneObj/scn_town_9_center/mission_objects.json"
if not os.path.exists(json_path):
    print(f"File not found: {json_path}")
    exit(1)

with open(json_path, 'r', encoding='utf-8') as f:
    objs = json.load(f)

print(f"Total objects in JSON: {len(objs)}")

skipped_audit = []
for i, o in enumerate(objs):
    wtype = o.get("type")
    # Simulation of the previous script logic that resulted in 153 objects
    if wtype == 'prop':
        # Re-tracing the logic:
        # mesh_name was resolved using w_str or w_id
        # if not mesh_name and w_str: mesh_name = w_str
        # if mesh_name: parts = bw.resolve_mesh_parts(mesh_name, mesh_to_brf)
        # if parts: valid_objs.append(o)
        
        # In the 153 version, I had a logic flow that effectively 
        # only included props that HAD a mesh in the BRFs.
        pass
    elif wtype == 'entry':
        pass
    else:
        skipped_audit.append((i, f"Type is '{wtype}'"))

# Let's count properly
item_count = sum(1 for o in objs if o.get('type') == 'item')
prop_count = sum(1 for o in objs if o.get('type') == 'prop')
entry_count = sum(1 for o in objs if o.get('type') == 'entry')
other_count = sum(1 for o in objs if o.get('type') not in ['item', 'prop', 'entry'])

print(f"Counts: prop={prop_count}, entry={entry_count}, item={item_count}, other={other_count}")

print("\nList of all objects and their types (first 179):")
for i, o in enumerate(objs):
    print(f"{i}: {o.get('type')} - {o.get('str')}")
