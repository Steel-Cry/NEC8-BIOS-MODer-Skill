# 平台栈、板级栈与安全层

> 不是每个 BIOS 修改都是“解锁一个菜单”。Forge 必须先把目标分成不同层次的改动，因为它们的证据、风险和验证方式不一样。
> 不是每个平台都有 Intel Flash Descriptor；没有它不代表镜像不完整。

## 1. 先判断是哪一层

| 层 | 典型内容 | 典型目标 | 主要证据 |
|---|---|---|---|
| L0 安全/校验 | OEM 签名、Boot Guard、Sure Start、Secure Boot、AMD PSP/PSB、ROM/更新器校验 | 修改是否会被拒绝/变砖 | 固件模块、官方文档、失败日志、真机启动 |
| L1 平台栈 | CPU 厂商、AGESA/ABL、PSP、SMU、微码、APCB、FCH/SoC、PCIe/内存初始化 | 新 CPU/APU 支持、平台换代 | 模块清单、依赖、微码/AGESA 版本、供体对比、真机 |
| L2 板级栈 | EC/Super I/O、ACPI、风扇/温度、网卡、电源/VRM、GPIO、OEM WMI/LOGO | 保持目标板的硬件功能 | 板级模块清单、板上器件、真机外设/温控测试 |
| L3 UEFI 设置/身份 | Setup、IFR、NVRAM、DMI、PlatformLang、菜单可见性/重绑定 | 解锁菜单、语言、身份、设置 | IFR、字节 diff、读回、真机 |
| L4 启动/验收 | Bootblock、更新器、回读、恢复 | 能否可逆 | 冷启动、F9、回读、失败回滚 |

NEC8 的经验主要属于 **L3**；HP 285 Pro G3 的“支持 Ryzen 5000”主要是 **L1 + L2**，并且还要检查 **L0**。不要用 L3 的 47 字节方法去解决 L1/L2 的需求。

## 2. 各层的工作方式

### L0 安全/校验

- 先列出候选模块：`BootGuard`、`Boot Guard`、`Sure Start`、`HP`/`Dell`/`Lenovo` 签名校验、`Secure Boot`、`PSP`/`PSB`、`Verify*`、`Signature*`、`RSA`/`SHA` 相关模块；
- 区分更新器校验、固件卷校验、启动时强制校验；
- **不同厂商、不同型号、不同固件路径不一样**；Setup IFR 中看不到不等于不存在；
- 不要绕过、也不要因为“IFR 看不到”就断言安全机制不存在；
- 没有真机验证前，标记为“可能阻止修改/启动，未验证”。

### L1 平台栈

- 先识别 CPU 厂商和平台（Intel / AMD / 其他）；
- Intel 例子：descriptor、ME/CSME、GbE、BIOS region；
- AMD 例子：PSP directory/ABL、AGESA、SMU、微码、APCB、FCH/SoC；
- 确定目标功能需要哪些层：CPU 兼容性通常不只改微码；还可能需要 AGESA、SMU、APCB、PSP/ABL、FCH/SoC 和内存初始化；
- 找具备目标能力的供体 BIOS，先做模块级对比，再做混合/替换方案；
- 不要指望单独加一个微码块就“支持 5000 系 CPU”；不要把整片跨刷当作默认可行方案。

### L2 板级栈

- 保留目标板自己的 EC/Super I/O、风扇/温度、网卡、ACPI、电源/VRM、GPIO、OEM 初始化；
- 通过“供体平台栈 + 目标板级栈”的边界分析决定哪些模块可替换；
- 板级栈可能存放在普通 UEFI 模块之外（例如 EC 载荷、非空 padding 区域）；不要只按 FFS 模块列表判断；
- EC/风扇/温度/网卡行为需要真机验证；仅离线模块兼容性不够。

### L3 UEFI 设置/身份

- 才使用 Setup PE32/IFR、可见性、重绑定、NVRAM、DMI、PlatformLang 等方法；
- 见 `IFR.md`、`NEC8_CASE.md` 和最终 skill 的专用方法；
- 仍遵守“只改用户明确要求、失败不落盘、回读验证”。

## 3. 变更类型决策

在 `METHOD.md` 的候选修改阶段，先给每一项标一个层/类型：

- `L0-security`；
- `L1-platform`；
- `L2-board`；
- `L3-settings`（菜单/语言/身份/默认值）；
- `cross-layer`（需要同时改多层，必须单独做风险计划）。

规则：

- **L3 不是 L1/L2 的替代**；
- L1/L2 需要供体/来源、模块边界、依赖和真机验证；没有这些就不进入“可刷写”；
- 任何 L0 不明、阻止启动、需要绕过签名的情况：停下，不生成可刷写镜像；
- “只读研究/离线分析”可以先做，但输出必须标注这是研究，不是成品。

## 4. CPU 支持类目标的特殊规则

- 先确定具体 CPU/Ryzen 型号、当前固件微码/AGESA/SMU 状态、官方支持列表；
- 先找能同时支持目标 CPU/APU 的供体平台栈；不要假设 G8/同厂商更新包一定包含 Vermeer；
- 微码只是入口；还需要 AGESA/SMU/APCB/内存初始化/电源管理；
- 只保留目标 CPU 支持、放弃旧 CPU 支持通常可以降低兼容面，但必须由人类明确决定；
- 社区“能点亮”的帖子只能作为 E0 线索，不能作为成功证明；
- 板级功能（风扇、温度、网卡、二次启动、电源）必须真机测试。

## 5. 安全模块检查清单

- [ ] 读固件模块列表，搜索 Boot Guard / Sure Start / Secure Boot / OEM verify / PSP / PSB / signature；
- [ ] 不把“Setup IFR 没看到”当成不存在；
- [ ] 查官方文档/维护手册是否提到安全启动或签名校验；
- [ ] 明确哪些是更新时校验、哪些是启动时校验（能确定的才写确定）；
- [ ] 不在研究中绕过校验；不把绕过写成“顺手”；
- [ ] 未知项写入风险和下一项测试，不要把未知说成安全或不安全。

## 6. 平台分类（不要硬编码 Intel）

| 平台/厂商 | 先看什么 | 不要假设 |
|---|---|---|
| Intel | flash descriptor、ME/CSME、GbE、BIOS region、Boot Guard | 不要假设必须有完整 Intel descriptor 才叫完整镜像 |
| AMD | PSP/ABL、AGESA、SMU、微码、APCB、FCH/SoC | 不要用 Intel descriptor 判断完整性 |
| 其他/OEM | 厂商更新包、签名、EC、UEFI/capsule 结构 | 不要套 Intel/AMD 的模块名 |

## 7. 相关参考

- `VENDOR_UPDATES.md`：厂商更新包/镜像提取；
- `DONOR_RESEARCH.md`：供体与跨层移植；
- `HP_285_CASE.md`：一个 AMD/OEM 案例；
- `IFR.md`：Setup/IFR；
- `EVIDENCE.md`：证据等级。
