#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sculpt_4x_american_west_map.py
Real-DEM 1866 American West 4x Topographic Map Sculptor for 1866-Ultimate-WB.

Uses REAL Earth elevation data (AWS Open Data / Mapzen Terrarium DEM tiles, USGS/SRTM/GEBCO)
georeferenced directly to the authentic 1866 map's real-world coordinates:
  - Authentic 1866 bottom-right quadrant (5,492 verts, 10,708 faces, 100% untouched):
      X in [-234.074, 248.866] <-> Longitude 112.0°W .. 100.0°W
      Y in [-272.550, 269.281] <-> Latitude   28.0°N ..  37.0°N
  - Full 4x Expanded Map (2x West, 2x North):
      X in [-717.014, 248.866] <-> Longitude 124.0°W .. 100.0°W
      Y in [-272.550, 811.112] <-> Latitude   28.0°N ..  46.0°N

Features:
  - True Pacific Ocean coastline, Baja California, Gulf of California, San Francisco Bay,
    Monterey Bay, California Central Valley, Sierra Nevada, Cascade Range, Great Basin,
    Wasatch Range, Great Salt Lake, Colorado Plateau, Rocky Mountains, Black Hills, and Great Plains.
  - Real GPS-referenced major Western rivers (Colorado, Sacramento, San Joaquin, Snake,
    Platte, Arkansas, Missouri) with navigable river fords.
  - Zipper-stitched seamlessly onto the original 1866 map (0 non-manifold edges, upward normals).
  - Caches downloaded DEM tiles in tools/.dem_cache/ for instant subsequent runs.

Usage:
  # Run on your real local 1866_Ultimate_WB repo (reads map.txt, updates map.txt + module.ini):
  python3 tools/sculpt_4x_american_west_map.py

  # Preview mode without modifying local map.txt:
  python3 tools/sculpt_4x_american_west_map.py --preview-only --out-png preview.png
