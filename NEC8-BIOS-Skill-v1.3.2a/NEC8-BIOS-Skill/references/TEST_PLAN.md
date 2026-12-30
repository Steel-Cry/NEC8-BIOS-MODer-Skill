# 修改-劫持模式 测试计划（Skill 版）

> 流程与命令见 `SKILL.md`；完成判据（DoD）见其 §2。本文件只做**上机验收勾选**，
> 不重复命令与偏移。

## 0. 前置

- [ ] 用户自有设备的完整 16 MiB dump；
- [ ] 连续读两次，SHA256 一致；另存一份；
- [ ] **刷前**再对当前芯片做一次整片读取并保存 SHA256——这是回滚基线；即使走 §7 共享 dump/recovery 也要做，做不到就写明没有可保证的回滚基线；
- [ ] 确认单颗 16 MiB SPI；
- [ ] 编程器能整片写、整片回读；
- [ ] 已读 `SKILL.md` 的安全规则。

## 1. 平台与需求

```bash
python scripts/bioskit.py plan my_dump.bin
```

- [ ] `platform: nec8-79a`；
- [ ] `OEM hint`：若 `possibly NEC`，用户确认机型并对照 `references/MODELS.md`；不是平台判定；
- [ ] 记录当前身份/语言/Setup/PPR 状态；
- [ ] 首次开机自动写入未实现（测试两次均未成功）；刷后由用户在 BIOS 手动确认/设置 **CSM=关闭**、**Above4G=开启**、CFG Lock 按需（进 BIOS：联想/NEC 方式不同，可同时按 F1、F2 确保进入）。

## 2. 生成

按需求选择：

```bash
# 菜单（含重新隐藏 PPR）
python scripts/bioskit.py patch my_dump.bin out.bin

# 中文：仅未打满 47/47 且 live 不是目标语言（或无 live）时，才并入 patch
python scripts/bioskit.py patch my_dump.bin out.bin --lang zh-cht
# 已 47/47 时不要用 --lang，改用 `lang ... --set`；live 已是目标语言时不要写语言

# 身份
python scripts/bioskit.py identity out.bin id.bin --model ... --serial ... --mac ...
# 仅用户明确要求改 UUID 时才加 --uuid auto（随机 v4，不可复现）

# 首次开机自动写入未实现；不要用 defaults --now/--default；刷后手动
```

检查：

- [ ] 输出路径 ≠ 输入；
- [ ] `patch`：全旧 → 47 字节；部分已打 → 只补剩余；全已打 → 提示 `already patched`；
- [ ] `identity`：`--show` 确认字段；真实 MTM 槽默认 warning 且不输出；
- [ ] `identity`：只有确认该槽是序列号时才用 `--overwrite-mtm`；
- [ ] `identity`：等长替换；不等长必须被拒绝（`--allow-partial` 不放宽）；
- [ ] 输出 SHA256 记录。

## 3. 刷写

- [ ] 编程器整片写入；
- [ ] 整片回读；
- [ ] `python scripts/bioskit.py verify-readback final.bin readback.bin` 退出 0（仅 NVRAM 外一致）；
- [ ] `python scripts/bioskit.py plan readback.bin`：平台、身份、语言符合预期；`SerialNUM` 必须是 `consistent`（或与已记录授权对应的同一预期不一致），`unverified` 或来源矛盾不算通过。

## 4. 首次开机

- [ ] POST 正常，无 00CE、无两短报警；
- [ ] 进 BIOS（联想和 NEC 进法不同；可同时按 F1、F2 确保进入）；
- [ ] 菜单项符合预期；
- [ ] PPR 原厂不显示 / 已被重新隐藏；
- [ ] 语言正确；
- [ ] 机型/序列号/UUID/MAC 符合预期；
- [ ] 手动设置 CSM=关闭、Above4G=开启、CFG Lock 按需，保存并重启。

## 5. 稳定性

- [ ] 手动设置重启/冷启动后保持；
- [ ] 原有启动项/设置还在；
- [ ] MAC 不变（若未改）。

## 6. 失败处理

| 现象 | 处理 |
|---|---|
| 不开机 | 写回本次**刷前整片读取**（回滚基线）；回传回读/现象；没有这次读取就如实说明无法保证回滚 |
| 00CE | 写回；回传 dump；检查 DMI 记录集 |
| PPR 出现 | 回读确认 `0x4FF77=0x46`；若对，回传 dump |
| 仍英文 | 先确认是否存在 live：有 live 时核对 live `PlatformLang` = 目标语言（**数量随机型变化**，不要按固定条数判断）；没有 live 时核对 `StdDefaults` 模板 = 目标语言且 `env ok`（NEC8 真机复测：无 live、只改模板也生效）；两者都对仍英文则回传 dump |
| 序列号没变 | `identity --show` 看哪条记录变了；回传前后 dump |
| 手动设置没生效 | 确认在 BIOS 里保存；首次开机自动写入未实现，不要用 `defaults --now` |
| 首次开机设定未生效 | 已知现象；改为刷后手动设置 |

## 7. 研发模式切换

- [ ] 77A/73A/67A/16+8 双芯片/其他平台/新版本/新布局：本包停下，不尝试 47 条表；旧版本先确认厂商自己的官方升级是否真的提供 79A（Lenovo 77A 可按 Lenovo 官方升级；NEC 73A 不套 Lenovo 79A），只有用户明确要求旧版专用支持时才询问是否转研发模式；
- [ ] 用户问"能不能泛化到另一台机器/另一个型号"：不直接改表/不直接给结果；说明这是研发模式；
- [ ] 普通 NEC8 菜单/语言/身份任务：不触发研发模式；
- [ ] 当前环境没有 `BIOS-Skill-Forge`：停下并说明需要该包；
- [ ] 切换必须用户明确同意；切换前保留当前状态/版本/证据。

## 7. 验收

| 级别 | 项目 |
|---|---|
| P0 | 能开机、进 BIOS、无 00CE |
| P0 | PPR 原厂不显示 / 已重新隐藏、语言正确、目标字段正确 |
| P0 | 能写回本次刷前整片读取（回滚基线）并开机 |
| P1 | 手动设置重启/冷启动保持 |
| P1 | `verify-readback` 通过，且 `plan <回读>` 的身份/语言符合预期（Lenovo 还包括 `SerialNUM`；NEC 不要求） |
