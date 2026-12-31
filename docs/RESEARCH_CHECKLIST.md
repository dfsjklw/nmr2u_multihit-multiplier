# 逆向与调查清单 (`multihit-multiplier`)

开始编写 `src/mod.cpp` 前，需要优先在游戏进程 / 资源中确认以下问题：

## 1. 枪械与霰弹穿透
- [ ] `AKAbilityTargetActor_WeaponTrace`（`sdk/game.h`：`off::WeaponTrace` vtable `0x8fa8fd0`, `+0x758`, exp `0x5b3fb20`）内部如何计算穿透上限与穿透衰减？
- [ ] `MaxPenetrations` / `Penetration` / `Falloff` 字段是挂在：
  - `UKAttributeSet_Item`？
  - 武器 DataAsset / `UDataTable`？
  - `UGameplayEffect` modifier？
  - 还是硬编码在 `WeaponTrace` 函数参数中？
- [ ] 游戏如何识别“霰弹枪”？检查 `BulletsPerShot`、GameplayTag（如 `Weapon.Shotgun`）、或独立子类。
- [ ] 穿透上限设为极大值（如 `999`）是否会引起射线检测性能问题或服务端/物理异常？是否有更干净的“无限穿透”截断方式？

## 2. 近战群击与额外扣耐
- [ ] 检查 `UKAnimNotifyState_MeleeTrace::NotifyBegin`（`sdk/game.h`：`off::MeleeTraceBegin` vtable `0x8fc3a28`, `+0x2f0`, exp `0x5c979c0`）以及 `AKDamageManager::Tick`（`off::DamageTick`）。
- [ ] 确认近战多目标命中的伤害衰减变量/曲线在哪里（例如 `Cleave` 相关属性或 `HitIndex` 乘数）。
- [ ] 确认“多目标命中额外扣耐”是在哪里触发的：
  - `UKAttributeSet_Item` / `UKAttributeSet_Stamina`？
  - `GameplayEffect`（挥击命中回调里每命中一个额外目标 apply 一次 GE）？
  - `MeleeTrace` 回调中直接扣耐力？
- [ ] 区分“基础挥击扣耐”与“额外目标扣耐”是否能通过调用栈、参数或属性字段稳定分离。

## 3. 联机与客户端一致性
- [ ] 作为房主修改后，是否会覆盖客户端的预测表现（例如枪械弹孔/命中反馈、耐力条同步）？
- [ ] 验证开启 `LogReport` 时可打印：被修改的武器/配置数、命中目标数、原始/修改后伤害、原始/修改后额外扣耐。

## 4. 可复用的已有参考
- `..\nmr2u_skill-multiplier` 中已有 `MaxPenetrations`、`Falloff`、`Cleave`、`BulletsPerShot`、`StaminaCost` 等属性扫描思路，可作为字段名搜索线索。
