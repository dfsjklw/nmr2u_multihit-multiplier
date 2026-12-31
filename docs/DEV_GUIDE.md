# NMRiH2 Unchained 原生 Mod 开发指南（公共基线）

本文件整理了针对 **NMRiH2 Unchained (`v1.3.8`, `UNCHAINED_API = 12`)** 与 **Steam build `27282489`** 的核心开发细节与工程约定，供新会话直接参考上手。

## 1. 环境与基线版本

| 项目 | 值 |
| --- | --- |
| 上游框架 | `https://github.com/dysphie/nmrih2_unchained`（建议 clone 在本仓库同级目录 `..\nmrih2_unchained`） |
| API 版本 | `UNCHAINED_API = 12`（定义于 `..\nmrih2_unchained\sdk\unchained.h`） |
| 游戏版本 | Steam build `27282489`（file version `Plague+546650`） |
| PE Timestamp | `0xbd057602` |
| SizeOfImage | `0xb636000` |
| 默认游戏目录 | `Y:\SteamLibrary\steamapps\common\nmrih2`（可执行文件 `NMRiH2-Win64-Shipping.exe`） |
| 编译器 | MSVC (Visual Studio Build Tools / Community), `/std:c++20 /O2 /W4 /EHsc /MT /utf-8` |

> 游戏更新后，务必先用 `tools\inspect_exe_offsets.py` 或 `..\nmrih2_unchained\sdk\find.py` 校验 `PeTimestamp`、`SizeOfImage` 和 `sdk/game.h` 中的 vtable 偏移。

## 2. 仓库约定（`nmr2u_*` 系列）

参考现有独立仓库：
- `nmr2u_hidden-skills`
- `nmr2u_custom-difficulty`
- `nmr2u_skill-multiplier`

后续开始实现时建议采用相同结构：
- `mod.ini`：mod 元信息（`Native=mod.dll`、`Side=host`、`GameBuild=27282489` 等）
- `lang/zh-Hans.ini`：简体中文本地化（如有 UI/配置项/聊天提示）
- `src/mod.cpp`：入口实现，结尾挂 `UNCHAINED_NATIVE(<ns>)`
- `tests/`：离线逻辑/解析/倍率计算单元测试
- `build.bat`：调用 `vswhere.exe` + `vcvars64.bat` 编译 `mod.dll`、运行 `test`、打包 `zip`
- `docs/`：开发规范、设计文档与逆向检查清单
- `tools/`：环境自检与偏移辅助脚本

## 3. `sdk/unchained.h` 核心接口速览（API 12）

- 导出宏（`sdk/native.h`）：
  ```cpp
  UNCHAINED_NATIVE(MyMod) // 内部校验 api->version >= UNCHAINED_API
  ```
- 关键事件 `UnchainedEvent`：
  - `UC_ENABLE` / `UC_DISABLE`：开启（加载后也会发一次）与关闭（必须彻底还原改动）
  - `UC_SETTINGS`：mod 设置变更时重新读取 `api->setting(...)`
  - `UC_LEVEL`：切图前丢弃所有游戏对象裸指针
  - `UC_TICK`：约每秒 4 次（适合低频扫描、延迟重试、状态同步，不要每帧扫全对象表）
  - `UC_CHAT`：玩家聊天输入，返回 `true` 表示吞掉命令（如 `!xxx`）
  - `UC_JOIN` / `UC_LEAVE` / `UC_SYNCED`：联机相关
  - `UC_CLOSE`：游戏退出前的最后保存机会
- 关键 API（`UnchainedApi`）：
  - `api->log(self, text)`：写入 `unchained.log`
  - `api->setting(self, key, fallback)`：读取 `mod.ini` 中声明的设置值
  - `api->hook(self, vtable, offset, expected, replacement, &original)`：安全挂钩 vtable（会校验 `expected`，支持多 mod 链式调用 `*original`）
  - `api->player(&character, &movement)`：获取本地玩家（仅在已生成且近期移动时有效）
  - `api->folder(self)`：获取当前 mod 目录（用于读取外部自定义配置文件、写缓存等）
  - `api->joined()`：**客户端守卫**——在别人服务器上返回 `true`；仅房主生效的逻辑必须检查 `!api->joined()`
  - `api->print(self, text)` / `api->tell(self, client, text)`：屏幕提示 / 聊天消息
  - `api->world()`：获取当前关卡上下文对象

