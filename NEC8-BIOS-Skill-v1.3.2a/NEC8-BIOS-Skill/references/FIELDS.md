# 字段、偏移与命令

> **本文件是唯一数据源**：偏移、槽宽、记录名、不变量在此定义；其他文档可以引用一行摘要，
> 但不要重新定义，也不要另写一套数字。改任何数字请只改这里，并跑 `scripts/selftest.py`。

## NVRAM 记录

| 记录 | 用途 | 宽度 |
|---|---|---|
| `DmiVar0100010400` | 机型（附加） | 13–14 |
| `DmiVar0100010500` | 机型（主） | 13–14 |
| `DmiVar0100010700` | MTM/产品代码**或**序列号，视机器而定；可能显示为 System Serial Number | 10/21/23 |
| `DmiVar0100011a00` | 家族（如 MATE） | 5 |
| `DmiVar0100011900` | 旧序列号类槽（不保证三者相等，也不保证等于 SerialNUM） | 13–21 |
| `DmiVar0200020700` | 旧序列号类槽（不保证三者相等，也不保证等于 SerialNUM） | 24 |
| `DmiVar0b00220000` | 旧序列号类/SKU 槽（不保证三者相等，也不保证等于 SerialNUM） | 21 |
| `DmiVar0100010800` | UUID | 16 |
| `SerialNUM` | Lenovo 机型为机型+序列号组合；NEC 不要求这一关系 | 43 |

`plan` / `identity --show` 会对 `DmiVar0100010700` 附带只读提示：
`[likely serial]` / `[likely serial (truncated)]` /
`[likely MTM]` / `[likely MTM (truncated)]` / `[placeholder]` / `[role unknown]`。
这是启发式（先精确、后前缀；比对 `SerialNUM`、序列号记录、机型记录），不是结论。

**SerialNUM 核对哪些来源（v1.3.1f 起）**：

- 机型来源：`MODEL_NAMES` 的值必须唯一；
- 序列号来源：优先 `DmiVar0100010700` 中 `role_hint` 为精确 `likely serial` 的值；
  没有这样的 SKU 槽时，才把 `SERIAL_NAMES` 当候选，且**仅当它们全部相等**才算唯一来源；
- 不同 `SERIAL_NAMES` 字段**不假定是同一个序列号的副本**；来源不唯一或找不到就停下，不猜。

真实原厂样本可以出现“`0100010700` 是序列号，三个 `SERIAL_NAMES` 是不同长编号”的布局。
此时旧代码的 `serial records disagree` 是错误比较造成的假警报；v1.3.1f 只把识别出的来源与
SerialNUM 比较，不再要求三个 `SERIAL_NAMES` 互相相等。

**`identity --serial` 写哪些记录**：只写当前值等于该唯一来源的 `SERIAL_NAMES`/SKU 槽
（`0100010700` 在确认是序列号时优先），再更新 SerialNUM 的序列号段；其他值不同的旧身份槽**保持不动**。
唯一例外是用户明确给出的 `--overwrite-mtm`：只额外把 `0100010700` 这个 SKU 槽加入目标，
仍受等长/授权约束。`--allow-unequal-length` 只放宽长度，不扩大写入目标。`plan` 的 `serial` 是目标长度，
`serial_other` 是未写入的旧字段长度。来源不唯一或找不到时拒绝写文件。
改序列号后若无法保留完整的 43 B SerialNUM + 唯一来源，`identity` 拒绝落盘（即使带
`--allow-partial`/`--allow-unequal-length`）；不能把事后的 `unverified` 当通过。

**identity 只做等长替换**：新值必须与**每一条本次会写入的记录**等长；不等长直接拒绝，
`--allow-partial` 不生效。改完用 `identity --show` 确认。

`SerialNUM` 的已知样本布局是 **20 字节机型 + 23 字节序列号**；`identity` 会一起更新。
**在 Lenovo 机型（M720q/M920 等）上，`SerialNUM = 机型 + 序列号`**：写完校验，不一致默认拒绝。
**NEC 机型没有这个固件约束**，但本版工具对所有机型做统一数据一致性检查。
`--allow-serialnum-mismatch` 只放行“SerialNUM 值 != 唯一来源”的具体不一致；用户必须①确认要写入的机型和序列号正确，②明确接受这一具体不一致，并把授权记入 manifest。来源记录互相矛盾、找不到唯一来源、布局未知，或 SerialNUM 错到连来源都无法独立识别时，**这个开关不能绕过**。
这是已知样本的布局，**不是所有机器的常量**：真机可能更长。
`serialnum_show` 在第一个 NUL 处截断，忽略尾部 `\x01\x02` 结构字节；
`plan` 的 `SerialNUM` 行显示干净文本和实际长度（`N B`）。
`SerialNUM : consistent` 只在至少存在一条 43 B SerialNUM、所有 SerialNUM 都是 43 B、
机型来源和序列号来源都唯一且实际参与核对时打印；否则打印 `unverified`（来源矛盾则打印 hard 错误）。
没有 SerialNUM、被改名或只有非 43 B 记录，都不能报 `consistent`。

