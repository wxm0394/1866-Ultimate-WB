[RVR_PORT_SIG] Roverside -> 1866_Ultimate_WB Integration Manifest
Date: 2026-11-28
Signature Tag: [RVR_PORT_SIG]
Source Module: /home/wxm/GOG Games/Mount Blade Warband/game/Modules/Roverside/

1. Scene Viewer Submenu (Original ep=0 Public Toilet spawn preserved):
   - Menu: menu_unimplemented_scenes -> mno_rvr_hub -> menu_roverside_scenes (14 subscene teleports + Back)
   - Subscenes: Public Toilet (ep=0), Derby City Diorama (Z=172.1), Police Station, Basement #1 & #2,
     Factory, Fight Club, Apartment 1F, Freddy Apartment 2F, Apartment Stove Room, Corner Shop,
     Storehouse, Workers Barracks, Hideout Shelter.
   - Teleport Mechanism: trp_player slot 499 + mst_town_default ti_after_mission_start (-20.0) trigger
     gated strictly on store_current_scene == scn_roverside_1_summer (index 626).

2. Ported Weapons, Firearms & 1920s Outfits (62 items, all suffixed _[RVR]):
   - item_kinds1.txt: inserted 62 items (itm_rvr_*) before itm_items_end (count 829 -> 891).
   - itm_rvr_smith_wesson_36 converted to real itp_type_pistol using 1866 gunfire trigger & rvr_revolver_01 mesh.
   - itm_rvr_bullets converted to real itp_type_bullets using rvr_ammo_revolver_01 mesh.
   - Available in:
     * Camp -> Cheat -> Find Item (menu_cheat_find_item updated to new itm_items_end)
     * Saloon Upstairs -> Backroom Black Market Fence (trp_blackmarket_fence stocked with 55 items)

3. Added Resource BRFs:
   - rvr_clothes.brf, rvr_clothes_02.brf (plus earlier 15 scene/material/shader BRFs & 324 DDS textures).

4. Backups (*.bak_before_roverside):
   - module.ini, scene_props.txt, scenes.txt, menus.txt, item_kinds1.txt, troops.txt, mission_templates.txt, scripts.txt
