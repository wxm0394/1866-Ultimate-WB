# 1866 Ultimate WB 全维度重构总纲方案（Master Plan）

> **工程代号**：`1866-Ultimate-Reboot`  
> **底层基座**：战团（Mount & Blade: Warband 1.174）原生 `ModuleSystem` 纯净源码重编译  
> **技术定位**：彻底根除 1.011 直转战团的 Opcode/按键/动作错位三大致命 Bug，集大成整合 1866 家系（FYM / RLD / WRL / RCN）优秀机制与外来特色系统（含 Dickplomacy 床戏/沙龙红灯区系统、1755/ACW 步兵齐射与火炮物理），实现大地图拓扑扩充、8 大剧情与全新主线网络交织、精品场景反哺落地的终极西部火器 Mod。

---

## 目录（Table of Contents）
1. [重构总体架构设计与依赖拓扑](#一重构总体架构设计与依赖拓扑)
2. [Phase 1：底座加固与致命 Bug 排雷（防崩地基）](#二phase-1底座加固与致命-bug-排雷防崩地基)
3. [Phase 2：实体骨架与边界常量锁死（名词定义与槽位预留）](#三phase-2实体骨架与边界常量锁死名词定义与槽位预留)
4. [Phase 3：家系与外来机制整合（动词与玩法构建）](#四phase-3家系与外来机制整合动词与玩法构建)
5. [Phase 4：主线剧情与网状叙事编织（剧情串联）](#五phase-4主线剧情与网状叙事编织剧情串联)
6. [Phase 5：场景实装、细节打磨与生态平衡（落地润色）](#六phase-5场景实装细节打磨与生态平衡落地润色)
7. [实施甘特图与阶段里程碑（Milestones）](#七实施甘特图与阶段里程碑milestones)

---

## 一、重构总体架构设计与依赖拓扑

```mermaid
flowchart TD
    subgraph P1["Phase 1: 底盘加固与排雷"]
        B1["修复 ModuleSystem 扫帚笔误"]
        B2["并入 WRL 6 处空指针/除零防御补丁"]
        B3["并入 WRL 自由移动死亡视角 (Deathcam)"]
        B4["调整 module.ini 支持 500 人战场"]
    end

    subgraph P2["Phase 2: 骨架拓扑与槽位预留"]
        S1["拍板裸体定案: 男原生赤膊焊真裸下半身 + 女高精全裸 (0 皮肤槽)"]
        S2["替换 module_animations.py unused_human_anim_44~57 (14 个动作)"]
        S3["锁定 module_constants.py: slot_town_has_brothel = 300 等"]
        S4["大地图槽位预留: 10 城镇 / 10 要塞 / 20 村庄占位符 (pf_disabled)"]
        S5["兵种与物品槽位预留: 老鸨/舞女/高级交际花/摄像机锚点"]
        S6["ACW 刺刀与倒持枪托步枪槽位预留 (items_end 锁死)"]
    end

    subgraph P3["Phase 3: 家系与外来机制整合"]
        M1["转译 Dickplomacy WRECK 语法为标准 ModuleSystem 模块"]
        M2["西部沙龙红灯区重构 (去中世纪化 + 美分制周收租 + RCN 场景缝合)"]
        M3["多体位床戏过场 (mt_fucking) 与开关 ($g_sexual_content)"]
        M4["RLD 铁链苦役队 (Chain Gang) 野外收购俘虏"]
        M5["1755/ACW 步兵多排齐射与加农炮实心弹击飞物理"]
        M6["ACW 刺刀突刺与 X 键倒持枪托砸击体系 (itm_*_melee / itm_*_club)"]
    end

    subgraph P4["Phase 4: 主线剧情与网状叙事"]
        Q1["沙龙青楼升级为西部黑道情报与暗算中心"]
        Q2["战败受辱/色诱越狱与特殊女 NPC (Rachel/Maria/女匪首) 堕落/好感线"]
        Q3["串联 8 大手工剧情 (三镖客宝藏、Cottonwood 掘墓人、铁路大亨等)"]
        Q4["把火车大劫案、蒸汽明轮接舷战作为主线 Set-piece 关卡"]
    end

    subgraph P5["Phase 5: 场景落地与数值调优"]
        SC1["反哺场景查看器: 挑选 1860s/1755/ACW 精品场景挂载新据点"]
        SC2["各大西部城镇配置差异化沙龙红灯区子场景与专属 BGM"]
        SC3["火器弹道散布、破产典当与进出口商品经济链平衡"]
    end

    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
```

---

## 二、Phase 1：底座加固与致命 Bug 排雷（防崩地基）

在引入任何新机制前，必须确保当前底座 100% 坚固，防止后续出现 Bug 时无法溯源。

### 1.1 修复本项目自有源码笔误
- **文件**：[`module_mission_templates.py`](file:///home/wxm/项目/1011-1866/1866_ultimate_reboot/ModuleSystem/module_mission_templates.py#L565-L578)
- **问题**：在场景武器刷出触发器中，统计了 `spr_item_mighty_broom` 与 `spr_item_stones_of_death` 的实例数，但内层 `scene_prop_get_instance` 错写为 `"spr_item_broom"`。
- **修复**：修正为获取对应道具实例。

### 1.2 合并 `WRL` 6 处防空指针与除零防御补丁
1. **`Trigger #01~#04`**：补全城镇商人补钱脚本未正确闭合的 `try_begin` 块。
2. **`SimpleTrigger #009`**：增加对雇佣兵合同期限为负数的防御性重置，防止佣金白嫖死循环。
3. **`SimpleTrigger #042`**：判定阵营有效性时显式排除平民中立阵营 `fac_commoners`，消除偶发空指针报错。
4. **`SimpleTrigger #076` 与 `#101`**：增加 `party_is_active` 双重校验，防止阵营灭亡后银行催缴利息逻辑空转。
5. **`SimpleTrigger #090`**：修复抢劫银行后追兵刷新的 `else_try` 死循环，防止警长骑警队无限刷新。
6. **街头与墓园决斗保护**：在 `mst_graveyard_duel` 与 `mst_street_duel` 中加入 `(neg|conversation_screen_is_active)`，防止对话未关提前拔枪开火判定作弊。

### 1.3 合并 `WRL` 死亡自由移动视角（Deathcam）
- 火器时代流弹极易造成玩家开局暴毙。引入基于 `mission_cam_*` 的平滑漫游视角，按 `Tab` 键退出。
- **架构意义**：此 Deathcam 机制与屌外交床戏多体位自由摄像机底层完全同源，直接为 Phase 3 的床戏摄像机打下共用函数底座。

### 1.4 调整 `module.ini` 战场人数与基础配置
- 将 `battle_size_min = 1`，`battle_size_max = 500`。

---

## 三、Phase 2：实体骨架与边界常量锁死（名词定义与槽位预留）`[已于 2026-10-30 实装并完成闭环校验]`

### 2.1 裸体与骨骼架构方案定案（解决 16 皮肤硬上限与原生黑裤问题）
- **引擎铁律与资产实情**：
  - 战团引擎 `tf_skin_mask = 0x0F` **硬编码最多仅支持 16 套种族皮肤（0~15）**。当前 `1866_Ultimate_WB` 已占 13 套皮肤，仅剩 3 个空槽（13、14、15）。
  - 经解包核实，1866 原生 `man_body8.dds` 左下角在贴图里画死了黑裤子，且战团原生 `man_body` 网格胯部为连裆兜裤几何体，直接脱衣无法实现下半身真裸。
- **最终定案**：采用 **【伪裸体全身护甲法（0 皮肤槽消耗）—— 男：原生赤膊焊真裸下半身 + 女：RCN/屌外交高精全裸】**：
  1. **男性真裸混合网格（腰际网格焊接法 `mesh_1866_male_nude_hybrid`）**：
     - **上半身（腰际 `Z ≈ 0.95` 以上）**：完整保留 1866 原生 `man_body` / `indian_body` 赤膊几何体与原始 UV，直读 `man_body8.dds` / `indian_body.dds` 上半身纹理，确保颈部接缝与胸腹肌肉肤色 **100% 零色差**，天然兼容白人、拉丁裔与原住民多肤色。
     - **下半身（腰际以下）**：切除原生连裆黑裤网格，无缝焊接 `RCN/Resource/NUDE.brf` 中 `malebody` 的高精分腿裸臀裸腿 + `malefoot_l` 真裸脚趾（UV 映射肉色区并利用顶点色平滑腰际过渡），**彻底脱掉黑裤子**。
     - **分级双形态兼容**：同时导出带丁丁实战版（`itm_nude_male_full_*`，供 `$g_sexual_content = 2` 完整模式调用）与切除 `male_genitals` 子面片的清爽全裸版（`itm_nude_male_clean_*`，供柔和分级切换）。
  2. **女性高精全裸护甲（`itm_nude_female_hd`）**：
     - 直接提取 `RCN/Resource/NUDE.brf`（同源 Dickplomacy 2026）的高精 3D 全裸网格 `femalebody` + `femalefoot_l` + `femalehand_l`，绑定 `hds_femalebody_1.dds` 漫反射贴图与 `hds_femalebody_n.dds` / `hds_femalebody_n2.dds` 法线高光贴图。
  3. **强制换装与无损还原**：
     - 装备标志位设为 `itp_type_body_armor | itp_covers_legs`（配合裸足鞋模覆写靴子槽）。
     - 在 `mt_fucking` 入场时通过 `mission_tpl_entry_add_override_item` 配合 `af_override_everything` 强制换装，退场自动还原原披挂。
  4. **核心优势**：
     - **消耗 0 个种族皮肤槽**，将剩余 3 个宝贵皮肤槽完整留给后续新阵营/新族群（如华工劳工、非裔正规军等）；
     - 男女角色 100% 保持原生种族五官脸模与上身肤色一致，彻底解决“脱衣变脸”与“上半身赤膊下半身焊死黑裤子”两大痛点；
     - 零 `troop_set_type` 存档污染，根绝屌外交陈年“NPC 永久裸奔/坏档”隐患。

### 2.2 人类动作槽位原地替换（module_animations.py）
- 屌外交需 14 个动作（12 个床戏动作 + 2 个艳舞动作）。
- 严禁向列表尾部追加动作（会导致动作索引扩充至 767 破坏现有动画绑定）。
- **执行方法**：从 `unused_human_anim_44` 开始，**原地替换 `unused_human_anim_44 ~ 57`**：
  - `unused_human_anim_44` -> `anim_female_fucker`
  - `unused_human_anim_45` -> `anim_female_fucker_1`
  - `unused_human_anim_46` -> `anim_female_fucker_2`
  - `unused_human_anim_47` -> `anim_fuck_female`
  - `unused_human_anim_48` -> `anim_fuck_female_1`
  - `unused_human_anim_49` -> `anim_fuck_female_2`
  - `unused_human_anim_50` -> `anim_fuck_male`
  - `unused_human_anim_51` -> `anim_fuck_male_1`
  - `unused_human_anim_52` -> `anim_male_fucked`
  - `unused_human_anim_53` -> `anim_male_masterb`
  - `unused_human_anim_54` -> `anim_fuck_female_blow`
  - `unused_human_anim_55` -> `anim_female_cum`
  - `unused_human_anim_56` -> `anim_brothel_dancer`
  - `unused_human_anim_57` -> `anim_brothel_dancer_pole`
- 总动作条目数严格维持原版 **753** 条不动。

### 2.3 城镇与聚落 Slot 常量锁定（module_constants.py）
- 在 `module_constants.py` 写入专用 Slot 常量（当前工程 290~319 区间完全空闲）：
  ```python
  # ----------------------------------------------------------------------
  # 1866 Saloon Brothel System Slots (Phase 2 Reserved)
  # ----------------------------------------------------------------------
  slot_town_has_brothel              = 300  # 0: 无, 1: 玩家拥有, 2: 独立经营
  slot_town_brothel_num_workers      = 301  # 在编舞女/性工作者数量
  slot_town_brothel_weekly_income    = 302  # 每周净收益(美分)
  slot_town_brothel_security_level   = 303  # 治安/保镖等级 (防踢馆)
  slot_town_brothel_intel_network    = 304  # 情报等级 (0~3 级)
  slot_town_brothel_days_untended    = 305  # 未打理天数
  slot_troop_orig_skin_type          = 306  # 记录原皮肤(备用)
  ```

### 2.4 大地图与据点缓冲槽位（Party Placeholder Buffering）
- 在 [`module_parties.py`](file:///home/wxm/项目/1011-1866/1866_ultimate_reboot/ModuleSystem/module_parties.py) 对应区域末尾一次性预留占位符：
  - 10 个城镇占位符（`town_placeholder_01 ~ 10`）带 `pf_disabled | pf_town`
  - 10 个要塞占位符（`castle_placeholder_01 ~ 10`）带 `pf_disabled | pf_castle`
  - 20 个村落占位符（`village_placeholder_01 ~ 20`）带 `pf_disabled | pf_village`
- 锁死 `towns_end`、`castles_end`、`villages_end` 常量，未来随时启用新城新堡，测试存档永不崩。

### 2.5 基础兵种与道具预留
- 追加兵种：`trp_brothel_madam`（沙龙老鸨）、`trp_prostitute`（西部流莺）、`trp_courtesan`（交际名媛）、`trp_sex_cam_dummy`（摄像机虚拟锚点）。
- 追加道具：`itm_strapon`、皮鞭与情趣道具条目。

### 2.6 ACW 刺刀步枪与倒持枪托武器槽位预留（items_end 锁死）
- **条目槽位预留**：
  - 在 [`module_items.py`](file:///home/wxm/项目/1011-1866/1866_ultimate_reboot/ModuleSystem/module_items.py) 批量预留 ACW 经典步枪条目组（成对出现，射击态 + 近战态，每组紧邻）：
    1. **刺刀突刺组**：`itm_acw_enfield_1853` / `itm_acw_enfield_1853_bayonet_melee`、`itm_acw_springfield_1863` / `itm_acw_springfield_1863_bayonet_melee`、`itm_acw_colt_revolving_m` / `itm_acw_colt_revolving_bayonet_melee`、`itm_acw_lorenz` / `itm_acw_lorenz_bayonet_melee`、`itm_acw_whitworth` / `itm_acw_whitworth_bayonet_melee` 等共 12 组（24 条）；
    2. **倒持枪托组**：`itm_acw_sharps_rifle` / `itm_acw_sharps_rifle_club`、`itm_acw_springfield_1842` / `itm_acw_springfield_1842_club` 等无刺刀长枪（10 组，20 条）。
  - 锁死 `items_end` 常量，防止后续加枪打乱存档中物品 ID 与商人货架索引。
- **3D 资源挂载**：
  - 引入 ACW 专属网格资源（`springfield1842_club` 反置倒模网格、`springfield1861m` 刺刀套筒网格），在 `module.ini` 追加 `load_mod_resource = acw_bayonet_rifles`。

---

## 四、Phase 3：家系与外来机制整合（动词与玩法构建）

### 3.1 转译 Dickplomacy WRECK 源码为标准 ModuleSystem 模块
- 新建独立文件 `module_scripts_brothel.py` 与 `module_game_menus_brothel.py`。
- 将 Python 2 语法与 WRECK 专有宏转换为原生战团 Tuple 格式。
- 保留 `$g_sexual_content`（0: 关闭, 1: 仅柔和接吻过场, 2: 完整 R18 床戏场景）全局 Mod 选项。

### 3.2 西部沙龙红灯区与美分经济系统实装
1. **去中世纪化**：将“酒馆与澡堂”重命名为“西部沙龙二楼红灯区（Saloon Second-Floor Brothel）”。
2. **美分制收益结算**：
   - 基础收入公式：`周收入 = 舞女数 * 500 美分 (即 $5.00) * 城镇繁荣度系数`。
   - 挂入 `SimpleTrigger #029`（地产周收租结算），在每周财务报告面板（`prsnt_budget_report`）中单独列支“沙龙红灯区收益与安保开销”。
3. **资源缝合**：直接从 [`1866 Wsetern Remastered CN`](file:///home/wxm/GOG%20Games/Mount%20Blade%20Warband/game/Modules/1866%20Wsetern%20Remastered%20CN) 提取已适配好的西部风格室内场景（`scn_brothel_interior`）与 3D 道具。

### 3.3 多体位床戏战场模板（mt_fucking）
- 实装 `mt_fucking`：
  - 5 个体位生成点（传教士、后入、女上位、口角、狂暴反冲）；
  - 基于 Phase 1 Deathcam 的平滑自由观察视角与视角聚焦；
  - 角色体力与高潮计数器（`$fuck_stamina`、`$g_orgasm`），按 `Tab` 结束退出。

### 3.4 吸收 1866 家系独占玩法
1. **`RLD` 铁链苦役队野外收购战俘**：在大地图与 `Chain Gang` 对话，直接以固定金额折价批量转让俘虏。
2. **`RCN` 队伍界面直接对话同伴**：免去扎营找同伴聊天的繁琐步骤。

### 3.5 吸收 1755 / ACW 步兵齐射与火炮物理
1. **排枪多排齐射指令**：前排卧倒/蹲射、次排跪射、三排立射，轮流交替装弹与齐射。
2. **加农炮野战架设与实心弹击飞**：实心炮弹沿地面跳跃弹射物理粒子与受击士兵击飞布娃娃。

### 3.6 ACW 刺刀突刺与 X 键倒持枪托近战体系实装
1. **X 键双形态原位无缝切换机制**：
   - 射击形态附加 `itp_next_item_as_melee = 0x20000000` 属性，引擎自动将紧随其后的下一条目识别为近战形态，在战场按 `X` 键（`gk_toggle_weapon_mode`）原位瞬间完成换持。
2. **刺刀突刺形态（Bayonet Melee）**：
   - 武器属性定为双手长杆 `itp_type_polearm | itp_two_handed`，攻击动作绑定 `itcf_thrust_musket`（突刺）与 `itcf_overswing_spear`（下挑），格挡绑定长杆四向格挡 `itc_parry_polearm`。
   - 伤害为高额穿刺（30~35 刺），对冲锋骑兵具有强力判定与马匹刺停效果。
3. **倒持枪托砸击形态（Reverse-Grip Gunstock Melee）**：
   - **倒模反向持枪网格**：采用 3D 反转网格（双手抓握枪管前端，将沉重的胡桃木枪托朝向敌人挥击），彻底呈现西部/内战影视中经典的“倒转步枪当大棒砸”硬核视觉。
   - 动作绑定双手重击 `itcf_overswing_twohanded | itcf_slashright_twohanded | itcf_slashleft_twohanded`。
   - 附加 `itp_can_knock_down`（高概率击倒）与纯钝击伤害（25~30 钝），专用于贴身肉搏敲晕敌人，与 3.4 节铁链苦役队收购战俘形成完美的抓俘虏经济闭环！
4. **步兵近战战术 AI 联动**：
   - 配合 3.5 节步兵齐射，当敌军骑兵或近战兵逼近至 5 米以内时，指令或 AI 自动切为刺刀/枪托肉搏态迎敌，彻底消除原版火枪兵被贴脸时“原地硬换弹等死”的致命弱点。

---

## 五、Phase 4：主线剧情与网状叙事编织（剧情串联）

有了 Phase 2 的地点人物与 Phase 3 的玩法武器，全方位展开叙事：

### 5.1 沙龙青楼升级为“西部黑道情报与暗算中心”
- **情报网收益（`slot_town_brothel_intel_network`）**：
  - **1 级情报**：沙龙舞女会向玩家提供本州在逃悬赏犯的最后目击位置；
  - **2 级情报**：提前 24 小时预警金矿押运车队与黄金列车的始发时刻表；
  - **3 级情报**：打探敌对阵营将领行踪或三镖客宝藏线索。
- **暗算与酒里下毒**：买通老鸨在指定敌方将领的威士忌里下蒙汗药，使其在随后的野战中属性衰减 50% 或直接沦为阶下囚。

### 5.2 战败受辱与特殊俘虏叙事分支
- **战败被俘受辱/色诱脱困**：玩家被黑帮或腐败执法官生擒入狱时，触发色诱看守偷取钥匙（`mnu_fucked_by_enemy_prison`）或策动越狱暴动。
- **特殊女性 NPC 交互**：为前沙龙老板娘 Rachel、大地主千金 Maria、阿帕奇女猎手定制专属好感度事件与专属床戏对话分支。

### 5.3 串联 8 大手工剧情与核心 Set-piece 关卡
1. **Tuco / Blondie 黄金三镖客宝藏线（主线大动脉）**：
   - 贯穿南北 8 大墓园，将火车大劫案（`mst_train_heist`）、蒸汽明轮甲板战（`mst_steamboat_heist`）和银行爆破（`mst_rob_bank_fight`）串联为寻宝图碎片必经的史诗关卡。
2. **Cottonwood 掘墓人专属复仇线**：
   - 吸收 `WRL` 的决斗失败求饶与重试对话闭环。
3. **铁路大亨争霸线与原住民黑山抗争线**：
   - 玩家可选择帮助莫顿铁路托拉斯掠夺土地，或联合阿帕奇/科曼切部落伏击工兵连破坏铁轨。

---

## 六、Phase 5：场景实装、细节打磨与生态平衡（落地润色）

### 6.1 场景查看器反哺大地图聚落
- 直接从已建成的场景查看器（涵盖 1860s 150 个场景、1755 独立入口场景、ACW 战壕场景）中筛选出最顶级的 20 个城镇与要塞，反向填充至 Phase 2 预留的 `town_placeholder_*` 与 `castle_placeholder_*`。
- **无需从零搭场景**，节省数百小时手工建模时间。

### 6.2 经济链与弹药平衡
- 平衡威士忌、白银、金砂的走私利润；
- 确保霰弹枪、后装连珠枪在马背上的射击精度与后坐力曲线符合历史硬核质感。

---

## 七、实施甘特图与阶段里程碑（Milestones）

| 阶段 | 周期 | 核心验收指标（Milestones） | 产出物 |
| :--- | :---: | :--- | :--- |
| **Phase 1** | ✅ 已完工 | SSOT 反向同步（615 场景 / 1484 道具 / 347 菜单）；49 处扫帚笔误修复；合并 6 处防空指针与决斗防抢跑补丁；实装共用自由视角 `1866_freecam_*`；500 人战场配置编译落地 | 纯净无崩底座 |
| **Phase 2** | ✅ 已完工 | 确定伪裸体全身护甲条目；原地替换 14 个动作槽；预留 40 个据点与 Slot 常量；预留刺刀/倒持枪托步枪槽位并锁死 `items_end` | 骨架与槽位闭合 |
| **Phase 3** | ✅ 已完工 | 转译标准语法；实装沙龙红灯区二楼体系与美分周收租；跑通 `mt_fucking` 多体位场景与真脱裤子剥离机制；实装 RLD 铁链苦役队收购战俘与 RCN 同伴队伍免扎营对话；跑通 ACW 刺刀突刺与 X 键倒持枪托砸击体系 | 核心机制武器库 |
| **Phase 4** | ✅ 已完工 | 盘活 5 大废弃/隐藏史诗副本；主线剧情串联阿比盖尔救援、图尔古战役、明轮船与火车大劫案；沙龙主事与大地图直接交谈 | 完整可玩剧情版 |
| **Phase 5** | ✅ 已完工 | 完整移植《Soul of Honour》火器击发手感；449 帧通条推药装填、马背单手后装压弹、手枪精瞄；2.0s 漫散大烟团与枪口焰火花；Z 键单膝战术跪姿与 X 键火器白刃倒持/刺刀模式切换 | 顶级火器手感底盘 |
| **Phase 6** | ✅ 已完工 | 沙龙二楼黑市赃物商人（`blackmarket_fence`）与急救典当当铺系统；补全 10 首西部拉格泰姆钢琴与荒原蓝调（`1866_Rag`, `Fig_Leaf_Rag`）；红灯区 3D 密室直接步入；霰弹与后装枪弹道平衡 | 终极发布候选版 (RC) |

---
*文档生成于：2026-10-29 本地编译环境*