`_set_serialnum()` 只接受 `l == 43`；其它长度 warning
`layout unknown, skipped`，`identity` 默认不写文件。

长度 ≠ 43 时：在**副本**上用一次性脚本研判/写入，按 NUL/可打印边界确定 model/serial
分界，把假设写进 manifest，再用 `identity --show` 与回读验证；布局不清楚就停止。
**不要修改 `_set_serialnum()` 或 `tools/kitlib.py`**，也不要用 `--allow-partial` 绕过布局未知。

## 长度 / 数量可变

| 记录/字段 | 已知长度 | 处理 |
|---|---|---|
| `SerialNUM` | 43（可能更长） | 非 43 跳过；`plan` 显示长度，且不能报 `consistent` |
| `DmiVar0100010700` | 10/21/23 | 按实际槽宽写；MTM/序列号 guard |
| `DmiVar0100010400/0500` | 11/13/14 | 按实际槽宽写；数量随机器变化 |
| `DmiVar0100011a00` | 5/23 | 按实际槽宽写 |
| `DmiVar0100011900` | 13–21 | 按实际槽宽写；等长替换，不等长拒绝 |
| `DmiVar0200020700` | 24 | 按实际槽宽写 |
| `DmiVar0b00220000` | 21 | 按实际槽宽写 |
| `PlatformLang` | 6/10（payload 可变） | 按实际 `plen` 写；放不下跳过 |
| `Setup` | 5000/5017；stray 7 | live 过滤 `<0x135D` |
| `LastCheckSum` / `LastSetupdataSum` | 2；数量 1 或 2 | 只读/实验；不假设每 bank 都有 |

DMI **记录数量**也随机器变化，不能假设固定副本集合；先 `plan` 看清，再决定写哪几条。
`SERIAL_NAMES` 中只有当前值等于识别出的序列号来源的槽才是 `--serial` 的目标；
其他槽不参与等长检查，也不会被写。`plan` 的 `serial` 是目标长度，`serial_other` 是未写入的旧字段长度。

## 等长替换（identity）

`identity` 改任何文本字段前，先从 dump 解析该字段的旧文本长度：

```
python scripts/bioskit.py plan in.bin
#   lengths  : family=22, model=10, serial=9, serial_other=20/23, serialnum_model=10, serialnum_serial=9, sku=9, uuid=16
```

新值必须与**每一条将被写入的记录**等长；否则整次操作拒绝、不写文件，并逐条打印
`dump N chars, value M`。长度不是常量，也不来自配置——以 dump 打印出来的集合为准。

**"字符数"指旧文本的字符数，不是槽宽**：`_text()` 遇到 NUL 就截断，所以 10 B 槽里的
`888888888` 算 **9** 个字符；`plan` 的 `lengths:` 打印的就是这个集合（如 `sku=9/12`），
槽宽要看记录列表里的 `NB`。两者不是一回事——`--allow-unequal-length` 走的才是"按槽宽写 + NUL 填充"。

**只检查这次要写的那几条记录**：

- `--model` → `MODEL_NAMES` + `SerialNUM` 的机型段；
- `--serial` → 当前值等于唯一序列号来源的 `SERIAL_NAMES`/`SKU_NAMES` 记录（`--sku` 同时给出时不通过 `--serial` 写 SKU），
  + `SerialNUM` 的序列号段；其他值不同的旧身份槽不参与。只有显式 `--overwrite-mtm` 才会额外把
  `0100010700` SKU 槽加入目标；
- `--family` / `--uuid` / `--mac` → 各自那几条。

所以同一份 dump 上，改 `--model` 和改 `--serial` 的目标集合不同；`--serial` 只看真正的序列号来源，
`serial_other` 里的 20/23 字符旧字段既不会要求等长，也不会被写。

