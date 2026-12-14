#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import math
import numpy as np

# Load authentic map
MAP_PATH = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/map.txt"
with open(MAP_PATH, "r") as f:
    nv = int(f.readline().strip())
    orig_verts = [list(map(float, f.readline().strip().split())) for _ in range(nv)][:5492]
    nf = int(f.readline().strip())
    orig_faces = [list(map(int, f.readline().strip().split())) for _ in range(nf)][:10708]

directed_edges = {}
for i, fc in enumerate(orig_faces):
    v = fc[3:6]
    for ea, eb in [(v[0], v[1]), (v[1], v[2]), (v[2], v[0])]:
        directed_edges[(ea, eb)] = directed_edges.get((ea, eb), 0) + 1

boundary_half_edges = {}
for (ea, eb), cnt in directed_edges.items():
    if (eb, ea) not in directed_edges:
        boundary_half_edges[ea] = eb

# NE corner to NW corner (North Chain)
ne_start = min([v for v in boundary_half_edges if orig_verts[v][0] > 240 and orig_verts[v][1] > 250], key=lambda v: -(orig_verts[v][0] + orig_verts[v][1]))
curr = ne_start
north_chain = [curr]
while True:
    nxt = boundary_half_edges.get(curr)
    if nxt is None: break
    north_chain.append(nxt)
    curr = nxt
    if orig_verts[curr][0] < -220 and orig_verts[curr][1] > 250:
        break

nw_corner = curr
west_chain = [nw_corner]
curr = nw_corner
while True:
    nxt = boundary_half_edges.get(curr)
    if nxt is None: break
    west_chain.append(nxt)
    curr = nxt
    if orig_verts[curr][0] < -220 and orig_verts[curr][1] < -255:
        break

sw_corner = curr

print(f"Extracted North chain: {len(north_chain)} nodes, West chain: {len(west_chain)} nodes.")

# Scale factor
SCALE = 4.0
X_min, X_max = -234.074, 248.866
Y_min, Y_max = -272.550, 269.281
W = X_max - X_min
H = Y_max - Y_min

X_new_min = X_max - SCALE * W
Y_new_max = Y_min + SCALE * H
X_seam = -250.0
Y_seam = 285.0

print(f"Grand Box: X [{X_new_min:.2f}, {X_max:.2f}], Y [{Y_min:.2f}, {Y_new_max:.2f}]")

# Build Extension Grid
# 1. West Grid columns (from X_new_min to X_seam)
nx_west = 45
xs_west = np.linspace(X_new_min, X_seam, nx_west)

# 2. East Grid columns (from X_seam to X_max)
nx_east = 18
xs_east = np.linspace(X_seam, X_max, nx_east)[1:] # exclude X_seam duplicate

all_xs = np.concatenate([xs_west, xs_east])
NX_TOTAL = len(all_xs)

# 3. South Grid rows (from Y_min to Y_seam)
ny_south = 18
ys_south = np.linspace(Y_min, Y_seam, ny_south)

# 4. North Grid rows (from Y_seam to Y_new_max)
ny_north = 45
ys_north = np.linspace(Y_seam, Y_new_max, ny_north)[1:] # exclude Y_seam duplicate

all_ys = np.concatenate([ys_south, ys_north])
NY_TOTAL = len(all_ys)

print(f"Grid resolution: {NX_TOTAL} cols x {NY_TOTAL} rows.")

new_verts = []
new_faces = []
curr_idx = len(orig_verts)

# We map (col, row) to global vertex index
grid_v_idx = {}

# Only instantiate vertices that are NOT strictly inside the authentic map quadrant
for r, y in enumerate(all_ys):
    for c, x in enumerate(all_xs):
        # Strict interior of original quadrant: c > nx_west - 1 and r < ny_south - 1
        if c > nx_west - 1 and r < ny_south - 1:
            continue

        z = 6.000000
        new_verts.append([x, y, z])
        grid_v_idx[(c, r)] = curr_idx
        curr_idx += 1

print(f"Created {len(new_verts)} grid vertices.")

# Create regular quad faces
for r in range(NY_TOTAL - 1):
    for c in range(NX_TOTAL - 1):
        v_bl = grid_v_idx.get((c, r))
        v_br = grid_v_idx.get((c+1, r))
        v_tr = grid_v_idx.get((c+1, r+1))
        v_tl = grid_v_idx.get((c, r+1))

        if v_bl is not None and v_br is not None and v_tr is not None and v_tl is not None:
            # Winding order: counter-clockwise (bl -> br -> tr, bl -> tr -> tl)
            new_faces.append([3, 0, 3, v_bl, v_br, v_tr])
            new_faces.append([3, 0, 3, v_bl, v_tr, v_tl])

print(f"Created {len(new_faces)} regular quad grid faces.")

# Zipper Stitching
# A. West Seam:
# Polyline A: grid column at c = nx_west - 1, from r = 0 up to r = ny_south - 1
grid_west_seam_idx = [grid_v_idx[(nx_west - 1, r)] for r in range(ny_south)]
grid_west_seam_coords = [[new_verts[i - len(orig_verts)][0], new_verts[i - len(orig_verts)][1]] for i in grid_west_seam_idx]

# Polyline B: original west_chain. Note west_chain goes from NW (r=high) to SW (r=low).
# Reverse it so both go from South (r=0) to North!
orig_west_seam_idx = list(reversed(west_chain))
orig_west_seam_coords = [[orig_verts[i][0], orig_verts[i][1]] for i in orig_west_seam_idx]

