#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import math
import numpy as np
import matplotlib.pyplot as plt
from scipy.spatial import Delaunay
from scipy.interpolate import CubicSpline

# 1. Load authentic map
MAP_PATH = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/map.txt"
with open(MAP_PATH, "r") as f:
    nv = int(f.readline().strip())
    orig_verts = [list(map(float, f.readline().strip().split())) for _ in range(nv)][:5492]
    nf = int(f.readline().strip())
    orig_faces = [list(map(int, f.readline().strip().split())) for _ in range(nf)][:10708]

def extract_boundary_chains(orig_verts, orig_faces):
    directed_edges = {}
    for i, fc in enumerate(orig_faces):
        v = fc[3:6]
        for ea, eb in [(v[0], v[1]), (v[1], v[2]), (v[2], v[0])]:
            directed_edges[(ea, eb)] = directed_edges.get((ea, eb), 0) + 1

    boundary_half_edges = {}
    for (ea, eb), cnt in directed_edges.items():
        if (eb, ea) not in directed_edges:
            boundary_half_edges[ea] = eb

    curr = 3831
    se_chain = [curr]
    while True:
        nxt = boundary_half_edges.get(curr)
        if nxt is None: break
        se_chain.append(nxt)
        curr = nxt
        if orig_verts[curr][0] > 240 and orig_verts[curr][1] > -125: break
    return se_chain

se_chain = extract_boundary_chains(orig_verts, orig_faces)

