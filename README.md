# nmr2u_multihit-multiplier

> 状态：**开发准备阶段**（当前仅包含开发文档、规格设计与开发辅助工具，尚未开始编写 mod 实现代码）

[NMRiH2 Unchained](https://github.com/dysphie/nmrih2_unchained) 的原生 mod 独立仓库，用于调整**群体攻击 / 穿透 / 群击倍率**。

## 核心需求

- **枪械穿透区域（Firearms）**：可调整枪械穿透数量与穿透伤害衰减倍率，支持实现“一穿无限”。
- **霰弹穿透区域（Shotguns）**：**独立**于普通枪械的穿透配置区域（穿透数量 / 衰减 / 一穿无限）。
- **近战群击区域（Melee Cleave）**：调整近战群击（多目标命中）时的伤害衰减倍率，可实现群击无伤害衰减。
- **近战群击扣耐区域（Melee Cleave Stamina）**：将多目标命中时的额外耐力消耗**独立出来**，支持倍率调整或零额外扣耐。

## 文档与工具目录

- [`docs/SPEC.md`](docs/SPEC.md)：详细功能规格、配置项划分与边界行为
- [`docs/DEV_GUIDE.md`](docs/DEV_GUIDE.md)：NMRiH2 Unchained API 12 / build `27282489` 开发规范与常用偏移
- [`docs/RESEARCH_CHECKLIST.md`](docs/RESEARCH_CHECKLIST.md)：开写前需要在游戏中逆向确认的类、属性与函数清单
- [`tools/check_env.ps1`](tools/check_env.ps1)：开发环境自检脚本（SDK / MSVC / Python / 游戏路径）
- [`tools/inspect_exe_offsets.py`](tools/inspect_exe_offsets.py)：PE 时间戳校验及 `sdk/find.py` 封装

## 新会话开发起步

```powershell
powershell -ExecutionPolicy Bypass -File tools\check_env.ps1
```

然后阅读 `docs/SPEC.md` → `docs/RESEARCH_CHECKLIST.md` → `docs/DEV_GUIDE.md` 即可开始实现。
