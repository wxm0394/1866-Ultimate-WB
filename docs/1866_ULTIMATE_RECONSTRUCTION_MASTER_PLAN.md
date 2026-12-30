# 1866 Ultimate WB Full-Spectrum Reconstruction Master Plan

> **Codename**: `1866-Ultimate-Reboot`  
> **Foundation**: Clean recompilation from Mount & Blade: Warband 1.174 native `ModuleSystem` source  
> **Technical Goal**: Eliminate the three fatal 1.011-to-Warband port regressions (opcode shifts, keybinding mismatches, and animation index offsets), unify the best mechanics across the 1866 lineage (FYM / RLD / WRL / RCN) with external systems (Dickplomacy saloon/adult framework, 1755/ACW infantry volley fire & artillery physics), expand the overworld topology, weave 8 handcrafted quests into an interconnected main storyline, and populate curated scenes across the frontier.

---

## Table of Contents
1. [Overall Reconstruction Architecture & Dependency Topology](#1-overall-reconstruction-architecture--dependency-topology)
2. [Phase 1: Foundation Hardening & Critical Bug Fixes](#2-phase-1-foundation-hardening--critical-bug-fixes)
3. [Phase 2: Entity Skeleton & Boundary Constant Lock-In](#3-phase-2-entity-skeleton--boundary-constant-lock-in)
4. [Phase 3: Lineage & External Mechanics Integration](#4-phase-3-lineage--external-mechanics-integration)
5. [Phase 4: Main Questline & Webbed Narrative](#5-phase-4-main-questline--webbed-narrative)
6. [Phase 5: Scene Deployment, Polish & Economic Balance](#6-phase-5-scene-deployment-polish--economic-balance)
7. [Implementation Roadmap & Milestones](#7-implementation-roadmap--milestones)

---

## 1. Overall Reconstruction Architecture & Dependency Topology

```mermaid
flowchart TD
    subgraph P1["Phase 1: Foundation Hardening & Bug Fixes"]
        B1["Fix ModuleSystem broom prop typo"]
        B2["Merge 6 WRL null-pointer / div-by-zero guards"]
        B3["Merge WRL free-roaming Deathcam"]
        B4["Configure module.ini for 500-troop battles"]
    end

    subgraph P2["Phase 2: Skeleton Topology & Slot Reservation"]
        S1["Finalize hybrid nude body armor (0 skin slots consumed)"]
        S2["Replace module_animations.py unused_human_anim_44~57 (14 anims)"]
        S3["Lock module_constants.py: slot_town_has_brothel = 300 etc."]
        S4["Reserve overworld slots: 10 towns / 10 castles / 20 villages (pf_disabled)"]
        S5["Reserve troop & item slots: madam / dancer / courtesan / camera anchor"]
        S6["Reserve ACW bayonet & club-grip rifle slots (lock items_end)"]
    end

    subgraph P3["Phase 3: Lineage & External Mechanics Integration"]
        M1["Translate Dickplomacy WRECK syntax to standard ModuleSystem"]
        M2["Western saloon second-floor brothel overhaul (cents weekly rent + RCN scene)"]
        M3["Multi-pose adult scene (mt_fucking) & toggle ($g_sexual_content)"]
        M4["RLD Chain Gang field prisoner buyer"]
        M5["1755/ACW multi-rank infantry volley fire & cannonball ragdoll physics"]
        M6["ACW bayonet thrust & X-key reverse-grip gunstock melee (itm_*_melee / itm_*_club)"]
    end

    subgraph P4["Phase 4: Main Questline & Webbed Narrative"]
        Q1["Upgrade saloon brothel into Western underworld intel & sabotage hub"]
        Q2["Defeat/captivity escape branches & custom female NPC (Rachel/Maria/outlaw) arcs"]
        Q3["Connect 8 handcrafted quests (Dollars treasure, Cottonwood gravedigger, railroad tycoon)"]
        Q4["Integrate train heist & steamboat boarding as main-quest set-pieces"]
    end

    subgraph P5["Phase 5: Scene Deployment & Tuning"]
        SC1["Populate new settlements from curated 1860s/1755/ACW scenes"]
        SC2["Assign differentiated saloon sub-scenes & dedicated BGM per Western town"]
        SC3["Tune firearm dispersion, pawnshop economy & import/export trade loops"]
    end

    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

---

## 2. Phase 1: Foundation Hardening & Critical Bug Fixes

Ensure the baseline compiles and runs cleanly before layering new systems.

### 1.1 Fix Native Source Prop Typo
- **File**: `ModuleSystem/module_mission_templates.py` (lines 565–578)
- **Issue**: The scene weapon spawn trigger counted instances of `spr_item_mighty_broom` and `spr_item_stones_of_death`, but the inner `scene_prop_get_instance` mistakenly referenced `"spr_item_broom"`.
- **Fix**: Query the matching scene prop IDs.

### 1.2 Merge 6 `WRL` Null-Pointer & Guard Patches
1. **`Trigger #01~#04`**: Properly close `try_begin` blocks in town merchant restock scripts.
2. **`SimpleTrigger #009`**: Reset negative mercenary contract durations defensively to prevent infinite free-service loops.
3. **`SimpleTrigger #042`**: Exclude `fac_commoners` when validating active factions to eliminate sporadic null-reference errors.
4. **`SimpleTrigger #076` & `#101`**: Add `party_is_active` checks so bank interest collection does not misfire for eliminated factions.
5. **`SimpleTrigger #090`**: Fix `else_try` loop in post-bank-robbery posse spawning to prevent infinite lawman spawns.
6. **Street & Graveyard Duel Guard**: Add `(neg|conversation_screen_is_active)` to `mst_graveyard_duel` and `mst_street_duel` so drawing early during dialogue cannot trigger false-cheat flags.

### 1.3 Merge `WRL` Free-Roaming Deathcam
- Firearms make early player knockouts common; introduce smooth `mission_cam_*` free-camera roaming (exit via `Tab`).
- **Architectural Benefit**: Shares the same free-camera primitives used by Phase 3's multi-angle scene camera.

### 1.4 Configure `module.ini` Battle Size
- Set `battle_size_min = 1` and `battle_size_max = 500`.

---

## 3. Phase 2: Entity Skeleton & Boundary Constant Lock-In `[Implemented & Verified 2026-10-30]`

### 2.1 Hybrid Body & Skeleton Architecture (0 Skin Slots Consumed)
- **Engine Constraint**:
  - Warband's `tf_skin_mask = 0x0F` hard-caps races/skins at **16 total (0–15)**. `1866_Ultimate_WB` already uses 13 skins, leaving only 3 free slots (13, 14, 15).
  - Native 1866 `man_body8.dds` bakes black trousers onto the lower texture, and the native `man_body` mesh models integrated breeches.
- **Final Design — Full-Body Override Armor (0 Skin Slots Consumed)**:
  1. **Male Hybrid Mesh (`mesh_1866_male_nude_hybrid`)**:
     - **Upper body (`Z >= 0.95`)**: Retains native 1866 `man_body` / `indian_body` geometry and UVs, reading `man_body8.dds` / `indian_body.dds` directly for seamless neck/torso skin-tone parity across ethnicities.
     - **Lower body (`Z < 0.95`)**: Replaces the native trousers mesh with `RCN/Resource/NUDE.brf` `malebody` + `malefoot_l` geometry with vertex-color seam blending at the waist.
     - **Dual Rating Variants**: Exports both full (`itm_nude_male_full_*`, `$g_sexual_content = 2`) and clean (`itm_nude_male_clean_*`) variants.
  2. **Female High-Detail Override (`itm_nude_female_hd`)**:
     - Uses `femalebody` + `femalefoot_l` + `femalehand_l` from `RCN/Resource/NUDE.brf` with `hds_femalebody_1.dds` diffuse and `hds_femalebody_n.dds` / `hds_femalebody_n2.dds` normal/specular maps.
  3. **Lossless Override & Restore**:
     - Flagged `itp_type_body_armor | itp_covers_legs` and applied strictly inside `mt_fucking` via `mission_tpl_entry_add_override_item` + `af_override_everything`, automatically restoring original gear on exit.
  4. **Key Advantages**:
     - Consumes **0 skin slots**, preserving the remaining 3 slots for future factions/ethnicities.
     - Zero `troop_set_type` save mutations, eliminating legacy permanent-naked-NPC save corruption.

### 2.2 In-Place Animation Slot Replacement (`module_animations.py`)
- Never append animations past the end of the table (which breaks existing indices).
- Replace `unused_human_anim_44` through `unused_human_anim_57` **in place** (14 animations total: 12 adult poses + 2 saloon dance loops), keeping the total animation count fixed at **753**.

### 2.3 Settlement Slot Constants (`module_constants.py`)
Reserve unused slots `300–306`:
```python
# ----------------------------------------------------------------------
# 1866 Saloon Brothel System Slots (Phase 2 Reserved)
# ----------------------------------------------------------------------
slot_town_has_brothel              = 300  # 0: none, 1: player-owned, 2: independent
slot_town_brothel_num_workers      = 301  # Active dancers/workers
slot_town_brothel_weekly_income    = 302  # Weekly net revenue (cents)
slot_town_brothel_security_level   = 303  # Security/bouncer level
slot_town_brothel_intel_network    = 304  # Intel tier (0~3)
slot_town_brothel_days_untended    = 305  # Days untended
slot_troop_orig_skin_type          = 306  # Original skin backup (reserved)
```

### 2.4 Overworld Party Placeholder Buffering (`module_parties.py`)
Pre-allocate disabled placeholders to freeze `towns_end`, `castles_end`, and `villages_end`:
- 10 towns (`town_placeholder_01 ~ 10`, `pf_disabled | pf_town`)
- 10 castles (`castle_placeholder_01 ~ 10`, `pf_disabled | pf_castle`)
- 20 villages (`village_placeholder_01 ~ 20`, `pf_disabled | pf_village`)

### 2.5 Base Troops & Items Reservation
- Troops: `trp_brothel_madam`, `trp_prostitute`, `trp_courtesan`, `trp_sex_cam_dummy`.
- Items: supporting scene props and accessories.

### 2.6 ACW Bayonet & Reverse-Grip Club Rifle Slots (`module_items.py`)
- Reserve paired ranged + melee entries contiguously before locking `items_end`:
  1. **Bayonet Thrust Pairs (12 pairs / 24 items)**: `itm_acw_enfield_1853` / `*_bayonet_melee`, `itm_acw_springfield_1863`, `itm_acw_colt_revolving_m`, `itm_acw_lorenz`, `itm_acw_whitworth`, etc.
  2. **Reverse-Grip Gunstock Club Pairs (10 pairs / 20 items)**: `itm_acw_sharps_rifle` / `*_club`, `itm_acw_springfield_1842` / `*_club`, etc.
- Mount `load_mod_resource = acw_bayonet_rifles` in `module.ini`.

---

## 4. Phase 3: Lineage & External Mechanics Integration

### 3.1 Port Dickplomacy WRECK Modules to Standard ModuleSystem
- Create `module_scripts_brothel.py` and `module_game_menus_brothel.py` using native Warband tuple syntax.
- Preserve `$g_sexual_content` (`0`: off, `1`: mild/fade, `2`: full scene).

### 3.2 Western Saloon Brothel & Cents-Based Economy
1. Re-theme medieval taverns/baths into **Saloon Second-Floor Brothels**.
2. Cents-based weekly payout formula: `weekly_income = workers * 500 cents ($5.00) * town_prosperity_factor`, hooked into `SimpleTrigger #029` and itemized in `prsnt_budget_report`.
3. Import Western interior scene (`scn_brothel_interior`) and props from `1866 Western Remastered CN`.

### 3.3 Multi-Pose Mission Template (`mt_fucking`)
- 5 spawn poses, smooth free-camera controls derived from Phase 1 Deathcam, stamina/completion tracking (`$fuck_stamina`, `$g_orgasm`), exit with `Tab`.

### 3.4 1866 Lineage Mechanics
1. **`RLD` Chain Gang**: Sell prisoners in bulk directly on the overworld map.
2. **`RCN` Direct Companion Dialogue**: Talk to companions directly from the party screen without setting up camp.

### 3.5 1755 / ACW Infantry Volley Fire & Artillery Physics
1. Multi-rank fire-by-rank orders (prone/kneeling/standing alternating volleys).
2. Field cannon deployment with bouncing solid-shot projectiles and ragdoll knockback.

### 3.6 ACW Bayonet & X-Key Reverse-Grip Gunstock Melee
1. Ranged entries carry `itp_next_item_as_melee = 0x20000000`, allowing instant in-place toggling via `X` (`gk_toggle_weapon_mode`).
2. **Bayonet Mode**: Two-handed polearm (`itp_type_polearm | itp_two_handed`, `itcf_thrust_musket`, `itc_parry_polearm`, 30–35 pierce) effective at stopping charging cavalry.
3. **Reverse-Grip Club Mode**: Reversed mesh gripping the barrel to swing the walnut stock with two-handed blunt strikes (`itp_can_knock_down`, 25–30 blunt), synergizing with Chain Gang prisoner capture.
4. **AI Close-Quarters Switching**: Infantry automatically switch to bayonet/club melee when cavalry or melee troops close within 5 meters.

---

## 5. Phase 4: Main Questline & Webbed Narrative

### 5.1 Saloon Underworld Intel & Sabotage Hub
- **`slot_town_brothel_intel_network` tiers**:
  - Tier 1: Last-seen locations of wanted bounties.
  - Tier 2: 24-hour advance schedules for gold convoys and bullion trains.
  - Tier 3: Enemy commander movements and Dollars treasure clues.
- Bribe the madam to drug rival commanders before field battles (50% stat debuff or capture opportunity).

### 5.2 Captivity Escape & Companion/NPC Arcs
- Captivity escape branches (`mnu_fucked_by_enemy_prison` or prison riot) plus dedicated affinity arcs for Rachel, Maria, and Apache huntress NPCs.

### 5.3 Connecting 8 Handcrafted Quests & Set-Pieces
1. **Dollars Treasure Main Arc**: Links 8 cemeteries with `mst_train_heist`, `mst_steamboat_heist`, and `mst_rob_bank_fight`.
2. **Cottonwood Gravedigger Revenge Arc**: Incorporates `WRL` duel mercy/retry loops.
3. **Railroad Tycoon vs. Black Hills Resistance**: Side with the Morton rail trust or ambush engineer companies alongside Apache/Comanche tribes.

---

## 6. Phase 5: Scene Deployment, Polish & Economic Balance

### 6.1 Populating Settlements from Curated Scenes
- Select the top 20 towns/forts from the 1860s (150 scenes), 1755, and ACW scene pools to populate `town_placeholder_*` and `castle_placeholder_*`.

### 6.2 Economy & Ballistics Tuning
- Balance whiskey, silver, and gold-dust smuggling margins.
- Calibrate mounted shotgun and breech-loader accuracy/recoil curves.

---

## 7. Implementation Roadmap & Milestones

| Phase | Status | Core Acceptance Milestones | Deliverable |
| :--- | :---: | :--- | :--- |
| **Phase 1** | ✅ Complete | SSOT reverse sync (615 scenes / 1,484 items / 347 menus); 49 broom-typo fixes; 6 null-guard & duel-cheat patches; shared `1866_freecam_*`; 500-troop battle config | Clean crash-free baseline |
| **Phase 2** | ✅ Complete | Hybrid full-body override armor; 14 in-place animation replacements; 40 settlement placeholders & slot constants; bayonet/club rifle slots with locked `items_end` | Closed skeleton & slot layout |
| **Phase 3** | ✅ Complete | Standard tuple port; saloon brothel & cents weekly rent; `mt_fucking` multi-pose scene; RLD Chain Gang & RCN direct companion chat; ACW bayonet & X-key club melee | Core mechanics suite |
| **Phase 4** | ✅ Complete | Revived 5 hidden/cut set-pieces; connected Abigail rescue, Turgu battle, steamboat & train heists; direct overworld saloon hub interaction | Complete playable narrative build |
| **Phase 5** | ✅ Complete | Ported *Soul of Honour* firearm feel; 449-frame ramrod reload, one-handed mounted breech-loading, pistol aiming; 2.0s smoke clouds & muzzle sparks; `Z`-key kneeling & `X`-key melee toggle | Top-tier firearm combat core |
| **Phase 6** | ✅ Complete | Saloon second-floor black-market fence (`blackmarket_fence`) & emergency pawnshop; 10 Western ragtime & frontier blues tracks (`1866_Rag`, `Fig_Leaf_Rag`); direct 3D backroom entry; shotgun/breech-loader ballistics balance | Final Release Candidate (RC) |

---
*Generated in local build environment: 2026-10-29*
