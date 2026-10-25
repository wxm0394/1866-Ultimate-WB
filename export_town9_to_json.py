#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
export_town9_to_json.py
Exports modified scene objects from Blender (reconstructed_scene.blend) back to
SceneObj/scn_town_9_center/mission_objects_modified.json.

Can be run via:
  blender -b reconstructed_scene.blend -P export_town9_to_json.py
or directly via:
  python3 export_town9_to_json.py
"""

import os
import sys
import json
import re
import shutil
import subprocess

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
MODULE_DIR = SCRIPT_DIR
JSON_ORIG_PATH = os.path.join(MODULE_DIR, "SceneObj", "scn_town_9_center", "mission_objects.json")
JSON_OUT_PATH = os.path.join(MODULE_DIR, "SceneObj", "scn_town_9_center", "mission_objects_modified.json")
BLEND_PATH = os.path.join(MODULE_DIR, "reconstructed_scene.blend")
PROPS_PATH = os.path.join(MODULE_DIR, "scene_props.txt")

def find_blender():
    candidates = [
        shutil.which("blender"),
        "/home/wxm/.local/bin/blender",
        "/home/wxm/blender-4.0.2-linux-x64/blender",
        "/usr/bin/blender",
        "/usr/local/bin/blender",
    ]
    for c in candidates:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None

def parse_scene_props(path):
    """
    Parses compiled scene_props.txt.
    Returns:
      prop_meshes: list of mesh names indexed by prop id (or None for '0')
      name_to_idx: dict of {'spr_xxx': int_id}
      mesh_to_props: dict of {mesh_name: [(int_id, 'spr_xxx'), ...]}
    """
    if not os.path.isfile(path):
        raise FileNotFoundError(f"scene_props.txt not found at {path}")

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()

    if not lines or not lines[0].startswith("scene_propsfile"):
        raise ValueError(f"Invalid scene_props.txt header in {path}")

    count = int(lines[1].strip().split()[0])
    prop_meshes = []
    name_to_idx = {}
    mesh_to_props = {}

    i = 2
    while len(prop_meshes) < count and i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line.startswith("spr_"):
            continue
        toks = line.split()
        spr_name = toks[0]
        mesh = toks[3] if len(toks) > 3 else "0"
        ntrig = int(toks[5]) if len(toks) > 5 else 0

        idx = len(prop_meshes)
        name_to_idx[spr_name] = idx
        mesh_name = None if mesh == "0" else mesh
        prop_meshes.append(mesh_name)

        if mesh_name:
            mesh_to_props.setdefault(mesh_name, []).append((idx, spr_name))

        skipped = 0
        while skipped < ntrig and i < len(lines):
            t = lines[i].strip()
            i += 1
            if t:
                skipped += 1

    if len(prop_meshes) != count:
        raise ValueError(f"scene_props count mismatch: got {len(prop_meshes)}, expected {count}")

    return prop_meshes, name_to_idx, mesh_to_props

def format_compact_json(data):
    """Formats JSON with 3D vectors and matrix rows on compact single lines."""
    text = json.dumps(data, indent=2)
    # Compact 3-element float/int arrays [x, y, z]
    text = re.sub(
        r'\[\s*([-\d.eE+]+),\s*([-\d.eE+]+),\s*([-\d.eE+]+)\s*\]',
        r'[\1, \2, \3]',
        text
    )
    return text

def run_export():
    import bpy
    import mathutils

    # Ensure blend file is opened if running headless without -b <blend>
    if not bpy.data.objects and os.path.isfile(BLEND_PATH):
        bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)

    if not os.path.isfile(JSON_ORIG_PATH):
        print(f"[ERROR] Original JSON not found: {JSON_ORIG_PATH}", file=sys.stderr)
        sys.exit(1)

    with open(JSON_ORIG_PATH, "r", encoding="utf-8") as f:
        orig_objs = json.load(f)

    prop_meshes, name_to_idx, mesh_to_props = parse_scene_props(PROPS_PATH)

    # 1. Inspect all Blender objects
    blend_objs = list(bpy.data.objects)
    index_to_obj = {}
    errors_unindexed = []
    errors_duplicate = []
    errors_out_of_bounds = []
    errors_props = []

    for ob in blend_objs:
        if "orig_index" not in ob or ob["orig_index"] is None:
            errors_unindexed.append(ob.name)
            continue

        try:
            idx = int(ob["orig_index"])
        except (ValueError, TypeError):
            errors_unindexed.append(f"{ob.name} (orig_index={ob.get('orig_index')})")
            continue

        if idx < 0 or idx >= len(orig_objs):
            errors_out_of_bounds.append(f"{ob.name} (orig_index={idx}, total={len(orig_objs)})")
            continue

        if idx in index_to_obj:
            errors_duplicate.append(f"orig_index {idx} used by '{index_to_obj[idx].name}' and '{ob.name}'")
        else:
            index_to_obj[idx] = ob

    # 2. Check for deletions
    deleted_objs = []
    for idx in range(len(orig_objs)):
        if idx not in index_to_obj:
            deleted_objs.append((idx, orig_objs[idx]))

    # 3. Process existing objects
    output_objs = []
    swapped_props = []

    for idx in range(len(orig_objs)):
        if idx not in index_to_obj:
            # Deleted object, skip
            continue

        ob = index_to_obj[idx]
        orig_o = orig_objs[idx]
        wtype = orig_o.get("type")

        # Copy original dictionary to maintain field ordering & extra fields
        out_o = dict(orig_o)

        # Sync position
        cur_pos = [float(ob.location.x), float(ob.location.y), float(ob.location.z)]
        orig_pos = orig_o.get("pos", [0.0, 0.0, 0.0])
        if max(abs(a - b) for a, b in zip(cur_pos, orig_pos)) > 1e-4:
            out_o["pos"] = cur_pos
        else:
            out_o["pos"] = orig_pos

        # Sync rotation
        m = ob.rotation_euler.to_matrix()
        cur_rm = [[float(m[r][c]) for c in range(3)] for r in range(3)]
        orig_rm = orig_o.get("rotation_matrix")

        if wtype == "entry":
            # Guard entry: Entry objects default to Euler (0,0,0) in Blender
            # Only update rotation if explicitly rotated in Blender
            is_rotated = any(abs(r) > 1e-4 for r in ob.rotation_euler)
            if is_rotated:
                out_o["rotation_matrix"] = cur_rm
            else:
                out_o["rotation_matrix"] = orig_rm
        else:
            if orig_rm is not None:
                max_rot_diff = max(abs(cur_rm[r][c] - orig_rm[r][c]) for r in range(3) for c in range(3))
                if max_rot_diff > 1e-4:
                    out_o["rotation_matrix"] = cur_rm
                else:
                    out_o["rotation_matrix"] = orig_rm
            else:
                out_o["rotation_matrix"] = cur_rm

        # Sync scale
        cur_scale = [float(ob.scale.x), float(ob.scale.y), float(ob.scale.z)]
        if "scale" in orig_o:
            orig_scale = orig_o["scale"]
            if max(abs(a - b) for a, b in zip(cur_scale, orig_scale)) > 1e-4:
                out_o["scale"] = cur_scale
            else:
                out_o["scale"] = orig_scale
        elif any(abs(s - 1.0) > 1e-4 for s in cur_scale):
            out_o["scale"] = cur_scale

        # Prop substitution (guarded for non-entry props)
        if wtype == "prop":
            orig_id = orig_o.get("id")
            orig_str = orig_o.get("str")
            orig_mesh = None
            if isinstance(orig_id, int) and orig_id < len(prop_meshes):
                orig_mesh = prop_meshes[orig_id]
            elif orig_str:
                orig_mesh = orig_str

            blend_mesh = ob.get("warband_mesh")
            if blend_mesh is not None and blend_mesh != orig_mesh:
                # Lookup new prop definition
                new_id = None
                new_str = None

                if blend_mesh in name_to_idx:
                    new_id = name_to_idx[blend_mesh]
                    new_str = blend_mesh
                elif ("spr_" + blend_mesh) in name_to_idx:
                    new_id = name_to_idx["spr_" + blend_mesh]
                    new_str = "spr_" + blend_mesh
                elif blend_mesh in mesh_to_props:
                    new_id, new_str = mesh_to_props[blend_mesh][0]
                else:
                    errors_props.append(
                        f"Cannot resolve prop for warband_mesh='{blend_mesh}' on object '{ob.name}'"
                    )

                if new_id is not None:
                    out_o["id"] = new_id
                    out_o["str"] = new_str
                    swapped_props.append({
                        "index": idx,
                        "old_id": orig_id,
                        "old_str": orig_str,
                        "new_id": new_id,
                        "new_str": new_str,
                    })

        output_objs.append(out_o)

    # 4. Error Checking & Reporting
    total_errors = (
        len(errors_unindexed)
        + len(errors_duplicate)
        + len(errors_out_of_bounds)
        + len(errors_props)
    )

    print("=" * 60)
    print("Town 9 (scn_town_9_center) Scene Export Report")
    print("=" * 60)
    print(f"Original JSON:       {JSON_ORIG_PATH}")
    print(f"Blend Input:         {BLEND_PATH}")
    print(f"Output JSON:         {JSON_OUT_PATH}")
    print("-" * 60)
    print(f"Original Objects:    {len(orig_objs)}")
    print(f"Blender Objects:     {len(blend_objs)}")
    print(f"Exported Objects:    {len(output_objs)}")
    print(f"Deleted Objects:     {len(deleted_objs)}")
    print(f"Swapped Props:       {len(swapped_props)}")
    print(f"Errors:              {total_errors}")
    print("-" * 60)

    if deleted_objs:
        print(f"Deleted indices ({len(deleted_objs)}):")
        for d_idx, d_obj in deleted_objs[:10]:
            print(f"  - index {d_idx}: {d_obj.get('type')} ({d_obj.get('str', d_obj.get('id'))})")
        if len(deleted_objs) > 10:
            print(f"  ... and {len(deleted_objs) - 10} more")

    if swapped_props:
        print(f"Swapped props ({len(swapped_props)}):")
        for sp in swapped_props:
            print(f"  - index {sp['index']}: id {sp['old_id']} ({sp['old_str']}) -> id {sp['new_id']} ({sp['new_str']})")

    if total_errors > 0:
        print(f"\n[ERROR] Export halted due to {total_errors} validation error(s):", file=sys.stderr)
        if errors_unindexed:
            print(f"  * Objects without 'orig_index' ({len(errors_unindexed)}):", file=sys.stderr)
            for name in errors_unindexed[:10]:
                print(f"      - {name}", file=sys.stderr)
            if len(errors_unindexed) > 10:
                print(f"      ... and {len(errors_unindexed) - 10} more", file=sys.stderr)
        if errors_duplicate:
            print(f"  * Duplicate 'orig_index' entries:", file=sys.stderr)
            for err in errors_duplicate:
                print(f"      - {err}", file=sys.stderr)
        if errors_out_of_bounds:
            print(f"  * Out-of-bounds 'orig_index' entries:", file=sys.stderr)
            for err in errors_out_of_bounds:
                print(f"      - {err}", file=sys.stderr)
        if errors_props:
            print(f"  * Unresolved prop substitutions:", file=sys.stderr)
            for err in errors_props:
                print(f"      - {err}", file=sys.stderr)
        print("=" * 60, file=sys.stderr)
        sys.exit(1)

    # 5. Write output file
    json_text = format_compact_json(output_objs)
    with open(JSON_OUT_PATH, "w", encoding="utf-8") as f:
        f.write(json_text)
        f.write("\n")

    print(f"Status: SUCCESS (written to {JSON_OUT_PATH})")
    print("=" * 60)

def main():
    try:
        import bpy
        run_export()
    except ImportError:
        # Running via standard python, invoke blender in headless background mode
        blender_bin = find_blender()
        if not blender_bin:
            print("[ERROR] Blender executable not found. Please install blender or add it to PATH.", file=sys.stderr)
            sys.exit(1)
        cmd = [blender_bin, "-b", BLEND_PATH, "-P", os.path.abspath(__file__)]
        print(f"Running headless export via Blender: {' '.join(cmd)}")
        result = subprocess.run(cmd)
        sys.exit(result.returncode)

if __name__ == "__main__":
    main()