- `--allow-partial` 只放宽 MTM 守卫等 warning，**不放宽等长检查**；
- 等长写入只覆盖文本字节，不重写填充区，`SerialNUM` 尾部的 `01 02` 等结构字节原样保留；
- 同一字段的多条记录长度不一致时，没有单值能同时满足，工具会拒绝并列出所有长度。
- **放弃等长（仅用户明确要求）**：`--allow-unequal-length` 恢复“按槽宽写 + NUL 填充”的旧行为；它**不再隐式放行 SerialNUM 不一致**。
  **AI 不得在用户未提出时推荐或默认使用**；只有用户明确要求放弃等长检查时才可执行。它只放宽长度，不扩大目标。
  救砖底包也不默认需要它：先按 `lengths:` 选等长值；只有用户明确要改成长度不同的值时，才按这个规则使用该开关。输入不是随包救砖底包时，工具仍会打印 SHA256 告警。
- **SerialNUM 不变量（Lenovo 机型）**：`SerialNUM` 的机型段/序列号段通常应等于对应记录；`identity` 写完校验，
  不一致默认拒绝。只有具体 SerialNUM 值不一致，且用户①确认要写入的机型和序列号正确、②接受这一具体不一致后，才可用 `--allow-serialnum-mismatch`；该开关不放宽等长或其它 warning。`plan` / `identity --show` 仍会报告是否一致。
  NEC 机型没有这个固件约束；本版工具对所有机型做统一数据校验。来源记录矛盾、找不到唯一来源或布局未知时，这个开关不能绕过。

## 副本与两读

`bioskit map` 列出某个变量的全部物理副本：

```
name          offset    bank      state attr kind    len value        flag
PlatformLang  0x401440  0x400078  0xF0  0x01 default   6 b'en-US'
PlatformLang  0x424F47  0x400078  0xF0  0x05 live      6 b'zh-cht'    current
```

- `kind=default`：在 `StdDefaults` payload 内，是默认副本；
- `flag=current`：日志链里最新的那条（Setup 用 `live_setups`，避免选中 7 B 残留）；
- `flag=stale`：同名的旧日志副本；
- `flag=stray`：`Setup` 且 payload < `0x135D`。

`bioskit same a b`：逐字节比对两次读取。相同退出 0；不同退出 1，并打印差异区间。
它**不忽略 NVRAM**——两次读同一颗芯片就应该完全一致。
`verify-readback` 则相反：只要求 NVRAM 之外一致，NVRAM 内差异只计数；身份/语言是否生效要用 `plan <回读>` 核对。

## SKU

`--sku` 会写 `DmiVar0100010700`，但**不是无条件**：写入前仍执行下面的序列号槽守卫。
一旦给了 `--sku`，`--serial` 就不再通过普通路径写该记录。若该记录装的是序列号，
**不要改给别的 `--sku`**，否则会顶掉序列号、并让 `SerialNUM` 与它不一致。

写入前有一道强制检查：若该槽**当前值等于序列号**（`SerialNUM` 的序列号段或任一序列号记录），
或判定为它的**截断前缀**（`role_hint` 报 `likely serial` / `likely serial (truncated)`），
`--sku` 直接报错并拒绝写文件，提示改用 `--serial`。这道检查是为 E4 加的——
否则 `SerialNUM` 的序列号来源会失配，`identity` 会拒绝写文件或要求显式例外。
唯一放行是 `--sku X --serial X`：同一命令同时把 SKU 槽和 SerialNUM 序列号段改成同一个值；
或新 `--sku` 与当前值本来就相同（没有变化）。两种都不是“顶掉序列号后让它失配”。

**已知保守误拒（真实 77A 样本）**：某台真机的 model 是 `PC-MKM21CZG4`，其序列号记录也以
`PC-MKM21CZG` 开头。把该 model 的 9 字符截断值 `PC-MKM21C` 填进 `0100010700` 时，
`role_hint` 会先按“序列号前缀”判成 `likely serial (truncated)`，`--sku` 因此被拒绝。
这是 E4 守卫的安全优先行为，不是写坏镜像；已确认的真实 79A 样本中未观察到这种布局。
遇到时停下，把 `plan` 输出交给用户确认该槽到底是 MTM 还是序列号，不要改代码或绕过守卫。

## MAC

MAC 在 GbE `0x1000`/`0x2000`，**不属于 NVRAM 记录**；`plan`/`map` 的记录对比里不会出现它。

GbE 两块：

