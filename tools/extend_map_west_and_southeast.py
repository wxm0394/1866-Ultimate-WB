#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
extend_map_west_and_southeast.py
Unified Grand Map Extension Pipeline:
1. Westward Expanse: Pacific Ocean (rt_water = 0), Gulf of California (rt_river = 8),
   Baja California Peninsula (rt_mountain = 1, rt_desert = 5), Sonora Coastal Desert.
2. Southeast Expanse: Compact Rounded Corner (Fillet Arc) referencing 1860s Old America style:
   - Compact ~80x80 corner fillet bay for Gulf of Mexico (rt_water = 0)
   - Natural Rio Grande short downstream channel & delta (rt_river = 8 / rt_ford = 7)
   - Smooth beach buffer (rt_desert = 5) & gentle intertidal micro-slope (Z=1.62m to 2.10m on 1.50m sea level)
   - Zero unnecessary continental bloating; tight, elegant corner rounding.
3. 4-Layer Coastline & Terrain Pipeline applied to both Pacific & Gulf of Mexico corner.
4. 100% Additive: Original 5,492 vertices & 10,708 faces untouched.
"""

import os
import math
import numpy as np
from scipy.spatial import Delaunay

REPO_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
MAP_PATH = os.path.join(REPO_DIR, "map.txt")
WARBAND_MAP_PATH = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB/map.txt"
MODULE_INI_REPO = os.path.join(REPO_DIR, "module.ini")
MODULE_INI_WB = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB/module.ini"

def load_authentic_map():
    with open(MAP_PATH, "r") as f:
        nv = int(f.readline().strip())
        orig_verts = []
        for _ in range(nv):
            p = f.readline().strip().split()
            orig_verts.append([float(p[0]), float(p[1]), float(p[2])])
        
        nf = int(f.readline().strip())
        orig_faces = []
        for _ in range(nf):
            p = f.readline().strip().split()
            orig_faces.append([int(p[0]), int(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5])])
            
    # Always slice strictly to authentic handcrafted map (5492 verts, 10708 faces)
    orig_verts = orig_verts[:5492]
    orig_faces = orig_faces[:10708]
    print(f"Loaded authentic original map: {len(orig_verts)} vertices, {len(orig_faces)} faces.")
    return orig_verts, orig_faces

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

    # 1. West boundary chain: v=65 down to v=3891
    curr = 65
    west_chain = [curr]
    while curr != 3891:
        nxt = boundary_half_edges.get(curr)
        if nxt is None: break
        west_chain.append(nxt)
        curr = nxt

    # 2. Southeast boundary chain: from v=3831 (west of river) to v=4286 (east border y=-128)
    curr = 3831
    se_chain = [curr]
    while True:
        nxt = boundary_half_edges.get(curr)
        if nxt is None: break
        se_chain.append(nxt)
        curr = nxt
        if orig_verts[curr][0] > 240 and orig_verts[curr][1] > -125: break

    print(f"Extracted west chain ({len(west_chain)} verts) and SE corner chain ({len(se_chain)} verts).")
    return west_chain, se_chain

def build_western_expansion(orig_verts, orig_faces, west_chain, start_vert_idx):
    R = 85
    ys = np.linspace(-272.55, 269.28, R)
    C = 13
    grid_pts = []
    
    for r in range(R):
        y = ys[r]
        t = (y - (-272.55)) / (269.28 - (-272.55))
        
        pac_base = -440.0 * (1.0 - t) + (-550.0) * t
        pac_bays = 9.5 * math.sin(t * 3.2 * math.pi) + 4.8 * math.cos(t * 7.2 * math.pi) + 1.8 * math.sin(t * 13.5 * math.pi)
        x_pac = pac_base + pac_bays
        
        if y <= 95.0:
            tg = (y - (-272.55)) / (95.0 - (-272.55))
            x_gw = -368.0 * (1.0 - tg) + (-465.0) * tg + 3.2 * math.sin(tg * 3.8 * math.pi)
            x_ge = -328.0 * (1.0 - tg) + (-445.0) * tg + 3.8 * math.sin(tg * 2.8 * math.pi)
        else:
            tr = (y - 95.0) / (269.28 - 95.0)
            x_gw = -465.0 * (1.0 - tr) + (-385.0) * tr + 5.5 * math.sin(tr * 3.2 * math.pi)
            x_ge = x_gw + 12.0
            
        x_spine = 0.5 * (x_pac + x_gw)
        
        z_ocean = 1.500000
        z_pac_shore = 1.620000
        z_baja_w_beach = 2.100000
        spine_peak = 14.5 + 7.0 * math.sin(r * 0.26) * math.cos(r * 0.17)
        z_spine = max(11.0, spine_peak)
        z_baja_e_beach = 2.100000
        z_gulf_w_shore = 1.620000
        z_gulf_water = 1.500000
        z_gulf_e_shore = 1.620000
        z_sonora_beach = 2.150000
        z_sonora_trans = 3.200000
        
        row = [
            [-680.0, y, z_ocean],
            [-635.0, y, z_ocean],
            [-590.0, y, z_ocean],
            [x_pac - 15.0, y, z_ocean],
            [x_pac, y, z_pac_shore],
            [x_pac + 12.0, y, z_baja_w_beach],
            [x_spine, y, z_spine],
            [x_gw - 10.0, y, z_baja_e_beach],
            [x_gw, y, z_gulf_w_shore],
            [0.5 * (x_gw + x_ge), y, z_gulf_water],
            [x_ge, y, z_gulf_e_shore],
            [x_ge + 12.0, y, z_sonora_beach],
            [x_ge + 35.0, y, z_sonora_trans]
        ]
        grid_pts.append(row)
        
    grid_pts = np.array(grid_pts, dtype=np.float64)
    
    # Tangential Laplacian Smoothing
    lambda_factor = 0.35
    for shore_col in [4, 8, 10]:
        for it in range(5):
            new_xs = grid_pts[:, shore_col, 0].copy()
            new_ys = grid_pts[:, shore_col, 1].copy()
            for r in range(1, R - 1):
                avg_x = 0.5 * (grid_pts[r-1, shore_col, 0] + grid_pts[r+1, shore_col, 0])
                avg_y = 0.5 * (grid_pts[r-1, shore_col, 1] + grid_pts[r+1, shore_col, 1])
                new_xs[r] = (1.0 - lambda_factor) * grid_pts[r, shore_col, 0] + lambda_factor * avg_x
                new_ys[r] = (1.0 - lambda_factor) * grid_pts[r, shore_col, 1] + lambda_factor * avg_y
            grid_pts[:, shore_col, 0] = new_xs
            grid_pts[:, shore_col, 1] = new_ys

    grid_indices = np.zeros((R, C), dtype=int)
    west_verts = []
    curr_idx = start_vert_idx
    
    for r in range(R):
        for c in range(C):
            grid_indices[r, c] = curr_idx
            west_verts.append([grid_pts[r, c, 0], grid_pts[r, c, 1], grid_pts[r, c, 2]])
            curr_idx += 1

    west_faces = []
    for r in range(R - 1):
        for c in range(C - 1):
            v_tl = grid_indices[r+1, c]
            v_tr = grid_indices[r+1, c+1]
            v_bl = grid_indices[r, c]
            v_br = grid_indices[r, c+1]
            
            if c in [0, 1, 2, 3]: mat = 0
            elif c == 4: mat = 5
            elif c in [5, 6]: mat = 1
            elif c == 7: mat = 5
            elif c in [8, 9]:
                mat = 7 if (28 <= r <= 30) else 8
            elif c == 10: mat = 5
            else:
                avg_y = (grid_pts[r, c, 1] + grid_pts[r+1, c, 1]) / 2.0
                mat = 1 if avg_y > 110.0 else 2
                
            west_faces.append([mat, 0, 3, v_bl, v_br, v_tr])
            west_faces.append([mat, 0, 3, v_bl, v_tr, v_tl])

    chain_coords = [orig_verts[idx] for idx in west_chain]
    chain_ys = [v[1] for v in chain_coords]
    
    def get_west_orig_x_z(y):
        for i in range(len(west_chain) - 1):
            y1, y2 = chain_coords[i][1], chain_coords[i+1][1]
            if min(y1, y2) <= y <= max(y1, y2):
                t_sub = (y - y1) / (y2 - y1) if abs(y2 - y1) > 1e-5 else 0.5
                interp_x = chain_coords[i][0] + t_sub * (chain_coords[i+1][0] - chain_coords[i][0])
                interp_z = chain_coords[i][2] + t_sub * (chain_coords[i+1][2] - chain_coords[i][2])
                return interp_x, interp_z
        dist = [abs(cy - y) for cy in chain_ys]
        best_i = int(np.argmin(dist))
        return chain_coords[best_i][0], chain_coords[best_i][2]

    mainland_verts = []
    mainland_start_idx = curr_idx
    
    for r in range(R):
        y = ys[r]
        x12 = grid_pts[r, 12, 0]
        z12 = grid_pts[r, 12, 2]
        orig_bx, orig_bz = get_west_orig_x_z(y)
        
        xa = x12 + 0.38 * (orig_bx - x12)
        za = z12 + 0.38 * (orig_bz - z12) + (3.0 if y > 80 else 0.5) * math.sin(r * 0.3)
        mainland_verts.append([xa, y, za])
        
        xb = min(x12 + 0.72 * (orig_bx - x12), orig_bx - 12.0)
        zb = z12 + 0.72 * (orig_bz - z12)
        mainland_verts.append([xb, y, zb])

    mainland_indices_A = [mainland_start_idx + 2 * r for r in range(R)]
    mainland_indices_B = [mainland_start_idx + 2 * r + 1 for r in range(R)]
    
    for r in range(R - 1):
        v_bl = grid_indices[r, 12]
        v_br = mainland_indices_A[r]
        v_tr = mainland_indices_A[r+1]
        v_tl = grid_indices[r+1, 12]
        mat_a = 1 if ys[r] > 110.0 else (5 if ys[r] < -80.0 else 2)
        west_faces.append([mat_a, 0, 3, v_bl, v_br, v_tr])
        west_faces.append([mat_a, 0, 3, v_bl, v_tr, v_tl])
        
        v_bl = mainland_indices_A[r]
        v_br = mainland_indices_B[r]
        v_tr = mainland_indices_B[r+1]
        v_tl = mainland_indices_A[r+1]
        mat_b = 1 if ys[r] > 90.0 else 2
        west_faces.append([mat_b, 0, 3, v_bl, v_br, v_tr])
        west_faces.append([mat_b, 0, 3, v_bl, v_tr, v_tl])
        
    curr_idx += len(mainland_verts)

    pts_to_seam = []
    seam_global_indices = []
    for r in range(R):
        pts_to_seam.append([mainland_verts[2*r+1][0], mainland_verts[2*r+1][1]])
        seam_global_indices.append(mainland_indices_B[r])
        
    for v_orig in west_chain:
        pts_to_seam.append([orig_verts[v_orig][0], orig_verts[v_orig][1]])
        seam_global_indices.append(v_orig)
        
    pts_to_seam = np.array(pts_to_seam)
    tri_seam = Delaunay(pts_to_seam)
    chain_set = set(west_chain)
    
    for simp in tri_seam.simplices:
        g0 = seam_global_indices[simp[0]]
        g1 = seam_global_indices[simp[1]]
        g2 = seam_global_indices[simp[2]]
        if g0 in chain_set and g1 in chain_set and g2 in chain_set: continue
        
        p0 = pts_to_seam[simp[0]]
        p1 = pts_to_seam[simp[1]]
        p2 = pts_to_seam[simp[2]]
        cx = (p0[0] + p1[0] + p2[0]) / 3.0
        cy = (p0[1] + p1[1] + p2[1]) / 3.0
        ob_x, _ = get_west_orig_x_z(cy)
        if cx > ob_x - 0.01: continue
        
        cross_z = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        idx0, idx1, idx2 = (g0, g2, g1) if cross_z < 0 else (g0, g1, g2)
        mat = 1 if cy > 100.0 else 2
        west_faces.append([mat, 0, 3, idx0, idx1, idx2])
        
    all_west_verts = west_verts + mainland_verts
    print(f"West expansion finished: {len(all_west_verts)} vertices, {len(west_faces)} faces.")
    return all_west_verts, west_faces, curr_idx

def build_compact_southeast_rounded_corner(orig_verts, orig_faces, se_chain, start_vert_idx):
    """
    Builds a compact Southeast Rounded Corner (Fillet Arc) for the Gulf of Mexico,
    referencing the corner fillet style of 1860s Old America:
    - Tight footprint: ~80 x 80 units
    - Natural Rio Grande short downstream channel & delta (rt_river = 8, delta rt_ford = 7)
    - Smooth fillet coastline arc rounding the corner between south and east boundaries
    - Z=1.50m sea level, 1.62m shoreline, 2.10m beach slope.
    """
    se_verts = []
    se_faces = []
    curr_idx = start_vert_idx

    # 1. Rio Grande Short Downstream Channel
    # Originates at original boundary: left bank v=4349, mid v=3827, right bank v=3829
    # Extends smoothly southeast for ~30 units to enter the fillet bay at (192.0, -298.0)
    N_RIV = 6
    ss = np.linspace(0.0, 1.0, N_RIV)
    half_w = 6.2
    
    riv_l_indices = []
    riv_m_indices = []
    riv_r_indices = []
    
    riv_l_coords = []
    riv_m_coords = []
    riv_r_coords = []
    
    for i in range(N_RIV):
        s = ss[i]
        # Centerline path: from (160.0, -272.5) to (192.0, -298.0)
        cx = 160.0 + s * 32.0 + 3.0 * math.sin(s * math.pi)
        cy = -272.55 - s * 25.45 + 1.5 * math.cos(s * math.pi)
        
        # Tangent vector
        tang_x = 32.0 + 3.0 * math.pi * math.cos(s * math.pi)
        tang_y = -25.45 - 1.5 * math.pi * math.sin(s * math.pi)
        mag = math.hypot(tang_x, tang_y)
        norm_x, norm_y = -tang_y / mag, tang_x / mag
        
        z_water = 1.500000
        z_bank = 1.620000
        
        p_l = [cx - norm_x * half_w, cy - norm_y * half_w, z_bank]
        p_m = [cx, cy, z_water]
        p_r = [cx + norm_x * half_w, cy + norm_y * half_w, z_bank]
        
        if i == 0:
            idx_l = 4349 # Original left bank
            idx_m = 3827 # Original river center
            idx_r = 3829 # Original right bank
        else:
            idx_l = curr_idx; se_verts.append(p_l); curr_idx += 1
            idx_m = curr_idx; se_verts.append(p_m); curr_idx += 1
            idx_r = curr_idx; se_verts.append(p_r); curr_idx += 1
            
        riv_l_indices.append(idx_l)
        riv_m_indices.append(idx_m)
        riv_r_indices.append(idx_r)
        
        riv_l_coords.append(p_l)
        riv_m_coords.append(p_m)
        riv_r_coords.append(p_r)
        
    for i in range(N_RIV - 1):
        l0, l1 = riv_l_indices[i], riv_l_indices[i+1]
        m0, m1 = riv_m_indices[i], riv_m_indices[i+1]
        r0, r1 = riv_r_indices[i], riv_r_indices[i+1]
        mat_riv = 7 if (i >= N_RIV - 2) else 8 # Ford crossing at delta
        
        se_faces.append([mat_riv, 0, 3, l0, l1, m1])
        se_faces.append([mat_riv, 0, 3, l0, m1, m0])
        se_faces.append([mat_riv, 0, 3, m0, m1, r1])
        se_faces.append([mat_riv, 0, 3, m0, r1, r0])
        
    print(f"Built Rio Grande short channel: {len(se_faces)} faces.")

    # 2. Compact Fillet Coastline Arc (The Rounded Corner)
    # The fillet rounds the corner between South edge (y=-272.5) and East edge (x=246.3)
    # Starts at Rio Grande delta (196.0, -295.0) and arcs around to East edge at (246.34, -205.0)
    N_ARC = 14
    thetas = np.linspace(math.radians(240), math.radians(355), N_ARC)
    
    # Fillet Center and Radii
    center_x = 225.0
    center_y = -225.0
    rad_x = 68.0
    rad_y = 78.0
    
    shore_arc_pts = []
    beach_arc_pts = []
    ocean_outer_pts = []
    
    for th in thetas:
        sx = center_x + rad_x * math.cos(th)
        sy = center_y + rad_y * math.sin(th)
        
        # Beach is inland (towards center)
        bx = center_x + (rad_x - 10.0) * math.cos(th)
        by = center_y + (rad_y - 10.0) * math.sin(th)
        
        # Ocean extends outward slightly into corner envelope
        ox = center_x + (rad_x + 22.0) * math.cos(th)
        oy = center_y + (rad_y + 22.0) * math.sin(th)
        
        shore_arc_pts.append([sx, sy, 1.620000])
        beach_arc_pts.append([bx, by, 2.100000])
        ocean_outer_pts.append([ox, oy, 1.500000])

    # Connect delta seamlessly with arc start
    shore_arc_pts[0] = [riv_l_coords[-1][0], riv_l_coords[-1][1], 1.620000]
    
    # Tangential Laplacian smoothing on arc
    lambda_factor = 0.35
    for it in range(5):
        for i in range(1, N_ARC - 1):
            avg_x = 0.5 * (shore_arc_pts[i-1][0] + shore_arc_pts[i+1][0])
            avg_y = 0.5 * (shore_arc_pts[i-1][1] + shore_arc_pts[i+1][1])
            shore_arc_pts[i][0] = (1.0 - lambda_factor) * shore_arc_pts[i][0] + lambda_factor * avg_x
            shore_arc_pts[i][1] = (1.0 - lambda_factor) * shore_arc_pts[i][1] + lambda_factor * avg_y

    arc_shore_idx = []
    arc_beach_idx = []
    arc_ocean_idx = []
    
    for i in range(N_ARC):
        idx_b = curr_idx; se_verts.append(beach_arc_pts[i]); curr_idx += 1
        idx_s = curr_idx; se_verts.append(shore_arc_pts[i]); curr_idx += 1
        idx_o = curr_idx; se_verts.append(ocean_outer_pts[i]); curr_idx += 1
        
        arc_beach_idx.append(idx_b)
        arc_shore_idx.append(idx_s)
        arc_ocean_idx.append(idx_o)
        
    # Build fillet ocean & beach faces
    for i in range(N_ARC - 1):
        b0, b1 = arc_beach_idx[i], arc_beach_idx[i+1]
        s0, s1 = arc_shore_idx[i], arc_shore_idx[i+1]
        o0, o1 = arc_ocean_idx[i], arc_ocean_idx[i+1]
        
        # Beach buffer (rt_desert = 5)
        se_faces.append([5, 0, 3, b0, s0, s1])
        se_faces.append([5, 0, 3, b0, s1, b1])
        
        # Ocean water (rt_water = 0)
        se_faces.append([0, 0, 3, s0, o0, o1])
        se_faces.append([0, 0, 3, s0, o1, s1])
        
    # Ocean corner cap (outer envelope)
    corner_tip_idx = curr_idx
    se_verts.append([270.0, -305.0, 1.500000]) # Corner tip in sea
    curr_idx += 1
    for i in range(N_ARC - 1):
        o0, o1 = arc_ocean_idx[i], arc_ocean_idx[i+1]
        se_faces.append([0, 0, 3, o0, corner_tip_idx, o1])
        
    print(f"Built compact rounded corner fillet bay: {len(se_faces)} faces.")

    # 3. Infill Land Triangulation (Water-tight Stitching with Original Map)
    # Texas Land (North of Rio Grande & inside the fillet arc):
    # Nodes: original SE chain east segment (from v=4342 to v=4286),
    # river left bank (riv_l_indices), and fillet beach (arc_beach_idx)
    texas_nodes_2d = []
    texas_global = []
    
    # Original boundary nodes in SE corner (y between -270 and -130, x > 240)
    se_orig_nodes = [v for v in se_chain if orig_verts[v][0] > 240 and orig_verts[v][1] <= -130]
    for v in se_orig_nodes:
        texas_nodes_2d.append([orig_verts[v][0], orig_verts[v][1]])
        texas_global.append(v)
        
    for i in range(len(riv_l_coords)):
        texas_nodes_2d.append([riv_l_coords[i][0], riv_l_coords[i][1]])
        texas_global.append(riv_l_indices[i])
        
    for i in range(N_ARC):
        texas_nodes_2d.append([beach_arc_pts[i][0], beach_arc_pts[i][1]])
        texas_global.append(arc_beach_idx[i])
        
    # 2-3 interior softening points
    for ix, iy, iz in [[210.0, -270.0, 4.5], [230.0, -250.0, 6.0]]:
        idx = curr_idx; se_verts.append([ix, iy, iz]); curr_idx += 1
        texas_nodes_2d.append([ix, iy])
        texas_global.append(idx)
        
    texas_nodes_2d = np.array(texas_nodes_2d)
    tri_tx = Delaunay(texas_nodes_2d)
    se_orig_set = set(se_orig_nodes)
    
    for simp in tri_tx.simplices:
        g0, g1, g2 = texas_global[simp[0]], texas_global[simp[1]], texas_global[simp[2]]
        if g0 in se_orig_set and g1 in se_orig_set and g2 in se_orig_set: continue
        
        p0, p1, p2 = texas_nodes_2d[simp[0]], texas_nodes_2d[simp[1]], texas_nodes_2d[simp[2]]
        d01 = math.hypot(p0[0]-p1[0], p0[1]-p1[1])
        d12 = math.hypot(p1[0]-p2[0], p1[1]-p2[1])
        d20 = math.hypot(p2[0]-p0[0], p2[1]-p0[1])
        if max(d01, d12, d20) > 48.0: continue
        
        cx = (p0[0] + p1[0] + p2[0]) / 3.0
        cy = (p0[1] + p1[1] + p2[1]) / 3.0
        if cx < 246.0 and cy > -268.0: continue # inside original map
        
        cross_z = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        idx0, idx1, idx2 = (g0, g2, g1) if cross_z < 0 else (g0, g1, g2)
        
        mat = 2 if cy < -260.0 else 3 # Steppe or Plains
        se_faces.append([mat, 0, 3, idx0, idx1, idx2])

    # Tamaulipas Land (South of Rio Grande):
    # Connects river right bank with original boundary v=3831, v=3830, v=3829
    for i in range(N_RIV - 1):
        r0, r1 = riv_r_indices[i], riv_r_indices[i+1]
        # Soften southern riverbank with small plateau quad
        p_tam = [riv_r_coords[i+1][0] - 8.0, riv_r_coords[i+1][1] - 8.0, 2.5]
        idx_tam = curr_idx; se_verts.append(p_tam); curr_idx += 1
        se_faces.append([2, 0, 3, r0, r1, idx_tam])
        
    print(f"Compact Southeast Rounded Corner completed: {len(se_verts)} vertices, {len(se_faces)} faces.")
    return se_verts, se_faces

def update_module_ini():
    """
    Unlocks camera viewport bounds for the extended western expanse (-700.0)
    and tight, un-bloated eastern/southern bounds (X=280.0, Y=-315.0).
    """
    for path in [MODULE_INI_REPO, MODULE_INI_WB]:
        if os.path.exists(path):
            with open(path, "r") as f:
                content = f.read()
            import re
            content = re.sub(r'map_min_x\s*=\s*[-\d\.]+', 'map_min_x   = -700.000000', content)
            content = re.sub(r'map_max_x\s*=\s*[-\d\.]+', 'map_max_x   = 285.000000', content)
            content = re.sub(r'map_min_y\s*=\s*[-\d\.]+', 'map_min_y   = -315.000000', content)
            content = re.sub(r'map_max_y\s*=\s*[-\d\.]+', 'map_max_y   = 280.000000', content)
            with open(path, "w") as f:
                f.write(content)
            print(f"Updated module.ini camera viewport bounds in {path}")

def save_and_deploy_map(final_verts, final_faces):
    lines = []
    lines.append(f"{len(final_verts)}\n")
    for v in final_verts:
        lines.append(f"{v[0]:.6f} {v[1]:.6f} {v[2]:.6f}\n")
        
    lines.append(f"{len(final_faces)}\n")
    for fc in final_faces:
        lines.append(f"  {fc[0]} {fc[1]}  {fc[2]}  {fc[3]}  {fc[4]}  {fc[5]}\n")
        
    content = "".join(lines)
    
    with open(MAP_PATH, "w") as f:
        f.write(content)
    print(f"-> Successfully saved map to {MAP_PATH}")
    
    if os.path.exists(os.path.dirname(WARBAND_MAP_PATH)):
        with open(WARBAND_MAP_PATH, "w") as f:
            f.write(content)
        print(f"-> Successfully deployed map to {WARBAND_MAP_PATH}")

if __name__ == "__main__":
    orig_verts, orig_faces = load_authentic_map()
    west_chain, se_chain = extract_boundary_chains(orig_verts, orig_faces)
    
    # 1. Build Westward Expansion (Pacific Ocean & Gulf of California)
    west_verts, west_faces, next_idx = build_western_expansion(orig_verts, orig_faces, west_chain, len(orig_verts))
    
    # 2. Build Compact Southeast Rounded Corner (Fillet Bay & Rio Grande Delta)
    se_verts, se_faces = build_compact_southeast_rounded_corner(orig_verts, orig_faces, se_chain, next_idx)
    
    # 3. Combine everything additively
    final_verts = orig_verts + west_verts + se_verts
    final_faces = orig_faces + west_faces + se_faces
    
    print("="*60)
    print(f"TOTAL MAP VERTICES: {len(final_verts)} (Orig 5492 + West {len(west_verts)} + SE {len(se_verts)})")
    print(f"TOTAL MAP FACES:    {len(final_faces)} (Orig 10708 + West {len(west_faces)} + SE {len(se_faces)})")
    print("="*60)
    
    save_and_deploy_map(final_verts, final_faces)
    update_module_ini()
