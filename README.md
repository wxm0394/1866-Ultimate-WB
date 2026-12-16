# 1866 Ultimate WB

> ⚠️ **v2（8 国更新，提交 987f1eb 起）不兼容旧存档。** 新增王国和商人后，阵营、兵种、城镇的 ID 全部后移，旧存档读档会错乱。请**新开游戏**；读到旧档时游戏会弹窗提示一次。

## 从源码构建

1. 准备 Mount & Blade: Warband 和 **Python 2.7**（`build_module.sh` 使用 `/usr/bin/python2`）。
2. 修改 `ModuleSystem/module_info.py` 里的 `export_dir`，指向你的 `Modules/1866_Ultimate_WB/`。
3. 补齐仓库里没有的资源：
   - `Textures/`（被 `.gitignore` 排除，需从发布包复制）
   - `Resource/materials_grounds.brf`、`Resource/extra_anims.brf`（`module.ini` 会加载它们）
   
   运行 `python tools/check_resources.py` 检查，输出 `OK` 再继续。
4. （仅在改了 4 国扩展内容时）`python3 add_4_new_kingdoms.py`。脚本可重复运行，会自动重新生成 `ID_factions.py` / `ID_troops.py` / `ID_party_templates.py`，并自检商人偏移。
5. `bash ModuleSystem/build_module.sh`（Windows：`build_module.bat`）。

## 城镇范围约定（改代码前必读）

| 范围 | 内容 |
|---|---|
| `p_town_1` – `p_town_9` | 原版主城镇 |
| `p_town_1b` – `p_village_17b` | 旅馆（小型据点，由帮派持有） |
| `p_town_placeholder_01` – `06` | 第 5–8 国的西部城镇，**按完整城镇处理** |
| `p_town_placeholder_07` – `10` | 已禁用的占位 |

老代码用 `[p_town_1b, p_castle_1)` 判断"旅馆"，这段范围现在也包含西部城镇，所以必须同时加上 `(neg|is_between, x, frontier_towns_begin, frontier_towns_end)`。常量定义在 `module_constants.py`。

城镇商人按偏移量分配：`trp_town_1_<类型> + (城镇 - p_town_1)`。`add_4_new_kingdoms.py` 的 `verify_merchant_offsets()` 会检查这一点；插入新城镇或新商人时不能破坏这个对应关系。

---

# Overview and features
This is my attempt to port the excellent 1866 mod for Mount &amp; Blade over to Warband. On Warband, it immediately grants several benefits over the native M&B version:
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