"""

import argparse
import io
import math
import os
import re
import urllib.request
import numpy as np
from PIL import Image, ImageDraw

# Default local paths matching tools/expand_map_4x_northwest_plains.py
REPO_DIR = "/home/wxm/项目/1011-1866/1866_ultimate_reboot"
GAME_MODULE_DIR = "/home/wxm/GOG Games/Mount Blade Warband/game/Modules/1866_Ultimate_WB"

# Warband 1866 terrain IDs (matching tools/render_map_to_png.py)
RT_WATER = 0            # Deep Water / Pacific Ocean / Gulf of California / Great Salt Lake
RT_MOUNTAIN = 1         # Western Red Sandstone / Impassable Mountain Ridge
RT_STEPPE = 2           # Steppe Plateau (Great Basin / High Plains)
RT_PLAINS = 3           # Great Plains / Central Valley
RT_SNOW = 4             # High Alpine Snow Peaks (Sierra / Rockies / Cascades)
RT_DESERT = 5           # Sonoran / Mojave / Great Basin Desert
RT_FORD = 7             # River Ford (passable crossing)
RT_RIVER = 8            # Major River Channel
RT_MTN_FOREST = 9       # Mountain Pine Forest (Sierra, Rockies, Cascades, Black Hills)
RT_STEPPE_FOREST = 10   # Steppe Woodland / Foothills
RT_FOREST = 11          # Valley & Coastal Forest (Pacific NW, River Valleys)
RT_SNOW_FOREST = 12     # Sub-alpine Snow Forest

PALETTE_RGB = {
    0: (24, 58, 104),
    1: (176, 82, 46),
    2: (196, 176, 128),
    3: (166, 162, 104),
    4: (242, 245, 248),
    5: (224, 194, 132),
    7: (106, 182, 228),
    8: (40, 114, 178),
    9: (60, 104, 54),
    10: (122, 138, 80),
    11: (70, 126, 54),
    12: (202, 216, 224),
}

# Authentic 1866 bottom-right quadrant bounding box <-> Real-World Geographic Extent
ORIG_X_MIN, ORIG_X_MAX = -234.074, 248.866
ORIG_Y_MIN, ORIG_Y_MAX = -272.550, 269.281
X_SEAM = -250.0
Y_SEAM = 285.0
SCALE_LINEAR = 2.0
X_NEW_MIN = ORIG_X_MAX - SCALE_LINEAR * (ORIG_X_MAX - ORIG_X_MIN)  # -717.014
Y_NEW_MAX = ORIG_Y_MIN + SCALE_LINEAR * (ORIG_Y_MAX - ORIG_Y_MIN)  #  811.112

# Georeferencing anchor: authentic 1866 quadrant = 112°W..100°W, 28°N..37°N
# Expanded 4x map = 124°W..100°W, 28°N..46°N
LON_MIN, LON_MAX = -124.0, -100.0
LAT_MIN, LAT_MAX = 28.0, 46.0

USER_AGENT = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"


def xy_to_lonlat(x, y):
    lon = LON_MIN + (x - X_NEW_MIN) / (ORIG_X_MAX - X_NEW_MIN) * (LON_MAX - LON_MIN)
    lat = LAT_MIN + (y - ORIG_Y_MIN) / (Y_NEW_MAX - ORIG_Y_MIN) * (LAT_MAX - LAT_MIN)
    return lon, lat


def lonlat_to_xy(lon, lat):
    x = X_NEW_MIN + (lon - LON_MIN) / (LON_MAX - LON_MIN) * (ORIG_X_MAX - X_NEW_MIN)
    y = ORIG_Y_MIN + (lat - LAT_MIN) / (LAT_MAX - LAT_MIN) * (Y_NEW_MAX - ORIG_Y_MIN)
    return x, y


# ---------------------------------------------------------------------------
# Real-World DEM Loader (AWS Open Data Mapzen Terrarium Tiles, Zoom 6)
# ---------------------------------------------------------------------------
def lonlat_to_tile_xy(lon, lat, z):
    n = 2 ** z
    tx = (lon + 180.0) / 360.0 * n
    lat_rad = math.radians(lat)
    ty = (1.0 - math.log(math.tan(lat_rad) + 1.0 / math.cos(lat_rad)) / math.pi) / 2.0 * n
    return tx, ty


class RealWorldDEM:
    """Downloads, caches, and bilinearly interpolates real Earth elevation (meters)."""

    def __init__(self, zoom=5, cache_dir=None):
        self.zoom = zoom
        self.cache_dir = cache_dir or os.path.join(os.path.dirname(os.path.abspath(__file__)), ".dem_cache")
        os.makedirs(self.cache_dir, exist_ok=True)
        self._load_mosaic()

    def _fetch_tile(self, x, y):
        fname = os.path.join(self.cache_dir, f"z{self.zoom}_{x}_{y}.png")
        if not os.path.exists(fname):
            url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{self.zoom}/{x}/{y}.png"
            last_err = None
            for attempt in range(4):
                try:
                    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
                    with urllib.request.urlopen(req, timeout=20) as resp:
                        data = resp.read()
                    if len(data) > 500:
                        with open(fname, "wb") as fh:
                            fh.write(data)
                        break
                except Exception as e:
                    last_err = e
            else:
                raise RuntimeError(f"Failed to fetch DEM tile {url}: {last_err}")
        img = Image.open(fname).convert("RGB")
        arr = np.array(img, dtype=np.float32)
        return (arr[:, :, 0] * 256.0 + arr[:, :, 1] + arr[:, :, 2] / 256.0) - 32768.0

    def _load_mosaic(self):
        tx0, ty0 = lonlat_to_tile_xy(LON_MIN - 0.5, LAT_MAX + 0.5, self.zoom)
        tx1, ty1 = lonlat_to_tile_xy(LON_MAX + 0.5, LAT_MIN - 0.5, self.zoom)
        self.ix0, self.ix1 = int(math.floor(tx0)), int(math.floor(tx1))
        self.iy0, self.iy1 = int(math.floor(ty0)), int(math.floor(ty1))

        cols = self.ix1 - self.ix0 + 1
        rows = self.iy1 - self.iy0 + 1
        print(f"Loading real Earth DEM (Terrarium z={self.zoom}, {cols}x{rows}={cols*rows} tiles)...")
        self.mosaic = np.zeros((rows * 256, cols * 256), dtype=np.float32)
        for ry, ty in enumerate(range(self.iy0, self.iy1 + 1)):
            for cx, tx in enumerate(range(self.ix0, self.ix1 + 1)):
                tile = self._fetch_tile(tx, ty)
                self.mosaic[ry * 256:(ry + 1) * 256, cx * 256:(cx + 1) * 256] = tile
        # Light land-only 3x3 smoothing (2 passes) to eliminate single-triangle DEM noise while preserving sharp coastlines
        land_mask = self.mosaic > 1.0
        for _ in range(2):
            m = self.mosaic
            padded = np.pad(m, 1, mode="edge")
            smooth = (
                padded[:-2, :-2] + 2 * padded[:-2, 1:-1] + padded[:-2, 2:]
                + 2 * padded[1:-1, :-2] + 4 * padded[1:-1, 1:-1] + 2 * padded[1:-1, 2:]
                + padded[2:, :-2] + 2 * padded[2:, 1:-1] + padded[2:, 2:]
            ) / 16.0
            self.mosaic = np.where(land_mask, smooth, m)
        print(f"DEM mosaic ready: shape={self.mosaic.shape}, elev=[{self.mosaic.min():.1f}m, {self.mosaic.max():.1f}m]")

    def sample_meters(self, lon, lat):
        tx, ty = lonlat_to_tile_xy(lon, lat, self.zoom)
        px = (tx - self.ix0) * 256.0
        py = (ty - self.iy0) * 256.0
        h, w = self.mosaic.shape
        px = max(0.0, min(w - 1.001, px))
        py = max(0.0, min(h - 1.001, py))
        x0, y0 = int(px), int(py)
        dx, dy = px - x0, py - y0
        v00 = self.mosaic[y0, x0]
        v10 = self.mosaic[y0, x0 + 1]
        v01 = self.mosaic[y0 + 1, x0]
        v11 = self.mosaic[y0 + 1, x0 + 1]
        return float((v00 * (1 - dx) + v10 * dx) * (1 - dy) + (v01 * (1 - dx) + v11 * dx) * dy)


# ---------------------------------------------------------------------------
# Real-World GPS Polylines for Major Western Rivers & Fords (lon, lat)
# ---------------------------------------------------------------------------
RIVERS_LONLAT = [
    # Colorado River (Rockies -> Grand Canyon -> Yuma -> Gulf of California)
    ([(-105.8, 40.3), (-107.3, 39.6), (-108.6, 39.1), (-109.6, 38.5), (-110.5, 37.5),
      (-111.5, 36.8), (-112.1, 36.1), (-113.5, 35.8), (-114.6, 36.0), (-114.6, 34.8),
      (-114.5, 33.6), (-114.6, 32.7), (-114.9, 31.8)], 5.6),
    # Sacramento & San Joaquin Rivers (California Central Valley -> SF Bay)
    ([(-122.4, 41.2), (-122.2, 40.1), (-121.8, 39.2), (-121.5, 38.6), (-122.1, 38.05)], 4.8),
    ([(-119.8, 36.8), (-120.8, 37.3), (-121.3, 37.95), (-122.0, 38.05)], 4.4),
    # Snake River (Yellowstone/Teton -> Southern Idaho Plain -> Oregon/Idaho border)
    ([(-110.7, 43.5), (-112.1, 43.5), (-112.9, 42.7), (-114.5, 42.6), (-116.0, 43.0),
      (-117.0, 43.8), (-116.8, 45.2), (-117.0, 46.1)], 5.0),
    # North & South Platte Rivers (Wyoming/Colorado Rockies -> Nebraska Great Plains)
    ([(-106.5, 41.2), (-106.3, 42.8), (-104.5, 42.2), (-102.5, 41.4), (-100.0, 41.1)], 5.0),
    # Arkansas River (Colorado Rockies -> Kansas Great Plains)
    ([(-106.3, 39.2), (-105.2, 38.4), (-103.5, 38.1), (-101.8, 38.0), (-100.0, 37.75)], 4.8),
    # Upper Missouri / Yellowstone River (Montana -> North Dakota)
    ([(-111.0, 45.7), (-109.5, 45.6), (-107.8, 46.0), (-105.8, 46.4), (-104.0, 47.9)], 5.2),
    ([(-104.2, 45.8), (-102.5, 45.2), (-100.3, 44.4), (-99.8, 43.5)], 5.0),
]

# Navigable historical river fords (lon, lat, radius_in_map_units)
FORDS_LONLAT = [
    (-114.6, 32.72, 14.0),  # Yuma Crossing (Colorado River)
    (-114.6, 34.84, 14.0),  # Needles / Beale's Crossing (Colorado River)
    (-111.5, 36.86, 14.0),  # Lee's Ferry (Colorado River)
    (-121.5, 38.58, 13.0),  # Sacramento Crossing
    (-114.5, 42.60, 14.0),  # Thousand Springs / Shoshone Falls Ford (Snake River)
    (-104.5, 42.20, 14.0),  # Fort Laramie Crossing (Platte River)
    (-101.2, 41.20, 14.0),  # North Platte Crossing (Oregon Trail)
    (-100.2, 37.76, 14.0),  # Dodge City / Cimarron Crossing (Arkansas River)
    (-103.5, 38.10, 14.0),  # Bent's Fort Crossing (Arkansas River)
]

RIVERS_XY = [([lonlat_to_xy(lon, lat) for lon, lat in pts], w) for pts, w in RIVERS_LONLAT]
FORDS_XY = [(*lonlat_to_xy(lon, lat), r) for lon, lat, r in FORDS_LONLAT]


def smoothstep(edge0, edge1, x):
    if edge1 == edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def dist_to_polyline(x, y, pts):
    best_d = 1e9
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        dx, dy = x1 - x0, y1 - y0
        l2 = dx * dx + dy * dy
        t = 0.0 if l2 < 1e-8 else max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / l2))
        d = math.hypot(x - (x0 + t * dx), y - (y0 + t * dy))
        if d < best_d:
            best_d = d
    return best_d


def seam_blend_factor(x, y):
    dx = max(0.0, X_SEAM - x) if y <= Y_SEAM else 1e6
    dy = max(0.0, y - Y_SEAM) if x >= X_SEAM else 1e6
    d = math.hypot(X_SEAM - x, y - Y_SEAM) if (x < X_SEAM and y > Y_SEAM) else min(dx, dy)
    return smoothstep(0.0, 52.0, d)


def meters_to_warband_z(elev_m):
    """Maps real Earth elevation (meters) to balanced Warband world-map Z relief."""
    if elev_m <= 0.0:
        # Ocean / Sea of Cortez shelf
        return max(-4.0, -0.8 + elev_m * 0.0012)
    # Gentle low-elevation land up to crisp 3D mountain relief (~38m max at 4000m Rockies/Sierra)
    return 1.2 + (elev_m / 115.0) + 0.0000012 * (elev_m ** 2)


def classify_real_biome(cx, cy, elev_m, slope_z):
    """Classifies real-world Western US/Mexico geography with smooth organic climate zones."""
    lon, lat = xy_to_lonlat(cx, cy)

    # 1. Pacific Ocean & Gulf of California (Sea of Cortez)
    if elev_m <= 1.0:
        return RT_WATER

    # Great Salt Lake (Utah: ~112.5°W, 41.15°N, flat lake floor ~1280m)
    if -113.15 <= lon <= -111.95 and 40.65 <= lat <= 41.70 and elev_m < 1300.0:
        return RT_WATER

    # 2. Major Western Rivers & Fords (outside original 1866 seam transition)
    if seam_blend_factor(cx, cy) > 0.25:
        for pts, half_w in RIVERS_XY:
            if dist_to_polyline(cx, cy, pts) < half_w:
                for fx, fy, fr in FORDS_XY:
                    if math.hypot(cx - fx, cy - fy) < fr:
                        return RT_FORD
                return RT_RIVER

    # 3. High Alpine Snow & Sub-Alpine Snow Forest (Sierra Nevada, Rockies, Cascades)
    snowline = 3180.0 - 95.0 * max(0.0, lat - 36.0)
    if elev_m > snowline:
        return RT_SNOW
    if elev_m > snowline - 360.0 and lat > 35.5:
        return RT_SNOW_FOREST

    # 4. High Impassable Mountain Ridges & Red Sandstone Escarpments
    if elev_m > 2650.0 or (elev_m > 1800.0 and slope_z < 0.72):
        # Colorado Plateau / Utah / Northern Arizona red sandstone country
        cp_dist = math.hypot((lon + 110.8) / 3.4, (lat - 36.8) / 2.6)
        if cp_dist < 1.15:
            return RT_MOUNTAIN
        return RT_MOUNTAIN if (elev_m > 2900.0 or slope_z < 0.66) else RT_MTN_FOREST

    # 5. Smooth Pacific Northwest & Northern California Coastal Forest (follows coast diagonally)
    # Coastal rainbelt boundary shifts east as latitude increases (Cascades/Northern Sierra)
    pnw_east_limit = -123.0 + 0.62 * max(0.0, lat - 36.8)
    if lon < pnw_east_limit and lat > 37.5:
        return RT_MTN_FOREST if elev_m > 750.0 else RT_FOREST

    # 6. California Central Valley & Coastal Plains (low elevation west of Sierra crest)
    sierra_crest_lon = -118.2 - 0.52 * max(0.0, lat - 35.0)
    if lon < sierra_crest_lon and 33.8 <= lat <= 40.6 and elev_m < 450.0:
        return RT_PLAINS

    # 7. Mountain Conifer Forests (Sierra flanks, Rockies, Cascades, Idaho, Black Hills)
    if elev_m > 2050.0 and lat > 34.0:
        return RT_MTN_FOREST
    if math.hypot((lon + 103.8) * 1.1, lat - 44.0) < 1.25 and elev_m > 1250.0:
        return RT_MTN_FOREST
    if lon < -111.5 and lat > 43.2 and elev_m > 1400.0:
        return RT_MTN_FOREST

    # 8. Smooth Aridity Index for Southwest Deserts (Baja, Sonoran, Mojave) vs Steppe
    # Hot arid core below ~35.8°N west of 110.5°W, tapering smoothly north into Great Basin
    aridity_lat = 35.8 + 0.35 * max(0.0, -114.0 - lon)
    if lat < aridity_lat and lon < -109.5 and elev_m < 1300.0:
        return RT_DESERT

    # 9. Colorado Plateau (red mesas & dry steppe)
    cp_dist = math.hypot((lon + 110.8) / 3.2, (lat - 37.2) / 2.4)
    if cp_dist < 1.0:
        if elev_m > 2050.0:
            return RT_MTN_FOREST
        return RT_MOUNTAIN if slope_z < 0.85 else RT_STEPPE

    # 10. Great Plains (East of Rockies Front Range: smooth transition around 105°W)
    plains_west = -105.0 - 0.15 * max(0.0, lat - 37.0)
    if lon > plains_west and elev_m < 1750.0:
        return RT_PLAINS if elev_m < 1450.0 else RT_STEPPE

    # 11. Great Basin & Snake River Plain (Nevada, Utah, SE Oregon, Southern Idaho)
    if elev_m > 1950.0:
        return RT_STEPPE_FOREST
    if elev_m < 1260.0 and lat < 40.5 and lon < -112.0:
        return RT_DESERT
    return RT_STEPPE


# ---------------------------------------------------------------------------
# Authentic Map I/O, Zipper Stitching & Topology Validation
# ---------------------------------------------------------------------------
def load_authentic_map(map_path):
    with open(map_path, "r") as f:
        nv = int(f.readline().strip())
        orig_verts = [list(map(float, f.readline().strip().split())) for _ in range(nv)]
        nf = int(f.readline().strip())
        orig_faces = [list(map(int, f.readline().strip().split())) for _ in range(nf)]
    orig_verts = orig_verts[:5492]
    orig_faces = orig_faces[:10708]
    print(f"Loaded authentic map: {len(orig_verts)} vertices, {len(orig_faces)} faces.")
    return orig_verts, orig_faces


def build_synthetic_authentic_quadrant(dem):
    """Uses real DEM even for the bottom-right quadrant in --preview-only mode."""
    nx, ny = 60, 66
    xs = np.linspace(ORIG_X_MIN, ORIG_X_MAX, nx)
    ys = np.linspace(ORIG_Y_MIN, ORIG_Y_MAX, ny)
    verts = []
    elevs = []
    for y in ys:
        for x in xs:
            lon, lat = xy_to_lonlat(float(x), float(y))
            em = dem.sample_meters(lon, lat)
            elevs.append(em)
            verts.append([float(x), float(y), meters_to_warband_z(em)])
    faces = []
    for r in range(ny - 1):
        for c in range(nx - 1):
            v00 = r * nx + c
            v10 = r * nx + (c + 1)
            v11 = (r + 1) * nx + (c + 1)
            v01 = (r + 1) * nx + c
            for i0, i1, i2 in [(v00, v10, v11), (v00, v11, v01)]:
                p0, p1, p2 = verts[i0], verts[i1], verts[i2]
                cx = (p0[0] + p1[0] + p2[0]) / 3.0
                cy = (p0[1] + p1[1] + p2[1]) / 3.0
                em = (elevs[i0] + elevs[i1] + elevs[i2]) / 3.0
                e1 = np.array(p1) - np.array(p0)
                e2 = np.array(p2) - np.array(p0)
                n = np.cross(e1, e2)
                nl = float(np.linalg.norm(n)) or 1e-6
                mat = classify_real_biome(cx, cy, em, abs(float(n[2])) / nl)
                faces.append([mat, 0, 3, i0, i1, i2])
    return verts, faces


def extract_seam_chains(orig_verts, orig_faces):
    directed_edges = {}
    for fc in orig_faces:
        v = fc[3:6]
        for ea, eb in [(v[0], v[1]), (v[1], v[2]), (v[2], v[0])]:
            directed_edges[(ea, eb)] = directed_edges.get((ea, eb), 0) + 1

    boundary_half_edges = {ea: eb for (ea, eb) in directed_edges if (eb, ea) not in directed_edges}
    ne_candidates = [v for v in boundary_half_edges if orig_verts[v][0] > 230 and orig_verts[v][1] > 245]
    ne_start = min(ne_candidates, key=lambda v: -(orig_verts[v][0] + orig_verts[v][1]))

    curr = ne_start
    north_chain = [curr]
    while True:
        nxt = boundary_half_edges.get(curr)
        if nxt is None:
            break
        north_chain.append(nxt)
        curr = nxt
        if orig_verts[curr][0] < -220 and orig_verts[curr][1] > 245:
            break

    nw_corner = curr
    west_chain = [nw_corner]
    curr = nw_corner
    while True:
        nxt = boundary_half_edges.get(curr)
        if nxt is None:
            break
        west_chain.append(nxt)
        curr = nxt
        if orig_verts[curr][0] < -220 and orig_verts[curr][1] < -255:
            break

    print(f"Extracted seams: North ({len(north_chain)} nodes), West ({len(west_chain)} nodes).")
    return north_chain, west_chain


def build_real_dem_4x_map(orig_verts, orig_faces, north_chain, west_chain, dem, step_target=5.8):
    nx_west = max(48, int(round((X_SEAM - X_NEW_MIN) / step_target)) + 1)
    nx_east = max(48, int(round((ORIG_X_MAX - X_SEAM) / step_target)) + 1)
    xs_west = np.linspace(X_NEW_MIN, X_SEAM, nx_west)
    xs_east = np.linspace(X_SEAM, ORIG_X_MAX, nx_east)[1:]
    all_xs = np.concatenate([xs_west, xs_east])
    NX_TOTAL = len(all_xs)

    ny_south = max(50, int(round((Y_SEAM - ORIG_Y_MIN) / step_target)) + 1)
    ny_north = max(50, int(round((Y_NEW_MAX - Y_SEAM) / step_target)) + 1)
    ys_south = np.linspace(ORIG_Y_MIN, Y_SEAM, ny_south)
    ys_north = np.linspace(Y_SEAM, Y_NEW_MAX, ny_north)[1:]
    all_ys = np.concatenate([ys_south, ys_north])
    NY_TOTAL = len(all_ys)

    west_coords = [orig_verts[v] for v in west_chain]
    north_coords = [orig_verts[v] for v in north_chain]

    def get_seam_west_z(y):
        for i in range(len(west_chain) - 1):
            y0, y1 = west_coords[i][1], west_coords[i + 1][1]
            if min(y0, y1) <= y <= max(y0, y1):
                t = (y - y0) / (y1 - y0) if abs(y1 - y0) > 1e-5 else 0.5
                return west_coords[i][2] + t * (west_coords[i + 1][2] - west_coords[i][2])
        return west_coords[int(np.argmin([abs(p[1] - y) for p in west_coords]))][2]

    def get_seam_north_z(x):
        for i in range(len(north_chain) - 1):
            x0, x1 = north_coords[i][0], north_coords[i + 1][0]
            if min(x0, x1) <= x <= max(x0, x1):
                t = (x - x0) / (x1 - x0) if abs(x1 - x0) > 1e-5 else 0.5
                return north_coords[i][2] + t * (north_coords[i + 1][2] - north_coords[i][2])
        return north_coords[int(np.argmin([abs(p[0] - x) for p in north_coords]))][2]

    new_verts = []
    new_elevs_m = {}
    grid_v_idx = {}
    curr_idx = len(orig_verts)

    for r, y in enumerate(all_ys):
        for c, x in enumerate(all_xs):
            if c > nx_west - 1 and r < ny_south - 1:
                continue

            lon, lat = xy_to_lonlat(float(x), float(y))
            elev_m = dem.sample_meters(lon, lat)
            dem_z = meters_to_warband_z(elev_m)
            blend = seam_blend_factor(float(x), float(y))

            if c == nx_west - 1 and r <= ny_south - 1:
                z = get_seam_west_z(float(y))
            elif r == ny_south - 1 and c >= nx_west - 1:
                z = get_seam_north_z(float(x))
            elif blend < 1.0:
                if c < nx_west - 1 and r <= ny_south - 1:
                    seam_z = get_seam_west_z(float(y))
                elif r > ny_south - 1 and c >= nx_west - 1:
                    seam_z = get_seam_north_z(float(x))
                else:
                    seam_z = 0.5 * (get_seam_west_z(Y_SEAM) + get_seam_north_z(X_SEAM))
                z = (1.0 - blend) * seam_z + blend * dem_z
            else:
                z = dem_z

            new_verts.append([float(x), float(y), float(z)])
            new_elevs_m[curr_idx] = elev_m
            grid_v_idx[(c, r)] = curr_idx
            curr_idx += 1

    all_verts = orig_verts + new_verts

    def make_classified_face(i0, i1, i2):
        p0, p1, p2 = all_verts[i0], all_verts[i1], all_verts[i2]
        e1x, e1y, e1z = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
        e2x, e2y, e2z = p2[0] - p0[0], p2[1] - p0[1], p2[2] - p0[2]
        nx_ = e1y * e2z - e1z * e2y
        ny_ = e1z * e2x - e1x * e2z
        nz_ = e1x * e2y - e1y * e2x
        if nz_ < 0:
            i1, i2 = i2, i1
            nx_, ny_, nz_ = -nx_, -ny_, -nz_
        nlen = math.sqrt(nx_ * nx_ + ny_ * ny_ + nz_ * nz_) or 1e-6
        slope_z = nz_ / nlen
        cx = (p0[0] + p1[0] + p2[0]) / 3.0
        cy = (p0[1] + p1[1] + p2[1]) / 3.0
        lon, lat = xy_to_lonlat(cx, cy)
        elev_m = dem.sample_meters(lon, lat)
        mat = classify_real_biome(cx, cy, elev_m, slope_z)
        return [mat, 0, 3, i0, i1, i2]

    new_faces = []
    for r in range(NY_TOTAL - 1):
        for c in range(NX_TOTAL - 1):
            v_bl = grid_v_idx.get((c, r))
            v_br = grid_v_idx.get((c + 1, r))
            v_tr = grid_v_idx.get((c + 1, r + 1))
            v_tl = grid_v_idx.get((c, r + 1))
            if v_bl is not None and v_br is not None and v_tr is not None and v_tl is not None:
                if (r + c) % 2 == 0:
                    new_faces.append(make_classified_face(v_bl, v_br, v_tr))
                    new_faces.append(make_classified_face(v_bl, v_tr, v_tl))
                else:
                    new_faces.append(make_classified_face(v_bl, v_br, v_tl))
                    new_faces.append(make_classified_face(v_br, v_tr, v_tl))

    def zipper_stitch(chain_a, chain_b):
        ia, ib = 0, 0
        na, nb = len(chain_a), len(chain_b)
        stitched = []
        while ia < na - 1 or ib < nb - 1:
            if ia == na - 1:
                tri = (chain_a[ia], chain_b[ib], chain_b[ib + 1])
                ib += 1
            elif ib == nb - 1:
                tri = (chain_a[ia], chain_b[ib], chain_a[ia + 1])
                ia += 1
            else:
                pa_n, pb_c = all_verts[chain_a[ia + 1]], all_verts[chain_b[ib]]
                pa_c, pb_n = all_verts[chain_a[ia]], all_verts[chain_b[ib + 1]]
                d_a = math.hypot(pa_n[0] - pb_c[0], pa_n[1] - pb_c[1])
                d_b = math.hypot(pa_c[0] - pb_n[0], pa_c[1] - pb_n[1])
                if d_a < d_b:
                    tri = (chain_a[ia], chain_b[ib], chain_a[ia + 1])
                    ia += 1
                else:
                    tri = (chain_a[ia], chain_b[ib], chain_b[ib + 1])
                    ib += 1
            stitched.append(make_classified_face(tri[0], tri[1], tri[2]))
        return stitched

    grid_west_seam = [grid_v_idx[(nx_west - 1, r)] for r in range(ny_south)]
    orig_west_seam = list(reversed(west_chain))
    new_faces.extend(zipper_stitch(grid_west_seam, orig_west_seam))

    grid_north_seam = [grid_v_idx[(c, ny_south - 1)] for c in range(nx_west - 1, NX_TOTAL)]
    orig_north_seam = list(reversed(north_chain))
    new_faces.extend(zipper_stitch(grid_north_seam, orig_north_seam))

    all_faces = orig_faces + new_faces
    print(f"Built real-DEM 4x map: {len(all_verts)} verts, {len(all_faces)} faces (grid {NX_TOTAL}x{NY_TOTAL}).")
    return all_verts, all_faces


def validate_topology(verts, faces, orig_face_count=0):
    assert len(verts) < 65535, f"Vertex count {len(verts)} exceeds Warband 65,535 limit!"
    edge_counts = {}
    orig_bad_winding = 0
    new_bad_winding = 0
    for idx, fc in enumerate(faces):
        v0, v1, v2 = fc[3], fc[4], fc[5]
        p0, p1, p2 = verts[v0], verts[v1], verts[v2]
        cz = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        if cz <= 0:
            if idx < orig_face_count:
                orig_bad_winding += 1
            else:
                new_bad_winding += 1
        for ea, eb in [(v0, v1), (v1, v2), (v2, v0)]:
            edge_counts[(ea, eb)] = edge_counts.get((ea, eb), 0) + 1
    non_manifold = sum(1 for cnt in edge_counts.values() if cnt > 1)
    boundary = sum(1 for (ea, eb) in edge_counts if (eb, ea) not in edge_counts)
    print(f"Topology check: non_manifold={non_manifold}, boundary_edges={boundary}, new_bad_winding={new_bad_winding} (orig_untouched={orig_bad_winding})")
    return non_manifold == 0 and new_bad_winding == 0


def write_map_txt(path, verts, faces):
    with open(path, "w") as f:
        f.write(f"{len(verts)}\n")
        for x, y, z in verts:
            f.write(f"{x:.6f} {y:.6f} {z:.6f}\n")
        f.write(f"{len(faces)}\n")
        for fc in faces:
            f.write(f"{fc[0]} {fc[1]} {fc[2]} {fc[3]} {fc[4]} {fc[5]}\n")
    print(f"Wrote {path}")


def update_module_ini(ini_path):
    if not os.path.exists(ini_path):
        return
    with open(ini_path, "r") as f:
        txt = f.read()
    replacements = {
        "map_min_x": f"{X_NEW_MIN - 13.0:.6f}",
        "map_max_x": f"{ORIG_X_MAX + 11.0:.6f}",
        "map_min_y": f"{ORIG_Y_MIN - 12.5:.6f}",
        "map_max_y": f"{Y_NEW_MAX + 14.0:.6f}",
    }
    for k, val in replacements.items():
        txt = re.sub(rf"^({k}\s*=\s*)[-0-9.]+", rf"\g<1>{val}", txt, flags=re.M)
    with open(ini_path, "w") as f:
        f.write(txt)
    print(f"Updated camera bounds in {ini_path}")


def render_clean_topography_png(verts, faces, out_png, width=1800):
    """Renders a pure, clean hillshaded topographic map with ZERO boxes or callout text."""
    va = np.array(verts, dtype=np.float32)
    min_x, max_x = float(va[:, 0].min()), float(va[:, 0].max())
    min_y, max_y = float(va[:, 1].min()), float(va[:, 1].max())
    height = int(round(width * (max_y - min_y) / (max_x - min_x)))

    img = Image.new("RGB", (width, height), (24, 58, 104))
    draw = ImageDraw.Draw(img)

    sun = np.array([-0.55, 0.50, 0.67], dtype=np.float32)
    sun /= np.linalg.norm(sun)

    sx = (width - 1) / (max_x - min_x)
    sy = (height - 1) / (max_y - min_y)

    def to_px(x, y):
        return (int(round((x - min_x) * sx)), int(round((max_y - y) * sy)))

    for fc in faces:
        mat = fc[0]
        p0, p1, p2 = va[fc[3]], va[fc[4]], va[fc[5]]
        n = np.cross(p1 - p0, p2 - p0)
        if n[2] < 0:
            n = -n
        nl = float(np.linalg.norm(n)) or 1e-6
        n /= nl
        shade = 1.0 if mat in (RT_WATER, RT_RIVER, RT_FORD) else (0.42 + 0.58 * max(0.0, float(np.dot(n, sun))))
        base = PALETTE_RGB.get(mat, (180, 165, 115))
        col = tuple(int(min(255, max(0, c * shade))) for c in base)
        pts = [to_px(p0[0], p0[1]), to_px(p1[0], p1[1]), to_px(p2[0], p2[1])]
        draw.polygon(pts, fill=col)

    img.save(out_png)
    print(f"Rendered pure topography PNG: {out_png} ({width}x{height})")


def main():
    parser = argparse.ArgumentParser(description="Real-DEM 1866 American West 4x map sculptor.")
    parser.add_argument("--map-in", default=os.path.join(REPO_DIR, "map.txt"))
    parser.add_argument("--step", type=float, default=5.8, help="Grid step in map units (default 5.8)")
    parser.add_argument("--zoom", type=int, default=5, help="Terrarium DEM tile zoom (default 5)")
    parser.add_argument("--preview-only", action="store_true", help="Render pure real-DEM preview without writing map.txt")
    parser.add_argument("--out-png", default="american_west_4x_real_dem_topography.png")
    args = parser.parse_args()

    dem = RealWorldDEM(zoom=args.zoom)

    # Auto-locate real map.txt: prefer --map-in, fall back to GAME_MODULE_DIR/map.txt
    wb_map = os.path.join(GAME_MODULE_DIR, "map.txt")
    resolved_map_in = None
    if not args.preview_only:
        for cand in [args.map_in, wb_map]:
            if cand and os.path.exists(cand):
                resolved_map_in = cand
                break

    if args.preview_only or resolved_map_in is None:
        if not args.preview_only:
            print(f"WARNING: Could not find map.txt at {args.map_in} or {wb_map}! Falling back to preview-only.")
        else:
            print("Running in preview-only mode (real DEM across full 4x extent)...")
        orig_verts, orig_faces = build_synthetic_authentic_quadrant(dem)
    else:
        print(f"Using real authentic map source: {resolved_map_in}")
        bak_path = resolved_map_in + ".orig_1866_bak"
        if not os.path.exists(bak_path):
            import shutil
            shutil.copy2(resolved_map_in, bak_path)
            print(f"Saved original backup: {bak_path}")
        orig_verts, orig_faces = load_authentic_map(resolved_map_in)

    north_chain, west_chain = extract_seam_chains(orig_verts, orig_faces)
    all_verts, all_faces = build_real_dem_4x_map(orig_verts, orig_faces, north_chain, west_chain, dem, step_target=args.step)
    ok = validate_topology(all_verts, all_faces, orig_face_count=len(orig_faces))
    if not ok:
        raise RuntimeError("Topology validation failed!")

    if not args.preview_only and resolved_map_in is not None:
        if os.path.exists(REPO_DIR):
            write_map_txt(os.path.join(REPO_DIR, "map.txt"), all_verts, all_faces)
            update_module_ini(os.path.join(REPO_DIR, "module.ini"))
        if os.path.exists(GAME_MODULE_DIR):
            write_map_txt(wb_map, all_verts, all_faces)
            update_module_ini(os.path.join(GAME_MODULE_DIR, "module.ini"))

    render_clean_topography_png(all_verts, all_faces, args.out_png)


if __name__ == "__main__":
    main()
