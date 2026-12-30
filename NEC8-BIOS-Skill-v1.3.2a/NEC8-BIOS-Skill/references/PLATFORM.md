# 平台识别与拒绝规则

## 支持

| 项 | 值 |
|---|---|
| 机型 | NEC8 / ThinkCentre M720q（已确认）；**M920 系列共用同一 BIOS 包（M1UKT 79A）**，部分机型可能也适用（未逐台验证） |
| 固件 | AMI Aptio V，M1UKT **79A** |
| 版本字符串 | `M1UKT79A1.79` |
| 镜像 | 16,777,216 字节整片 |
| 芯片 | **单颗** 16 MiB SPI |
| descriptor | `0x10` 处为 `5A A5 F0 0F` |
| BIOS 区 | 0x400000 起，12 MiB |

平台按**固件版本**判定，不按机型。NEC8 / M720q 大概率可互刷；
**为什么说 M920 也是 79A**：联想官方 BIOS 更新包（DS503907）标题即
「Flash BIOS Update - ThinkCentre M720t, M720s, M720q, M920t, M920s, M920q, M920x, ThinkStation P330 Tiny」，
版本 **M1UKT79A/1.0.0.121**——同一个包覆盖 M720 与 M920 系列。
（来源：<https://pcsupport.lenovo.com/hu/hu/downloads/ds503907>）

但这只证明**固件包相同**；具体某台 M920 的整片 dump 能否通过 `plan`、NVRAM/身份布局是否一致，
**没有逐台验证**。所以：**部分机型可能也适用**，仍要先拿自己的 dump 做 `plan` 验证，
不要直接套 recovery/整片镜像。`bioskit plan` 输出 `platform: nec8-79a` 才继续；
非 79A 退出 2。

注：`nec8-79a` 是固件族标签（M1UKT 79A），不是厂商判定；联想 M720q/M920/P330 Tiny 等使用同一 79A 固件的机型也会输出这个值。确认厂商要看 `OEM hint` 和用户确认。

**同一 BIOS 升级工具/包 ≠ 同一主板。** NEC/Lenovo 共用的是官方 BIOS 升级工具/包（M1UKT 系列）；
实际主板有**单颗 16 MiB SPI** 和 **16 MiB + 8 MiB 双芯片**两种版本。本项目使用编程器整片读写，
**只支持单颗 16 MiB 的版本**；16+8 双芯片版本不适用。
`platform()` 只校验 16 MiB 长度、descriptor 和版本串，**不能检测实物芯片数量**；
不能因为一份 16 MiB 的 dump 能通过 `plan` 就认定是单芯片，刷前必须由用户确认。
要求用户核查芯片数量时，必须提供单芯片示例图 `images/05-single-16m-chip.jpg`（与文档其他图片同样放在 `images/`）；用户一旦表示要用本 skill，AI 应在**第一条回复**就提出（不等 dump）。

NEC 与 Lenovo 的公开机型列表（包括 NEC `PC-MKM21CZG4` / `MKM21/C-4`、Lenovo M720/M920/P330 Tiny）
以及“NEC 官网列 73A、Lenovo 官方列 79A”的版本差异，见 `references/MODELS.md`。

## OEM 线索（不是平台判定）

`plan` 会先打印 `platform`，再打印一行 `OEM hint`：

- identity 中 model/serial 以 `PC-M` 开头，或 family=`MATE` → `possibly NEC`；否则 → `no NEC marker`。
- 这只是一条厂商线索，不是 `platform()` 的结果，不能替代 79A / 单颗 16 MiB 确认。看到 `possibly NEC` 时，请用户确认机型，并对照 `references/MODELS.md`；没有提示也不代表一定是 Lenovo。
- 只有一份 NEC 样本支持这些 marker；NEC dump 里可能没有 `NEC` 字样，并且仍含 `Lenovo`/`LENOVO` 字样，不能用全盘字符串判断厂商。
- NEC 机型没有 `SerialNUM == 机型 + 序列号` 约束；Lenovo 机型有（见 `FIELDS.md`）。本版工具仍对所有机型做统一数据校验；`--allow-serialnum-mismatch` 只放行具体的 SerialNUM 值不一致，来源记录矛盾或找不到唯一来源不能绕过。

## 拒绝

| 情况 | 处理 |
|---|---|
| `nec8-77a`（`M1UKT77A`） | 77A 是**旧版本**，不是不同机型；Lenovo 可按 Lenovo 官方升级到 79A 后再 dump；没有 77A 专用补丁 |
| `unknown`，且原因是 “an M1UKT version is present but is not supported” | 已知但不支持的 M1UKT 版本（例如 NEC 73A）；拒绝并停下，不要判成坏 dump，也不要把 Lenovo 79A 升级套给 NEC |
| `unknown`（无 descriptor / 无版本字符串） | 拒绝；可能是双芯片、其他厂商或损坏 dump |
| 16 MiB 但不是本平台 | 拒绝；不要靠“旧字节碰巧对上”继续 |
| 双芯片（16 MiB + 8 MiB） | 拒绝；本项目只走单颗 16 MiB 编程器流程，不能把双芯片机器的 16 MiB 半片读取当成完整 dump |
| 8 MiB / 32 MiB | 拒绝 |

## 站内布局的限制（不是平台限制，但会让 plan 缺行）

`platform()` 只验 16 MiB + descriptor 签名 + 版本串，**不验内部 FFS 布局**。
如果镜像里 Setup PE32 所在 section 用的是 **EFI 标准压缩（`ctype=1`）**，本包的解码器不支持
（只支持不压缩 `ctype=0` 与 LZMA），`plan` 会拿不到 Setup，因此**打不出** `PPR guard` / `patch state`。
随包救砖底包走 LZMA，不受影响；换一份 dump 时可能触发。

这种情况 `plan` 会打印 `PPR / patch state : not evaluated (<原因>)` 并**以退出码 2 结束**，
和"平台不对"同级处理：停下、报告、不要硬改。`patch` 遇到同样情况会直接拒绝、不落盘。
（v1.0.3 及更早：`plan` 在这条路径上仍退 0，只有这行文字提示。）

## 不要做

- 不要改 ME / descriptor / 微码；
- 不要跨**固件版本**套补丁表（79A 表只对 79A；不是按机型区分）；
- 跨型号（M920 系列等）先用自己的 dump 验证，不要直接刷 NEC8/M720q 的 recovery；
- 不要用软件刷写（AFU 等）；
- 不要发布**用户 dump 的**整片镜像（含用户 NVRAM）；包内 `recovery/` 救砖底包可自由公开传播。
