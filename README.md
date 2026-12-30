# 1866 Ultimate WB

> ⚠️ **v2 (8-Kingdom Update, starting from commit `987f1eb`) is NOT compatible with older saves.** Adding new kingdoms and merchants shifted faction, troop, and town IDs; loading an older save will corrupt state. Please **start a new game** (the mod displays a one-time warning popup if an old save is detected).

## Building from Source

1. Prepare Mount & Blade: Warband and **Python 2.7** (`build_module.sh` invokes `/usr/bin/python2`).
2. Update `export_dir` in `ModuleSystem/module_info.py` to point to your `Modules/1866_Ultimate_WB/` directory.
3. Supply assets excluded from this repository:
   - `Textures/` (gitignored; copy from the release package)
   - `Resource/materials_grounds.brf`, `Resource/extra_anims.brf` (loaded by `module.ini`)

   Run `python tools/check_resources.py` and confirm it prints `OK` before proceeding.
4. (Only when editing the 4-kingdom expansion content) run `python3 add_4_new_kingdoms.py`. The script is idempotent, regenerates `ID_factions.py` / `ID_troops.py` / `ID_party_templates.py`, and self-checks merchant offsets.
5. Run `bash ModuleSystem/build_module.sh` (Windows: `build_module.bat`).

## Town Range Conventions (Read Before Editing Code)

| Range | Contents |
|---|---|
| `p_town_1` – `p_town_9` | Original main towns |
| `p_town_1b` – `p_village_17b` | Inns (minor strongholds held by gangs) |
| `p_town_placeholder_01` – `06` | Frontier towns for Kingdoms 5–8 (**treated as full towns**) |
| `p_town_placeholder_07` – `10` | Disabled placeholders |

Legacy code checks `[p_town_1b, p_castle_1)` to detect inns. Because that range now also spans the frontier towns, always pair it with `(neg|is_between, x, frontier_towns_begin, frontier_towns_end)` (constants defined in `module_constants.py`).

Town merchants are indexed by offset: `trp_town_1_<type> + (town - p_town_1)`. `verify_merchant_offsets()` in `add_4_new_kingdoms.py` enforces this invariant—never break the offset alignment when inserting new towns or merchants.

---

# Overview and features
This is my attempt to port the excellent 1866 mod for Mount & Blade over to Warband. On Warband, it immediately grants several benefits over the native M&B version:
- Ctrl+space fast forward time
- Widescreen aspect ratio
- No more frequent crashing due to RGL Error- Unable to restore vertex buffer

Features were also added/fixed:
- Kills made with shotguns now grant experience

# Installation
Unzip the files into the directory "<your Mount&Blade Warband folder>\Modules\1866 for Warband"

# Issues
Several issues persist:
- No multiplayer (Yet!)
- Enemies that spawn in That Town spawn immediately instead of after triggering them
- No sitting animation for NPCs in saloons

# Credits
- Credits to the original developers of the 1866 mod.
- Credits to swyter of The Last Days of the Third Age mod, hosted at https://github.com/tldmod/tldmod. TLD's source code is invaluable as reference for the differences between M&B Native and M&B Warband. Also, I copied the code to transit to the Quick Battle presentation screen when the "Quick Battle" menu item is clicked. Last but not least, the mod is hosted as a Github repo, mimicking TLD.
- The post that inspired me to port the mod:
https://forums.taleworlds.com/index.php?threads/a-1866-for-warband-that-works-a-story-of-bugs-and-promise.321417/


# Disclaimer
This is my first time making Warband mods and first time using Github so expect lots of mistakes along the way
