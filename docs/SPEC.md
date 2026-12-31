# 功能规格书：群体攻击倍率修改 (`multihit-multiplier`)

## 1. 目标

为房主（`Side=host`）提供统一的群体攻击与穿透参数调整能力，将**普通枪械**、**霰弹枪**、**近战群击伤害**、**近战群击额外扣耐**拆分为四个独立配置区域。

## 2. 配置区域设计（游戏内 `mod.ini` 配置页）

> 以下为建议的 `[Setting.*]` 分组与键名，实际数值范围可在逆向确认游戏原生字段后微调。

### 区域 A：枪械穿透（Firearms Penetration）
- `FirearmInfinitePierce` (`bool`, default `0`)：开启时实现“一穿无限”（跳过穿透上限或将上限设为极大值，并默认配合无衰减）
- `FirearmPenetrationMultiplier` (`number`, default `1`, min `0`, max `10`, step `0.25`)：穿透目标数量倍率
- `FirearmPenetrationFalloff` (`number`, default `1`, min `0`, max `2`, step `0.1`)：每次穿透后的伤害衰减倍率（`0` = 无衰减，穿透全伤；`1` = 原版衰减）

### 区域 B：霰弹穿透（Shotguns Penetration — 独立区域）
- `ShotgunInfinitePierce` (`bool`, default `0`)：霰弹弹丸“一穿无限”开关
- `ShotgunPenetrationMultiplier` (`number`, default `1`, min `0`, max `10`, step `0.25`)：霰弹弹丸穿透数量倍率
- `ShotgunPenetrationFalloff` (`number`, default `1`, min `0`, max `2`, step `0.1`)：霰弹弹丸穿透伤害衰减倍率（`0` = 无衰减）

### 区域 C：近战群击（Melee Cleave）
- `MeleeCleaveDamageFalloff` (`number`, default `1`, min `0`, max `2`, step `0.1`)：近战多目标命中伤害衰减倍率（`0` = 无衰减，所有命中目标都吃满伤害；`1` = 原版）
- `MeleeCleaveMaxTargetsMultiplier` (`number`, default `1`, min `0`, max `10`, step `0.25`)：可选，若游戏存在近战最大命中人数上限则一并支持

### 区域 D：近战群击扣耐（Melee Cleave Stamina — 独立区域）
- `MeleeCleaveStaminaMultiplier` (`number`, default `1`, min `0`, max `5`, step `0.25`)：近战多目标命中时**额外扣耐**的倍率（`0` = 群击不多扣耐，只扣单次挥击基础耐力；`1` = 原版）

### 通用诊断
- `LogReport` (`bool`, default `0`)：输出已修改的武器/技能/trace 配置与命中调试日志到 `unchained.log`
- 聊天命令：`!multihit`（输出当前生效参数与统计）

## 3. 实现约束与边界条件

1. **枪械与霰弹严格区分**：必须通过可靠分类规则（如武器 DataAsset 类型、Tag、弹丸数量 `BulletsPerShot > 1` 或类继承链）区分霰弹与普通枪械，避免两者参数串扰。
2. **一穿无限语义清晰**：开启无限穿透时不要把衰减也偷偷改掉，还是联动无衰减，需要在实现时明确 UI 文案并在测试中验证。
3. **仅改额外扣耐，不影响基础挥击**：`MeleeCleaveStaminaMultiplier` 应尽量精准作用于“多目标命中产生的额外耐力消耗”，避免连带把单次空挥/单目标的基础耐力消耗改掉。
4. **CDO 备份与还原**：修改 `UGameplayEffect` / 武器属性 / DataTable 或 hook `WeaponTrace` / `MeleeTrace` 时，必须保证关闭 mod（`UC_DISABLE`）或设为 `1.0` 时严格恢复原版行为。
5. **房主守卫**：`if (api->joined()) return;`。
6. **本地化**：同时提供英文 `mod.ini` 与简体中文 `lang/zh-Hans.ini`。
