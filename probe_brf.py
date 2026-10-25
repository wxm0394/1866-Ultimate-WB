import sys
import os

# Add addon path to sys.path
addon_path = "/home/wxm/.config/blender/4.0/scripts/addons"
if addon_path not in sys.path:
    sys.path.append(addon_path)

import blender_warband_sco as bw

brf_path = "/home/wxm/项目/1011-1866/1866_ultimate_reboot/Resource/1866_flora.brf"
meshes, mesh_mats, materials = bw.parse_brf(brf_path, wanted=set())
print(f"Meshes in {os.path.basename(brf_path)}:")
for m in sorted(mesh_mats.keys()):
    print(f"  {m}")