# Zipper between grid_west_seam and orig_west_seam
ia = 0
ib = 0
na = len(grid_west_seam_idx)
nb = len(orig_west_seam_idx)

while ia < na - 1 or ib < nb - 1:
    if ia == na - 1:
        f = (grid_west_seam_idx[ia], orig_west_seam_idx[ib], orig_west_seam_idx[ib+1])
        ib += 1
    elif ib == nb - 1:
        f = (grid_west_seam_idx[ia], orig_west_seam_idx[ib], grid_west_seam_idx[ia+1])
        ia += 1
    else:
        pa_next = grid_west_seam_coords[ia+1]
        pb_curr = orig_west_seam_coords[ib]
        d_a = math.hypot(pa_next[0] - pb_curr[0], pa_next[1] - pb_curr[1])

        pa_curr = grid_west_seam_coords[ia]
        pb_next = orig_west_seam_coords[ib+1]
        d_b = math.hypot(pa_curr[0] - pb_next[0], pa_curr[1] - pb_next[1])

        if d_a < d_b:
            f = (grid_west_seam_idx[ia], orig_west_seam_idx[ib], grid_west_seam_idx[ia+1])
            ia += 1
        else:
            f = (grid_west_seam_idx[ia], orig_west_seam_idx[ib], orig_west_seam_idx[ib+1])
            ib += 1

    # Check winding
    p0 = orig_verts[f[0]] if f[0] < len(orig_verts) else new_verts[f[0] - len(orig_verts)]
    p1 = orig_verts[f[1]] if f[1] < len(orig_verts) else new_verts[f[1] - len(orig_verts)]
    p2 = orig_verts[f[2]] if f[2] < len(orig_verts) else new_verts[f[2] - len(orig_verts)]
    cross_z = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
    ordered = (f[0], f[2], f[1]) if cross_z < 0 else (f[0], f[1], f[2])
    new_faces.append([3, 0, 3, ordered[0], ordered[1], ordered[2]])

print(f"Stitched West Seam. Total faces now: {len(new_faces)}")

# B. North Seam:
# Polyline A: grid row at r = ny_south - 1, from c = nx_west - 1 to c = NX_TOTAL - 1
grid_north_seam_idx = [grid_v_idx[(c, ny_south - 1)] for c in range(nx_west - 1, NX_TOTAL)]
grid_north_seam_coords = [[new_verts[i - len(orig_verts)][0], new_verts[i - len(orig_verts)][1]] for i in grid_north_seam_idx]

# Polyline B: original north_chain. Note north_chain goes from NE (X~246) to NW (X~-223).
# Reverse it so both go from West (X~-223) to East (X~246)!
orig_north_seam_idx = list(reversed(north_chain))
orig_north_seam_coords = [[orig_verts[i][0], orig_verts[i][1]] for i in orig_north_seam_idx]

ia = 0
ib = 0
na = len(grid_north_seam_idx)
nb = len(orig_north_seam_idx)

while ia < na - 1 or ib < nb - 1:
    if ia == na - 1:
        f = (grid_north_seam_idx[ia], orig_north_seam_idx[ib], orig_north_seam_idx[ib+1])
        ib += 1
    elif ib == nb - 1:
        f = (grid_north_seam_idx[ia], orig_north_seam_idx[ib], grid_north_seam_idx[ia+1])
        ia += 1
    else:
        pa_next = grid_north_seam_coords[ia+1]
        pb_curr = orig_north_seam_coords[ib]
        d_a = math.hypot(pa_next[0] - pb_curr[0], pa_next[1] - pb_curr[1])

        pa_curr = grid_north_seam_coords[ia]
        pb_next = orig_north_seam_coords[ib+1]
        d_b = math.hypot(pa_curr[0] - pb_next[0], pa_curr[1] - pb_next[1])

        if d_a < d_b:
            f = (grid_north_seam_idx[ia], orig_north_seam_idx[ib], grid_north_seam_idx[ia+1])
            ia += 1
        else:
            f = (grid_north_seam_idx[ia], orig_north_seam_idx[ib], orig_north_seam_idx[ib+1])
            ib += 1

    p0 = orig_verts[f[0]] if f[0] < len(orig_verts) else new_verts[f[0] - len(orig_verts)]
    p1 = orig_verts[f[1]] if f[1] < len(orig_verts) else new_verts[f[1] - len(orig_verts)]
    p2 = orig_verts[f[2]] if f[2] < len(orig_verts) else new_verts[f[2] - len(orig_verts)]
    cross_z = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
    ordered = (f[0], f[2], f[1]) if cross_z < 0 else (f[0], f[1], f[2])
    new_faces.append([3, 0, 3, ordered[0], ordered[1], ordered[2]])

print(f"Stitched North Seam. Total faces now: {len(new_faces)}")

# Check Manifoldness
all_verts = orig_verts + new_verts
all_faces = orig_faces + new_faces

edges = {}
for i, fc in enumerate(all_faces):
    v = fc[3:6]
    for ea, eb in [(v[0], v[1]), (v[1], v[2]), (v[2], v[0])]:
        edge = tuple(sorted((ea, eb)))
        edges[edge] = edges.get(edge, 0) + 1

nm_edges = [e for e, cnt in edges.items() if cnt > 2]
print(f"TOTAL MAP VERTICES: {len(all_verts)} (Orig 5492 + New {len(new_verts)})")
print(f"TOTAL MAP FACES:    {len(all_faces)} (Orig 10708 + New {len(new_faces)})")
print(f"Non-manifold edges: {len(nm_edges)}")