def build_convex_southeast_cape(orig_verts, orig_faces, se_chain, start_vert_idx):
    """
    Builds a convex outward rounded cape (Texas boot cape / Brownsville cape)
    at the Southeast corner, referencing the 1860s Old America style:
    - OUTWARD CONVEX rounding (cape bulges outward into the corner envelope).
    - Gulf of Mexico ocean (rt_water = 0) wraps around the cape on the east and south.
    - Rio Grande flows southeast and empties naturally into the Gulf at the southern base of the cape.
    - Delta ford (rt_ford = 7) allows crossing at the river mouth.
    - Gentle 4-layer intertidal slope & beach buffer (rt_desert = 5) on all shorelines.
    """
    se_verts = []
    se_faces = []
    curr_idx = start_vert_idx

    # A. Downstream Rio Grande Channel
    # Starts at original river mouth: left bank v=4349 (176.34, -265.21), center v=3827 (163.70, -272.55), right bank v=3828 (156.36, -272.12)
    # Flows southeast to mouth at (208.0, -295.0)
    N_RIV = 7
    ss = np.linspace(0.0, 1.0, N_RIV)
    half_w = 6.0

    riv_l_idx = []
    riv_m_idx = []
    riv_r_idx = []
    riv_l_coords = []
    riv_m_coords = []
    riv_r_coords = []

    for i in range(N_RIV):
        s = ss[i]
        # River centerline from (160.0, -272.55) to (208.0, -296.0)
        cx = 160.0 + s * 48.0 + 3.0 * math.sin(s * math.pi)
        cy = -272.55 - s * 23.45 - 2.0 * math.sin(s * math.pi)

        tang_x = 48.0 + 3.0 * math.pi * math.cos(s * math.pi)
        tang_y = -23.45 - 2.0 * math.pi * math.cos(s * math.pi)
        mag = math.hypot(tang_x, tang_y)
        norm_x, norm_y = -tang_y / mag, tang_x / mag

        z_bank = 1.620000
        z_water = 1.500000

        p_l = [cx - norm_x * half_w, cy - norm_y * half_w, z_bank]
        p_m = [cx, cy, z_water]
        p_r = [cx + norm_x * half_w, cy + norm_y * half_w, z_bank]

        if i == 0:
            idx_l = 4349
            idx_m = 3827
            idx_r = 3828
        else:
            idx_l = curr_idx; se_verts.append(p_l); curr_idx += 1
            idx_m = curr_idx; se_verts.append(p_m); curr_idx += 1
            idx_r = curr_idx; se_verts.append(p_r); curr_idx += 1

        riv_l_idx.append(idx_l); riv_m_idx.append(idx_m); riv_r_idx.append(idx_r)
        riv_l_coords.append(p_l); riv_m_coords.append(p_m); riv_r_coords.append(p_r)

    # River channel faces
    for i in range(N_RIV - 1):
        l0, l1 = riv_l_idx[i], riv_l_idx[i+1]
        m0, m1 = riv_m_idx[i], riv_m_idx[i+1]
        r0, r1 = riv_r_idx[i], riv_r_idx[i+1]
        mat_riv = 7 if (i >= N_RIV - 2) else 8 # Ford at river delta

        se_faces.append([mat_riv, 0, 3, l0, l1, m1])
        se_faces.append([mat_riv, 0, 3, l0, m1, m0])
        se_faces.append([mat_riv, 0, 3, m0, m1, r1])
        se_faces.append([mat_riv, 0, 3, m0, r1, r0])

    # B. Outward Convex Cape Coastline (The Texas Boot Cape)
    # Starts from river mouth north bank riv_l_coords[-1],
    # bulges smoothly OUTWARD past (246.34, -270) to Cape Peak at (268.0, -255.0),
    # then arcs northward to meet east boundary at (246.34, -178.32).
    ctrl_pts = np.array([
        [riv_l_coords[-1][0], riv_l_coords[-1][1]], # River mouth north bank (~212, -290)
        [230.0, -288.0],
        [252.0, -278.0],
        [268.0, -258.0], # Cape tip (bulges outward!)
        [266.0, -232.0],
        [257.0, -204.0],
        [orig_verts[4326][0], orig_verts[4326][1]] # Joins east boundary v=4326 (246.34, -178.32)
    ])

    t_ctrl = np.linspace(0.0, 1.0, len(ctrl_pts))
    spline = CubicSpline(t_ctrl, ctrl_pts)

    N_SHORE = 16
    t_shore = np.linspace(0.0, 1.0, N_SHORE)
    shore_pts = spline(t_shore)

    # Tangential Laplacian smoothing for perfectly smooth curve
    lambda_factor = 0.35
    for it in range(5):
        for i in range(1, N_SHORE - 1):
            avg_x = 0.5 * (shore_pts[i-1, 0] + shore_pts[i+1, 0])
            avg_y = 0.5 * (shore_pts[i-1, 1] + shore_pts[i+1, 1])
            shore_pts[i, 0] = (1.0 - lambda_factor) * shore_pts[i, 0] + lambda_factor * avg_x
            shore_pts[i, 1] = (1.0 - lambda_factor) * shore_pts[i, 1] + lambda_factor * avg_y

    # Generate Beach strip (inward from shore by ~8 units) and Ocean outer ring (outward by ~22 units)
    beach_pts = []
    ocean_pts = []

    for i in range(N_SHORE):
        # tangent
        if i == 0:
            tx = shore_pts[1, 0] - shore_pts[0, 0]
            ty = shore_pts[1, 1] - shore_pts[0, 1]
        elif i == N_SHORE - 1:
            tx = shore_pts[-1, 0] - shore_pts[-2, 0]
            ty = shore_pts[-1, 1] - shore_pts[-2, 1]
        else:
            tx = shore_pts[i+1, 0] - shore_pts[i-1, 0]
            ty = shore_pts[i+1, 1] - shore_pts[i-1, 1]
        mag = math.hypot(tx, ty)
        # Outward normal (pointing southeast/oceanward): for a curve going counterclockwise, outward is (ty/mag, -tx/mag)
        nx, ny = ty / mag, -tx / mag
        if ny > 0 and nx < 0: # Ensure points outward (positive x, negative y)
            nx, ny = -nx, -ny

        # Coastline shore vertex (Z = 1.62m)
        sx, sy = shore_pts[i, 0], shore_pts[i, 1]

        # Inward Beach vertex (Z = 2.10m)
        bx = sx - nx * 8.5
        by = sy - ny * 8.5

        # Outward Ocean vertex (Z = 1.50m)
        ox = sx + nx * 22.0
        oy = sy + ny * 22.0

        beach_pts.append([bx, by, 2.100000])
        ocean_pts.append([ox, oy, 1.500000])

    # Add vertices to lists
    shore_indices = []
    beach_indices = []
    ocean_indices = []

    for i in range(N_SHORE):
        if i == 0:
            s_idx = riv_l_idx[-1]
        elif i == N_SHORE - 1:
            s_idx = 4326 # Merge exactly to v=4326
        else:
            s_idx = curr_idx; se_verts.append([shore_pts[i, 0], shore_pts[i, 1], 1.620000]); curr_idx += 1

        b_idx = curr_idx; se_verts.append(beach_pts[i]); curr_idx += 1
        o_idx = curr_idx; se_verts.append(ocean_pts[i]); curr_idx += 1

        shore_indices.append(s_idx)
        beach_indices.append(b_idx)
        ocean_indices.append(o_idx)

    # Build Beach Faces (rt_desert = 5) and Ocean Faces (rt_water = 0)
    for i in range(N_SHORE - 1):
        s0, s1 = shore_indices[i], shore_indices[i+1]
        b0, b1 = beach_indices[i], beach_indices[i+1]
        o0, o1 = ocean_indices[i], ocean_indices[i+1]

        # Beach strip
        se_faces.append([5, 0, 3, b0, s0, s1])
        se_faces.append([5, 0, 3, b0, s1, b1])

        # Ocean water
        se_faces.append([0, 0, 3, s0, o0, o1])
        se_faces.append([0, 0, 3, s0, o1, s1])

    # Outermost Ocean cap to frame corner envelope (X=285, Y=-315)
    deep_ocean_pts = [
        [285.0, -315.0, 1.500000],
        [285.0, -250.0, 1.500000],
        [285.0, -178.0, 1.500000]
    ]
    deep_ocean_idx = []
    for dop in deep_ocean_pts:
        idx = curr_idx; se_verts.append(dop); curr_idx += 1
        deep_ocean_idx.append(idx)

    # Fan outer ocean
    for i in range(N_SHORE - 1):
        o0, o1 = ocean_indices[i], ocean_indices[i+1]
        d_idx = deep_ocean_idx[0] if i < 8 else (deep_ocean_idx[1] if i < 12 else deep_ocean_idx[2])
        se_faces.append([0, 0, 3, o0, d_idx, o1])

    # C. Infill Texas Mainland (Between authentic boundary, river left bank, and beach)
    # Collect boundary points for 2D Delaunay constrained triangulation
    infill_pts = []
    infill_global_idx = []

    # Authentic boundary nodes
    se_orig_nodes = [v for v in se_chain if orig_verts[v][0] >= 170.0 and orig_verts[v][1] <= -170.0]
    for v in se_orig_nodes:
        infill_pts.append([orig_verts[v][0], orig_verts[v][1]])
        infill_global_idx.append(v)

    # River left bank nodes
    for i in range(len(riv_l_coords)):
        infill_pts.append([riv_l_coords[i][0], riv_l_coords[i][1]])
        infill_global_idx.append(riv_l_idx[i])

    # Beach nodes
    for i in range(N_SHORE):
        infill_pts.append([beach_pts[i][0], beach_pts[i][1]])
        infill_global_idx.append(beach_indices[i])

    # 3-4 internal supporting nodes for natural elevation slope
    int_pts = [
        [215.0, -270.0, 5.5],
        [235.0, -255.0, 8.5],
        [250.0, -240.0, 9.0],
        [255.0, -215.0, 10.5]
    ]
    for ip in int_pts:
        idx = curr_idx; se_verts.append(ip); curr_idx += 1
        infill_pts.append([ip[0], ip[1]])
        infill_global_idx.append(idx)

    infill_pts = np.array(infill_pts)
    tri = Delaunay(infill_pts)
    orig_node_set = set(se_orig_nodes)

    for simp in tri.simplices:
        g0, g1, g2 = infill_global_idx[simp[0]], infill_global_idx[simp[1]], infill_global_idx[simp[2]]
        # Avoid internal faces on original boundary
        if g0 in orig_node_set and g1 in orig_node_set and g2 in orig_node_set:
            continue

        p0, p1, p2 = infill_pts[simp[0]], infill_pts[simp[1]], infill_pts[simp[2]]
        d01 = math.hypot(p0[0]-p1[0], p0[1]-p1[1])
        d12 = math.hypot(p1[0]-p2[0], p1[1]-p2[1])
        d20 = math.hypot(p2[0]-p0[0], p2[1]-p0[1])
        if max(d01, d12, d20) > 42.0: continue

        # Check if triangle centroid is inside authentic map
        cx = (p0[0] + p1[0] + p2[0]) / 3.0
        cy = (p0[1] + p1[1] + p2[1]) / 3.0
        if cx < 246.0 and cy > -265.0:
            continue

        # Correct winding order
        cross_z = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        idx0, idx1, idx2 = (g0, g2, g1) if cross_z < 0 else (g0, g1, g2)
        mat = 3 if cy > -230.0 else 2 # Plains (3) or Steppe (2)
        se_faces.append([mat, 0, 3, idx0, idx1, idx2])

    # D. Southern Bank of Rio Grande (Mexico / Tamaulipas)
    # Connects river right bank with authentic southern boundary
    tam_pts = [
        [riv_r_coords[2][0] - 8.0, riv_r_coords[2][1] - 8.0, 2.8],
        [riv_r_coords[4][0] - 8.0, riv_r_coords[4][1] - 8.0, 2.2],
        [riv_r_coords[-1][0] - 8.0, riv_r_coords[-1][1] - 8.0, 1.8]
    ]
    tam_indices = []
    for tp in tam_pts:
        idx = curr_idx; se_verts.append(tp); curr_idx += 1
        tam_indices.append(idx)

    # South bank faces
    for i in range(N_RIV - 1):
        r0, r1 = riv_r_idx[i], riv_r_idx[i+1]
        t_idx = tam_indices[0] if i < 2 else (tam_indices[1] if i < 4 else tam_indices[2])
        se_faces.append([2, 0, 3, r0, r1, t_idx])

    # River mouth southern ocean connection
    mouth_south_ocean = [200.0, -315.0, 1.500000]
    idx_mso = curr_idx; se_verts.append(mouth_south_ocean); curr_idx += 1
    se_faces.append([0, 0, 3, riv_r_idx[-1], deep_ocean_idx[0], idx_mso])
    se_faces.append([0, 0, 3, riv_m_idx[-1], deep_ocean_idx[0], riv_r_idx[-1]])
    se_faces.append([0, 0, 3, ocean_indices[0], deep_ocean_idx[0], riv_m_idx[-1]])

    print(f"Constructed Convex Outward Cape: {len(se_verts)} verts, {len(se_faces)} faces.")
    return se_verts, se_faces