```
0x1000: 6 字节
0x2000: 6 字节
```

`0x1000` 必写；`0x2000` 只在**该块已有数据（非全 FF）**时镜像。
部分 79A 机器的 `0x2000..0x3000` 整块擦除，网卡只用 `0x1000`；往擦除块写 6 字节
会造成无意义的 NVRAM 外差异。**不支持 `auto`**；要随机 MAC 就让 AI 生成
`02:xx:…` 再显式传入。拒绝全 0、广播、组播。

救砖底包 MAC `E8:6A:64:88:88:88` 是构造的占位值。**同一个 MAC 不要出现在同一个局域网的两台机器上**（身份冲突）；
跨网段不受限。建议刷救砖底包前先改 MAC。工具**不自动检测或打印** UUID/序列号重复警告；是否重复由 AI/用户自行核对并提醒，重复不阻断写入。

## UUID

`DmiVar0100010800`，16 字节，按 SMBIOS 小端写（`uuid.bytes_le`）。
`--uuid auto` 每次生成**不同的随机 v4**（`uuid.uuid4()`，来自 `os.urandom`），**不可复现**。
只在用户明确要求改 UUID 时使用，不要作为身份修改的默认项；生成值必须记入 manifest。
需要可复现时传显式 UUID。

## Setup 键

> **首次开机自动写入未实现（测试两次均未成功）。** 本机测试（只改 Setup、改 `LastSetupdataSum`、改 `LastCheckSum`）
> 两次都未成功，首次开机仍被固件覆盖。以下只保留作逆向记录/`--show` 查看；不要再用 `--now/--default` 生成镜像。

`defaults --show` 使用这些键：

| 键 | VarOffset |
|---|---|
| `above4g` | `0x0A49` |
| `csm` | `0x1326` |
| `cfg_lock` | `0x0721` |
| `prochot` | `0x0758` |
| `quick_boot` | `0x0019` |
| `multi_monitor` | `0x135C` |

**Above 4G 生效条件**：`CSM=关闭`，且 `Above 4G=开启`，缺一不可。IFR 原文写明 `To use this feature, please disable CSM Support.`
原厂选项默认隐藏；暴露后不会自动禁用/关闭。重绑定后，**CSM=开启** 时即使菜单仍可改，也不生效；不要按菜单是否可改/置灰判断。
**实验路径还必须显式加 `--experimental`**；不加会直接退出
`first-boot Setup writes are disabled`。`defaults --show` 仍可只读使用。当前版本禁止把这条路径用于实际交付，
`above4g=on` 也必须显式带 `csm=off`；首次开机自动写入本身未实现，不应依赖该路径。

语义（历史记录，**不保证首次开机保留**）：

- `--now key=on`：只改 **当前 live Setup**（两个 store 各一条）；
- `--default key=on`：只改 **StdDefaults 内嵌 Setup**；
- 两者都传：理论上首次开机和 F9 都生效；
- 只传 `--now`：理论上首次开机生效，F9 回默认；
- 只传 `--default`：当前不变，F9 后生效。

**重要**：`--now` 改 live Setup 后，`LastCheckSum` 应等于 **live `Setup` payload 的 8 位字节和**。
但最后一次候选已同步 `LastCheckSum`，首次开机 **仍然被覆盖**，所以校验和不是充分条件；
该功能整体停用。

`LastSetupdataSum` 不是这个校验，保持原值。

## 47 条补丁构成

- **8 条可见性编辑**：7 条解锁 + 1 条压制 PPR；偏移 `0x36EB3`/`0x4F519`/`0x4FD73`/`0x4FF1B`/`0x4FF1F`/
  `0x4FF77`/`0x4FFD5`/`0x5E286`，新值 `0x46/0x47`；
- **39 字节操作数重写**（重绑定/劫持）：**19 个 16 位操作数 + 1 个单字节**被整体替换，
  例如 `0x1C63→0x0472`、`0x2A3C→0x2749`；单字节那条是 `0x4FFE8: 0x15→0x36`，
  与相邻操作数同属重绑定区，语义待 IFR 确认；**都不是显示/隐藏开关**；
- 已确认 3 个目标：

| 编辑偏移 | 旧值 → 新值 | 绑定到 |
|---|---|---|
| `0x4FE72` | `0x1363 → 0x0A49` | `above4g` |
| `0x4FF2F` | `0x1371 → 0x0721` | `cfg_lock` |
| `0x4FF58` | `0x1372 → 0x0758` | `prochot` |