> 注意：所有来自核心的回调都在 **游戏线程** 上执行。

## 4. `sdk/game.h` 常用偏移（build `27282489`）

| 常量 | 偏移 / 值 | 说明 |
| --- | --- | --- |
| `off::ObjectChunks` | `0xa715400` | `GUObjectArray` chunk 指针表（每 chunk 65536 条，每条 `0x18` 字节） |
| `off::ObjectCount` | `0xa715414` | 当前对象数 |
| `off::ObjectFlags` | `0x8` | 对象标记（`& 0x10` 为 class template / CDO） |
| `off::ObjectIndex` | `0xc` | 对象索引 |
| `off::ObjectClass` | `0x10` | `UClass*` |
| `off::ObjectName` | `0x18` | `FName` |
| `off::ObjectOuter` | `0x20` | `Outer` |
| `off::ObjectDead` | `0x10200000` | PendingKill / Garbage 等死亡标记掩码 |
| `off::StructSuper` | `0x40` | `UStruct::SuperStruct` |
| `off::StructProperties` | `0x50` | `UStruct::ChildProperties` (`FField*`) |
| `off::PropertyNext` | `0x18` | `FField::Next` |
| `off::PropertyName` | `0x20` | `FField::NamePrivate` |
| `off::PropertyOffset` | `0x44` | `FProperty::Offset_Internal` |
| `off::VtProcessEvent` | `0x260` | `UObject::ProcessEvent` |
| `off::TableRows` | `0x30` | `UDataTable::RowMap` |
| `off::WeaponTrace` | vtable `0x8fa8fd0`, `+0x758`, exp `0x5b3fb20` | `AKAbilityTargetActor_WeaponTrace` |
| `off::MeleeTraceBegin` | vtable `0x8fc3a28`, `+0x2f0`, exp `0x5c979c0` | `UKAnimNotifyState_MeleeTrace::NotifyBegin` |
| `off::DamageTick` | vtable `0x92727d8`, `+0x518`, exp `0x5d467d0` | `AKDamageManager::Tick`（含伤害队列 `DamageList=0x320`, `DamageSize=0xb0`） |
| `off::ItemEffect` | vtable `0x9185b48`, `+0x2b8`, exp `0xc8ab00` | `UKAttributeSet_Item` |
| `off::CurrentAmmo` | `0x98` | `UKAttributeSet_Item` 当前弹药 |
| `off::HealthEffect` | vtable `0x8fcf330`, `+0x2b8` | 生命属性集 |
| `off::StaminaEffect` | vtable `0x8fdf268`, `+0x2b8` | 耐力属性集 |

## 5. 工程质量与防踩坑清单

1. **备份与还原**：修改任何 CDO（`Default__*`）、`UDataTable` 行或 `FGameplayAttribute` 前，必须记录原值；在 `UC_DISABLE` 或倍率改回 `1.0` 时严格按原值恢复，**不要在当前值上重复连乘**。
2. **房主守卫**：`Side=host` 的 mod 仍需在执行修改前检查 `if (api->joined()) return;`。
3. **节流扫描**：遍历 `GUObjectArray` 务必加节流与缓存（切图 `UC_LEVEL` 时清空缓存），避免造成卡顿。
4. **属性集（GAS）注意事项**：`FGameplayAttributeData` 常见布局为 `+0x08 BaseValue`、`+0x0c CurrentValue`；注意避免 `BaseValue` 与 `CurrentValue` 双重乘算（参考 `nmr2u_custom-difficulty` v0.2.3 的修复经验）。
5. **诊断报告**：建议支持 `LogReport` 日志报告开关（默认关）以及聊天诊断命令（例如 `!xxx`），方便玩家/开发者贴 `unchained.log` 排错。
6. **滑块步进**：如使用 `mod.ini` 的 `Type=number` 滑块，确保 `Min`、`Max`、`Default` 与 `Step` 对齐；若需要拖动时实时步进吸附，注意上游 PR #7（`USlider::MouseUsesStep`）。
7. **本地化**：`lang/zh-Hans.ini` 使用 UTF-8 编码，与 `mod.ini` 中的键对应。
8. **构建与打包**：
   - `cl` 编译 `src\mod.cpp` 输出 `mod.dll` 时注意链接 `user32.lib`。
   - `.gitattributes` 使用 `export-ignore` 排除 `src/`、`tests/`、`docs/`、`tools/` 等，使 `git archive --add-file=mod.dll` 只打进运行所需文件。
