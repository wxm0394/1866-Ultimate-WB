#!/usr/bin/env python3
"""
Extract, sanitize (for Linux native OpenGL), package, and verify IND_CHILE_5 assets
for 1866 Ultimate Reboot:
  1. Resource/mmc_3cards.brf       (Saloon Three-Card Monte UI meshes & materials)
  2. Resource/1866_mapuche_native.brf (23 Indigenous Ponchos, Chief War Garb & Headbands)
  3. Required .dds textures synced with exact case matching.
"""
import glob
import os
import shutil
import struct
import sys

sys.path.append("/home/wxm/.config/blender/4.0/scripts/addons")
import blender_warband_sco as bw

IND = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/IND_CHILE_5"
REPO = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
ULT = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"

WANTED_PREFIXES = [
    "armor1mapu", "armor2mapu", "armor3mapu", "armor4mapu", "armor5mapu",
    "manta_corta", "manta_corta2",
    "trajeruca1", "trajeruca2", "trajeruca3",
    "tropamapu1", "tropamapu2b", "tropamapu7", "tropamapu8",
    "morral1", "morral3",
    "machi", "vestido_mapucha3",
    "trarilonko1", "trarilonko2", "trarilonko3", "trarilonko4", "trarilonko5",
]


def pack_tag(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack("<I", len(b)) + b


def matches_wanted(name: str) -> bool:
    for p in WANTED_PREFIXES:
        if name == p or name.startswith(p + "."):
            return True
    return False


def strip_dds(tex_name: str) -> str:
    if not tex_name or tex_name.lower() == "none":
        return "none"
    if tex_name.lower().endswith(".dds"):
        return tex_name[:-4]
    return tex_name


def build_mmc_3cards_brf():
    """Rebuild mmc_3cards.brf fixing mmc_3c_table's material back to 'mmc_3c_table'."""
    src_path = os.path.join(IND, "Resource", "mmc_3cards.brf")
    data = open(src_path, "rb").read()
    r = bw._R(data)

    textures = []
    materials = []
    meshes_raw = []
    rfver = 0

    while r.o < len(data):
        tag = r.tag().strip().lower()
        if not tag:
            break
        if tag == "rfver":
            rfver = r.u32()
        elif tag == "texture":
            for _ in range(r.u32()):
                textures.append((r.tag(), r.u32()))
        elif tag == "material":
            for _ in range(r.u32()):
                mn = r.tag()
                fl = r.u32()
                sh = r.tag()
                da, db, bmp, env, spc = r.tag(), r.tag(), r.tag(), r.tag(), r.tag()
                coeff = r.f32()
                rgb = r.floats(3)
                materials.append((mn, fl, sh, strip_dds(da), strip_dds(db), strip_dds(bmp), strip_dds(env), strip_dds(spc), coeff, rgb))
        elif tag == "mesh":
            for _ in range(r.u32()):
                nm = r.tag()
                fl = r.u32()
                mat = r.tag()
                body_start = r.o
                bw._parse_mesh_body(r, fl, False)
                body_bytes = data[body_start:r.o]
                # Fix IND_CHILE_5's custom 'madera_elab' override back to self-contained 'mmc_3c_table'
                if nm == "mmc_3c_table" and mat == "madera_elab":
                    mat = "mmc_3c_table"
                meshes_raw.append((nm, fl, mat, body_bytes))
        elif tag == "end":
            pass
        else:
            raise RuntimeError(f"Unexpected tag {tag} in mmc_3cards.brf")

    out = bytearray()
    if rfver:
        out += pack_tag("rfver ") + struct.pack("<I", rfver)

    out += pack_tag("texture") + struct.pack("<I", len(textures))
    for tname, tflags in textures:
        out += pack_tag(tname) + struct.pack("<I", tflags)

    out += pack_tag("material") + struct.pack("<I", len(materials))
    for mn, fl, sh, da, db, bmp, env, spc, coeff, rgb in materials:
        out += pack_tag(mn) + struct.pack("<I", fl) + pack_tag(sh)
        out += pack_tag(da) + pack_tag(db) + pack_tag(bmp) + pack_tag(env) + pack_tag(spc)
        out += struct.pack("<4f", coeff, rgb[0], rgb[1], rgb[2])

    out += pack_tag("mesh") + struct.pack("<I", len(meshes_raw))
    for nm, fl, mat, body_bytes in meshes_raw:
        out += pack_tag(nm) + struct.pack("<I", fl) + pack_tag(mat) + body_bytes

    out += pack_tag("end")
    return bytes(out), [strip_dds(t[0]) + ".dds" for t in textures]


def build_mapuche_native_brf():
    """Extract 23 Mapuche items into a clean, Linux-OpenGL-safe 1866_mapuche_native.brf."""
    # 1. Gather all material definitions from IND_CHILE_5
    ind_mats = {}
    for p in sorted(glob.glob(os.path.join(IND, "Resource", "*.brf"))):
        data = open(p, "rb").read()
        r = bw._R(data)
        while r.o < len(data):
            tag = r.tag().strip().lower()
            if not tag:
                break
            if tag == "rfver":
                r.u32()
            elif tag == "texture":
                for _ in range(r.u32()):
                    r.tag()
                    r.u32()
            elif tag == "shader":
                for _ in range(r.u32()):
                    r.tag()
                    r.u32()
                    r.u32()
                    r.tag()
                    for _ in range(r.u32()):
                        r.tag()
                    r.skip(16 * r.u32())
            elif tag == "material":
                for _ in range(r.u32()):
                    mn = r.tag()
                    fl = r.u32()
                    sh = r.tag()
                    da, db, bmp, env, spc = r.tag(), r.tag(), r.tag(), r.tag(), r.tag()
                    coeff = r.f32()
                    rgb = r.floats(3)
                    ind_mats[mn] = (mn, fl, sh, da, db, bmp, env, spc, coeff, rgb)
            elif tag == "mesh":
                for _ in range(r.u32()):
                    r.tag()
                    fl = r.u32()
                    r.tag()
                    bw._parse_mesh_body(r, fl, False)
            elif tag == "body":
                for _ in range(r.u32()):
                    r.tag()
                    bw._skip_body_type(r)
            elif tag == "skeleton":
                for _ in range(r.u32()):
                    r.tag()
                    for _ in range(r.u32()):
                        r.skip(4)
                        r.tag()
                        r.skip(52)
            elif tag == "skeleton_anim":
                for _ in range(r.u32()):
                    r.tag()
                    for _ in range(r.u32()):
                        r.skip(r.u32() * 20)
                    r.skip(r.u32() * 16)
            elif tag == "end":
                pass
            else:
                break

    # 2. Extract wanted meshes from trajes_mapuches.brf
    src_path = os.path.join(IND, "Resource", "trajes_mapuches.brf")
    data = open(src_path, "rb").read()
    r = bw._R(data)
    meshes_raw = []
    mat_usage = {}  # orig_mat -> {"rigged": set(), "has_tangent": set()}

    while r.o < len(data):
        tag = r.tag().strip().lower()
        if not tag:
            break
        if tag == "rfver":
            r.u32()
        elif tag == "texture":
            for _ in range(r.u32()):
                r.tag()
                r.u32()
        elif tag == "material":
            for _ in range(r.u32()):
                r.tag()
                r.u32()
                r.tag()
                r.tag()
                r.tag()
                r.tag()
                r.tag()
                r.tag()
                r.skip(16)
        elif tag == "mesh":
            for _ in range(r.u32()):
                nm = r.tag()
                fl = r.u32()
                mat = r.tag()
                body_start = r.o
                pos_cnt = r.u32()
                r.skip(12 * pos_cnt)
                bone_cnt = r.u32()
                for _ in range(bone_cnt):
                    r.skip(4)
                    r.skip(8 * r.u32())
                ef = r.u32()
                for _ in range(ef):
                    r.skip(4)
                    r.skip(12 * r.u32())
                    r.skip(12 * r.u32())
                vc = r.u32()
                has_tan = bool(fl & bw.BRF_WB_TANGENT_SPACE)
                wb_fmt = bool(fl & bw.BRF_WB_MODEL_FORMAT)
                stride = (28 + (13 if has_tan else 0)) if wb_fmt else 36
                r.skip(stride * vc)
                tc = r.i32()
                r.skip(12 * tc)
                body_bytes = data[body_start:r.o]
                if matches_wanted(nm):
                    new_mat = "ind_" + mat
                    meshes_raw.append((nm, fl, new_mat, body_bytes))
                    info = mat_usage.setdefault(mat, {"rigged": set(), "has_tangent": set()})
                    info["rigged"].add(bone_cnt > 0)
                    info["has_tangent"].add(has_tan)
        elif tag == "end":
            pass

    # 3. Sanitize materials & collect textures
    ind_tex_map = {f.lower(): f for f in os.listdir(os.path.join(IND, "Textures"))}
    materials_out = []
    textures_needed = {}  # exact_dds_filename -> flags

    for orig_mat in sorted(mat_usage.keys()):
        mn, fl, sh, da, db, bmp, env, spc, coeff, rgb = ind_mats[orig_mat]
        usage = mat_usage[orig_mat]
        is_rigged = True in usage["rigged"]
        lacks_tangent = False in usage["has_tangent"]

        da = strip_dds(da)
        db = "none"
        bmp = strip_dds(bmp)
        env = "none"
        spc = strip_dds(spc)

        # Linux OpenGL safety rules:
        # Rule A: Rigged mesh with noskin shader (trapelacuchas) -> fix to skin shader!
        if orig_mat == "trapelacuchas":
            sh = "specular_shader_skin_bump_high"
            fl = 1824
            bmp = "trapelacuchas_n"
            spc = "trapelacuchas_s"
            coeff = 10.0
            rgb = (10.0, 10.0, 10.0)

        # Rule B: Any material used by a mesh lacking tangent vectors (0x20000) -> agent_shader (no bump/spec)
        if lacks_tangent or sh == "agent_shader":
            sh = "agent_shader"
            bmp = "none"
            spc = "none"
            fl = 0 if is_rigged else (fl & 0xFFFF)

        # Rule C: Normalize bump/spec shaders to proven CommonRes Warband Linux shaders
        if sh not in ("agent_shader", "standart_shader_skin_bump_nospec_high", "specular_shader_skin_bump_high"):
            if is_rigged and bmp != "none":
                sh = "standart_shader_skin_bump_nospec_high"
                spc = "none"
            else:
                sh = "agent_shader"
                bmp = "none"
                spc = "none"

        # Resolve exact case against IND_CHILE_5/Textures
        resolved_slots = []
        for slot_tex in (da, db, bmp, env, spc):
            if slot_tex == "none":
                resolved_slots.append("none")
                continue
            dds_key = (slot_tex + ".dds").lower()
            if dds_key in ind_tex_map:
                exact_dds = ind_tex_map[dds_key]
                exact_stem = exact_dds[:-4]
                textures_needed[exact_dds] = 0
                resolved_slots.append(exact_stem)
            else:
                # Native texture (none expected after sanitization, fallback safe)
                resolved_slots.append(slot_tex)

        new_mn = "ind_" + orig_mat
        materials_out.append((
            new_mn, fl, sh,
            resolved_slots[0], resolved_slots[1], resolved_slots[2], resolved_slots[3], resolved_slots[4],
            coeff, rgb
        ))

    # 4. Pack rfver 1 BRF: texture -> material -> mesh -> end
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

    out += pack_tag("mesh") + struct.pack("<I", len(meshes_raw))
    for nm, fl, mat, body_bytes in meshes_raw:
        out += pack_tag(nm) + struct.pack("<I", fl) + pack_tag(mat) + body_bytes

    out += pack_tag("end")
    return bytes(out), sorted(textures_needed.keys())


def main():
    os.makedirs(os.path.join(REPO, "Resource"), exist_ok=True)
    os.makedirs(os.path.join(REPO, "Textures"), exist_ok=True)
    os.makedirs(os.path.join(ULT, "Resource"), exist_ok=True)
    os.makedirs(os.path.join(ULT, "Textures"), exist_ok=True)

    c3_bytes, c3_tex = build_mmc_3cards_brf()
    mp_bytes, mp_tex = build_mapuche_native_brf()

    for fname, raw_bytes in [("mmc_3cards.brf", c3_bytes), ("1866_mapuche_native.brf", mp_bytes)]:
        repo_p = os.path.join(REPO, "Resource", fname)
        ult_p = os.path.join(ULT, "Resource", fname)
        with open(repo_p, "wb") as f:
            f.write(raw_bytes)
        shutil.copy2(repo_p, ult_p)
        # Strict validation via blender_warband_sco full materialization!
        meshes, mesh_mats, mats = bw.parse_brf(repo_p, wanted=None)
        print(f"[OK] Built & verified {fname}: {len(raw_bytes)//1024} KB, {len(meshes)} meshes, {len(mats)} materials")

    ind_tex_map = {f.lower(): f for f in os.listdir(os.path.join(IND, "Textures"))}
    copied = 0
    for req_t in sorted(set(c3_tex + mp_tex)):
        exact_name = ind_tex_map[req_t.lower()]
        src_t = os.path.join(IND, "Textures", exact_name)
        for dst_dir in (os.path.join(REPO, "Textures"), os.path.join(ULT, "Textures")):
            dst_t = os.path.join(dst_dir, exact_name)
            if not os.path.exists(dst_t):
                shutil.copy2(src_t, dst_t)
        copied += 1
    print(f"[OK] Synced {copied} required DDS textures (exact case preserved) to REPO & ULT Textures/")


if __name__ == "__main__":
    main()
