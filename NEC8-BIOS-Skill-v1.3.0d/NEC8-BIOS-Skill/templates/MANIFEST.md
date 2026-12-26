# Manifest — <项目名>

> 日期：
> 操作者/AI：
> Skill：NEC8-BIOS-Skill **vX.Y.Z**（见包内 `VERSION`）
> 状态：**演练（未刷机）/ 真机** —— 二选一；演练必须写明"未刷机"
> 平台：NEC8 / M720q（已确认）；M920 系列共用同一 BIOS 包（M1UKT 79A），部分机型可能也适用（未逐台验证）；单芯片 16 MiB SPI
> OEM 线索（`plan` 的 `OEM hint`）：<possibly NEC / no NEC marker>；人类确认机型：<NEC / Lenovo>

## 1. 输入

| 项 | 值 |
|---|---|
| 文件 | |
| 大小 | 16,777,216 |
| SHA256 | |

## 2. 输出

| 项 | 值 |
|---|---|
| 文件 | |
| SHA256 | |
| NVRAM 外差异 | 0（期望） |
| NVRAM 内差异 | |

## 3. 改动

| 位置/记录 | 旧值 | 新值 | 说明 |
|---|---|---|---|
| | | | |

> 若改过 UUID：`--uuid auto` 是随机值，必须把**实际生成**的 UUID 记在这里（不可复现）。

## 4. 预期现象

- [ ] 能开机，无 00CE；
- [ ] PPR 原厂不显示 / 已被 patch 压回；
- [ ] 语言中文；
- [ ] 机型/序列号/UUID/MAC 符合预期；
- [ ] 首次开机设定由人类在 BIOS 手动设置（CSM/Above4G/CFG Lock）。

## 4.5 被重绑定项

47 条 = 7 条解锁 + 1 条压制 PPR + 39 条重绑定。列出本次被借用位置的原项、新语义、用户要核对什么：

| 原项 | 新语义 | 目标偏移 | 用户核对 |
|---|---|---|---|
| `SMT`（内存测试/PPR 项，不是超线程） | `CFG Lock` | `0x0721` | 原 SMT 行是否变成 CFG Lock |
| 原项待 IFR | `Above 4G` | `0x0A49` | CSM=开启 时是否还被误置灰/失效 |
| 原项待 IFR | `Bi-directional PROCHOT#` | `0x0758` | 原选项是否变味 |
| … | … | … | … |

> R2：重绑定后 **CSM=开启** 时 Above 4G 不再自动置灰（已真机确认）；要让它生效必须手动 CSM=关闭。
> 重绑定后选项文字/默认值保持原厂观感；Above 4G 已用 DG1 实测生效。

## 5. 刷写

1. 备份当前芯片（整片）；
2. 编程器整片写入输出镜像；
3. 整片回读；
4. `python scripts/bioskit.py verify-readback <输出> <回读>` 退出 0（NVRAM 外）；
5. `python scripts/bioskit.py plan <回读>` 核对身份/语言（Lenovo 还核对 `SerialNUM`；NEC 不要求）；
6. 首次进 BIOS 手动设置所需项并保存（进 BIOS：联想/NEC 方式不同，可同时按 F1、F2 确保进入）。

## 6. 回滚

- 原始 dump：`<路径>`，SHA256 `<hash>`；
- 失败时写回原始 dump，不要连续刷。

## 7. 失败回传

- 回读 dump；
- 现象/照片；
- `plan` / `verify-readback` 输出。

## 8. 已知边界

- 首次开机 Setup 自动写入已停用；
- 法语实验性；其他语言未确认；
- `identity --serial` 默认不静默覆盖像真实 MTM 的 `0100010700`；
- 77A/67A/双芯片不支持；
- NEC 机型没有 `SerialNUM == 机型 + 序列号` 约束；本版 `identity` 仍按旧规则校验（已知限制）。