se_verts, se_faces = build_convex_southeast_cape(orig_verts, orig_faces, se_chain, len(orig_verts))

# Render visualization
fig, ax = plt.subplots(figsize=(10, 10))

# Colors
color_map = {
    0: '#1b4d79', # Ocean
    1: '#8a4b32', # Mountain
    2: '#8b9b4a', # Steppe
    3: '#3b7a3b', # Plains
    4: '#e0e8e0', # Snow
    5: '#c4a66a', # Beach/Desert
    7: '#41758c', # Ford
    8: '#245c8f'  # River
}

# Plot original corner faces
for fc in orig_faces:
    v0, v1, v2 = orig_verts[fc[3]], orig_verts[fc[4]], orig_verts[fc[5]]
    cx = (v0[0] + v1[0] + v2[0])/3
    cy = (v0[1] + v1[1] + v2[1])/3
    if cx > 140 and cy < -140:
        poly = np.array([[v0[0], v0[1]], [v1[0], v1[1]], [v2[0], v2[1]]])
        ax.fill(poly[:, 0], poly[:, 1], color=color_map.get(fc[0], '#8b9b4a'), edgecolor='#444444', linewidth=0.2)

# Plot new SE faces
all_verts = orig_verts + se_verts
for fc in se_faces:
    v0, v1, v2 = all_verts[fc[3]], all_verts[fc[4]], all_verts[fc[5]]
    poly = np.array([[v0[0], v0[1]], [v1[0], v1[1]], [v2[0], v2[1]]])
    ax.fill(poly[:, 0], poly[:, 1], color=color_map.get(fc[0], '#8b9b4a'), edgecolor='#222222', linewidth=0.3)

# Highlight authentic boundary
ax.plot([160, 246.34, 246.34], [-272.55, -270.21, -128.32], 'r--', lw=2.5, label='Original 90-Deg Hard Corner')

ax.set_xlim(130, 295)
ax.set_ylim(-325, -120)
ax.set_aspect('equal')
ax.grid(True, linestyle=':', alpha=0.5)
ax.legend(loc='upper right')
plt.title('Southeast Outward Convex Cape & Gulf of Mexico (Tight & Rounded)')
plt.savefig('/home/wxm/.gemini/antigravity/brain/74a46d3a-3905-4412-96ec-ed39724067cc/scratch/se_convex_cape_render.png', dpi=150)
print('Saved se_convex_cape_render.png')