- `SMT` 是**内存测试/PPR 项，不是超线程**；`Hyper-Threading Technology` 独立，不受影响。
- `Above 4G` 也是重绑定项，原项身份待 IFR；**CSM=开启** 时即使仍可改也不生效。
  要让它生效必须同时满足 **CSM=关闭** 和 **Above 4G=开启**。
- 重绑定后选项文字/默认值保持原厂观感；Above 4G 已用 DG1 实测生效，其余目标未逐一上机。
- 完整原名/新名需要解析 IFR；manifest 必须列出被借用位置的原项、目标偏移与新语义。

## PPR

原厂不显示；解锁菜单会把 PPR 露出来，所以 `patch` 里 `0x4FF77` 那条
（47 条中的第 40 条）把它重新隐藏：

```
PE32 + 0x4FF77: 0x12 -> 0x46
```

**不要**写 `LenovoPprToolMfg`：实测写 1/0 都不控制显隐。

## 语言

只通过写 `PlatformLang`（StdDefaults 模板 + live）实现。**未打满 47/47 且 live 不是目标语言（或无 live）**时，
可把语言并入 `patch --lang`；**已 47/47 或只改语言**时用 `lang --set`。`lang --set` 是单独改语言的稳定路径，不是唯一路径。
live 已经是目标语言时，不要运行 `patch --lang` 或 `lang --set`；否则会无谓重写 NVRAM。
**支持 `zh-cht` / `en-US` / `fr-FR`**：法语是内建的，曾因菜单 bug 露出，
按实验性处理；其他语言未确认，`bioskit` 默认拒绝。
联想机型（M720q/M920 等）本就能够显示中文；NEC8 原版 BIOS 只有英文。因此改中文不是所有机型的必选项。
**不要暴露 Setup 的 Language 项（`--language-menu`）**：它操作 HII 语言列表（EN/FR），
与 `PlatformLang` 是两套控制点；暴露后一交互会先提交 `en-US`，语言回跳英文。
F9（恢复默认设置）只恢复 Setup 变量，不会改变语言；不要为了保持语言设定去改默认设置模板。
`zh-cht` 是本固件的中文标签：BIOS 内无繁体字库，切到中文一律显示**简体**，不要按字面当成繁体。
有 live `PlatformLang` 时，语言由 live 决定；模板 `en-US` 不是回退风险，不要为了“保险”重写模板。
没有 live `PlatformLang` 时，固件使用 `StdDefaults` 模板：**NEC8 真机复测（2026-12-26）**只改两处模板（`en-US→zh-cht`，live 0）后刷入，开机界面为中文。此时不要以 `live none` 判失败；回读核对模板为目标标签且 `env ok`，最终以开机目视为准。
用户没要求改语言时，不要写 `PlatformLang`。
前提：`PlatformLastLangCodes` 含目标标签；`skip-language-setup` 若存在应为 1。

## 官方同款：一个变量挂两个问题（CSM；**不是本包改的**）

| 表单 | Prompt | QuestionId | VarStore | VarOffset | 守卫 |
|---|---|---|---|---|---|
| `CSM Configuration`（form `0x283A`） | `CSM Support` | `0x2839` | `1` | **`0x1326`** | `SuppressIf EqIdVal 0xE1E, 1` |
| `Startup`（form `0x271B`） | `CSM` | `0x29F8` | `1` | **`0x1326`** | `GrayOutIf 0xE0C` / `0x2855` |

**IFR 里“问题”和“写哪个变量”是分开的**：这两行名字不同、QuestionId 不同，但 `VarOffset`
都指向同一个变量（`0x1326`）。官方自己就做了“同一变量挂两个问题”。

本包的劫持手法与它同构（换 prompt/help 字符串 ID + 改 VarOffset），只是用在了
`Above 4G` / `CFG Lock` / `PROCHOT` 上。**CSM 本身没有被本包改过一个字节**——
与官方 ROM 逐字节相同。

> 出处：第一个会话的 IFR 核对（IFR 文本行、字节偏移均可复现）。本机未复跑；
> `CLAIMS.md` #8b 标它的证据等级。
> **手法来源**（#8c）：原始会话 `default-workspace/session-d888b95c…` turn 29 step 6 有记录——
> 用户提出“BIOS 是否能把深处设置放到表层”，AI 查完这组 CSM 双问题后随即提出“改可见问题 VarOffset”；
> 是**会话记录**级证据（设计过程可查），不是独立技术验证。
