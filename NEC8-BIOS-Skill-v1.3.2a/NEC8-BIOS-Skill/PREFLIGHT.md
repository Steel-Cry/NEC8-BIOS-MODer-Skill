# Preflight — 装载后先做这件事

> 作者：@Steel_Cry
> 包版本：**v1.3.2a**（2026-12-30）
> 目的：在碰用户 dump 之前确认包完整、补丁表没被改、关键常量与平台解析仍正确。**只读审计**。

## 硬性要求

```bash
python scripts/preflight.py
```

- 退出 0：继续；非 0：**停下**，把失败项和现场报告给用户；
- **不要**改 `SHA256SUMS.txt` 让它通过，不要重写 `patch/setup_v15.json` 或 `tools/kitlib.py`；
- 前置：Python **≥ 3.8**、仅标准库；`python` 是 Store 存根时用 `py -3` 或绝对路径。
- **硬件前提**：必须先确认机器型号/BIOS 版本，并由用户确认是 **79A 单颗 16 MiB SPI**；同一官方 BIOS 升级工具也覆盖 **16 MiB + 8 MiB 双芯片**主板，但本项目只支持单芯片。`plan` 只检查镜像，不能检测实物芯片数量。明显不是 79A 或双芯片就先停，避免白忙。
  核查时必须提供单芯片示例图 `images/05-single-16m-chip.jpg`。
**这是用户一旦表示要用本 skill，AI 第一条回复就要做的第一步**，不要等用户先提供 dump 或等 `plan` 之后再问。

## 21 项检查覆盖什么

| 组 | 内容 |
|---|---|
| 完整性 | `SHA256SUMS` 全部命中、无未列文件、救砖底包被列入 |
| 补丁表 | 47 条、偏移唯一、`0x4FF77` 是 `0x12→0x46`、旧 `0x4FF48` 已不在 |
| 常量 | `DEFAULT_KEYS` 六个偏移、identity 记录名、`SERIALNUM_NAME` |
| 平台 | 79A 识别 / 77A 拒绝 / 无 descriptor 拒绝 |
| 编码 | UUID `bytes_le` 往返 |
| 文件 | 7 份必备文档与脚本存在 |

它**不**验证字节管线。那由 `scripts/selftest.py` 负责：把 47 条反向应用到随包救砖底包得到 stock，
再正向 `patch`，输出必须**逐字节等于救砖底包**（8 项检查）。

它也不走 CLI。**第三层是 `scripts/regress.py`（36 项）**：79A 的 `plan` 正常，并对 NEC 样本打印 `OEM hint`（`possibly NEC`）、对去掉 marker 的变体不打印；合成 77A 的 `plan`
必须退出 2 且不打印 patch state；`--inspect` 仍退 2；`patch` 拒绝且不落盘；unknown 平台退 2；
**79A 但 Setup 压缩卷损坏**时 `plan` 也退出 2、打印 `not evaluated`、不打印 patch table；
截断的序列号槽位用 `--sku` 必须拒绝且不落盘；已 47/47 的镜像带 `--lang` / `--language-menu` 也必须拒绝且不落盘。
SerialNUM 按唯一识别出的来源核对；混合字段布局只写真实来源，来源矛盾/缺失 SerialNUM 不会被报成 `consistent`；`--allow-serialnum-mismatch` 只放行具体 SerialNUM 值不一致，来源须能独立识别，不放宽等长，也不能绕过来源矛盾或布局未知。`--serial` 写后失去完整来源时命令拒绝落盘；显式 `--overwrite-mtm` 仍只额外加入 `0100010700`。
改过 `tools/` 或 `scripts/` 之后，先重算 `SHA256SUMS.txt`，再跑 `preflight`、`selftest.py` 和 `regress.py`。

## 证据等级（AI 必须知道）

| 项 | 等级 |
|---|---|
| cleanbase_v6 中文 / PPR 原厂不显示 / 曾点亮 | 人工修复后**可点亮**；仅一台机器测试过，稳定性未验证 |
| `patch` 47 字节（菜单 + PPR） | 离线 + cleanbase 上的 PPR/菜单 |
| `lang` 中文 / 英文 / 法语 | 中文真机验证（含 NEC8 无 live `PlatformLang`、仅改 2 处 StdDefaults 模板的情况，2026-12-26 用户刷入后确认）；英文可恢复；**法语内建但实验性**（bug 露出）；其他语言未确认 |
| UUID 显式值 | **真机通过**（`12345678-1234-5678-9abc-def012345678`） |
| model / serial / MAC / `SerialNUM` | 当前机器状态已确认正确并可保存；`identity` 新代码离线验证，未做"改新值→刷入"的 A/B |
| `SerialNUM` 20+23 解析 | 离线；当前机器显示正确 |
| `OEM hint`（PC-M / MATE） | **代码 + 单台 NEC 样本**；只是“possibly NEC”线索，不是平台判定；需用户确认并对照 `references/MODELS.md` |
| NEC 的 `SerialNUM` | **作者陈述 + 两台 NEC dump（第二台由用户提供）**：NEC 固件不要求 `SerialNUM == 机型 + 序列号`；本版工具仍做统一数据校验。第二台 NEC8 原厂样本确认存在“不同 `SERIAL_NAMES` 长字段 + `0100010700` 才是序列号来源”的布局，v1.3.1f 按来源识别，不再要求它们互相相等 |
| 进 BIOS（F1/F2） | **作者陈述**：联想/NEC 进法不同，可同时按 F1、F2 确保进入；不是固件自动识别 |
| `defaults --now/--default` | 首次开机自动写入**未实现**（测试两次均未成功）；刷后手动确认 CSM=关闭、Above 4G=开启 |
| `plan` / `verify-readback` / `map` / `same` | 离线；`verify-readback` 只证明 NVRAM 外一致，身份/语言用 `plan <回读>` 核对 |
| 创造模式（从零构造 NVRAM） | **已放弃**：只成功过一例（即 `recovery/` 救砖底包），实现成本过高 |
| 77A / 73A / 67A / 双芯片（16+8） | 不支持；本项目只支持单颗 16 MiB SPI |

> **逐条断言的证据等级（真机 / 离线 / 代码 / 官方 / 未验证 / 继承未查）见 `references/CLAIMS.md`。**
> 引用某个行为前先看它在不在那张表里；标了“未验证 / 继承未查”的，只当待办，别当结论。

## 不要做

- 不要为了让 preflight 通过而改校验和或补丁表；
- 不要"顺手优化"已验证的偏移；
- 不要把 `recovery/` 当通用镜像；
- 不要自动刷写。

## 给更强模型的建议

你的价值在于：认真读 `references/`、核对 `plan` 与预期、发现异常时**停下来报告**、
用 `--show`/`plan`/`verify-readback` 做证据链。**不要**因为"我更强"就改写已验证的偏移——
那会让包失去可复现性。
