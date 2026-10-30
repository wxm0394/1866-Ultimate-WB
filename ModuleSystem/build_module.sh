#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

PYTHON="/usr/bin/python2"

scripts=(
    process_init.py
    process_global_variables.py
    process_strings.py
    process_skills.py
    process_music.py
    process_animations.py
    process_meshes.py
    process_sounds.py
    process_skins.py
    process_map_icons.py
    process_factions.py
    process_items.py
    process_scenes.py
    process_troops.py
    process_particle_sys.py
    process_scene_props.py
    process_tableau_materials.py
    process_presentations.py
    process_party_tmps.py
    process_parties.py
    process_quests.py
    process_info_pages.py
    process_scripts.py
    process_mission_tmps.py
    process_game_menus.py
    process_simple_triggers.py
    process_dialogs.py
    process_global_variables_unused.py
    process_postfx.py
)

for script in "${scripts[@]}"; do
    $PYTHON "$script"
done

rm -f *.pyc

# Keep repo root *.txt and module.ini hardlinked with Warband export_dir
EXPORT_DIR="$($PYTHON -c 'import module_info; print module_info.export_dir')"
REPO_ROOT="$(cd .. && pwd)"
if [ -d "$EXPORT_DIR" ]; then
    ln -f "$REPO_ROOT/module.ini" "$EXPORT_DIR/module.ini" 2>/dev/null || true
    for f in "$EXPORT_DIR"/*.txt; do
        [ -f "$f" ] && ln -f "$f" "$REPO_ROOT/$(basename "$f")" 2>/dev/null || true
    done
    [ -f "$EXPORT_DIR/variables.txt" ] && cp -f "$EXPORT_DIR/variables.txt" "$REPO_ROOT/ModuleSystem/variables.txt"
fi

echo "----------------------------------------"
echo "Module build finished successfully!"
echo "----------------------------------------"
