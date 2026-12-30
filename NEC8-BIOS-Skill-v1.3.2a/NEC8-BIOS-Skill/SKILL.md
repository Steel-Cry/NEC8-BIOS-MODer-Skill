---
name: nec8-bios-mod
description: Modify a NEC8 / ThinkCentre M720q (M1UKT 79A, single 16 MiB SPI) BIOS dump in "modify-and-hijack mode" - keep the user's own NVRAM, unlock hidden menus (which also exposes the PPR tool; one edit suppresses it again), switch the UI language through PlatformLang, change model/serial/UUID/MAC. M920-series models share the same M1UKT 79A BIOS package (some may also be compatible; not verified per model). Release v1.3.2a - commands and the 47-edit table remain compatible since v1.0.22; v1.3.1f changed the lengths output (adds serial_other; serial is now the write target) and fixed SerialNUM source identification/write scope plus the remaining P1 rule conflicts; v1.3.1g completed the remaining P2 documentation, exact-output and test cleanup; v1.3.2a is the release build of that content; v1.3.1d added the explicit identity --allow-serialnum-mismatch option; v1.3.1e fixed release-blocking rule conflicts; unverified items are still listed in PREFLIGHT.md. Requires a full 16 MiB dump (prefer the user's own; shared dumps or the bundled recovery base only under the conditions in §3.0/§7) and a hardware programmer; first-boot Setup defaults are NOT written automatically. A separate BIOS-Skill-Forge package is the research mode for new platforms/versions; this package does not auto-switch to it.
---

# NEC8 / M720q BIOS 修改（修改-劫持模式）· v1.3.2a

> 作者：@Steel_Cry

> **修改-劫持模式**：默认以用户自有设备的整片 dump 为基础做最小修改，保留原 NVRAM、分区表和其余结构；来源明确的共享 dump 及 §7 的救砖底包按对应章节处理（本包只做这个）。
> 「修改」指只改 47 个字节；「劫持」指其中 39 字节把已有选项行重绑定成其他功能（如 `SMT` 重新绑定成 `CFG Lock`）。
> 另一种操作叫**创造模式**（从零构造 NVRAM）：只成功过一例，就是包内 `recovery/` 救砖底包（人工修复后可点亮；只在一台机器上测试过，未验证其稳定性）。实现成本过高，已放弃；该救砖底包带有占位身份，可靠性也未验证，不应作为常规镜像使用。
> **研发模式**对应另一个独立包 `BIOS-Skill-Forge`（元技能）：用于为新平台、新版本或新硬件形态研发新的专用 skill，不直接修改本包。何时交给它见 §7.1。

> **自 v1.0.22 起，命令行参数与 47 条偏移表保持兼容**（可选参数可以新增；v1.0.4/v1.0.20 修正过 `plan` 的失败退出码）。v1.3.1f 对 `plan` / `identity --show` 的 `lengths` 输出有一处有意变化：新增 `serial_other`，`serial` 改为本次写入的目标长度。
> 接口兼容不等于“全部验证通过”；未上机实测的项目仍列在 `PREFLIGHT.md` 的证据表里。
> 证据等级见 `PREFLIGHT.md`；偏移、槽宽、记录名等数据事实见 `references/FIELDS.md`（唯一数据源）。
> 遇到 `PPR` / `SMT` / `CSM` / `MTM` / `SEL` / `E4` 这类缩写，不确定时先查 `references/GLOSSARY.md`，不要自行猜测含义。
> 想了解哪些行为经过验证、有没有已知的问题，看 `references/TEST_RESULTS.md`。
> 每条断言依据什么、哪一条尚未验证，见 `references/CLAIMS.md`。
> 遇到规则覆盖不到的情况，先读 `references/INTERNALS.md`。它解释了这个包为什么这样工作，便于你按同样的逻辑推理，而非机械照抄命令。
> 用户询问兼容机型或官方型号列表时，读 `references/MODELS.md`（NEC / Lenovo 官方公开机型，含版本差异说明）。
> 第一次使用，建议先读 `examples/GOOD_SESSION.md`。它是一份正确交互的全文，比本页规则更快让你对齐行为。
> 用户问“这能干什么”或“帮我介绍下”时，读 `examples/SHOWCASE.md`，按其中的顺序把 `images/` 下的图以绝对路径发给用户，每张图配一两句说明；不要只念功能列表。

## 0. 一切的前提：用户一旦表示要用本 skill，就先确认机型/BIOS 版本和芯片数量

只要用户表示要用这个 skill 处理自己的机器，即使还没给 dump、仍在读取芯片或准备 dump，第一条回复也不要运行 `plan`/`patch`/`identity`/`lang`，而应先请用户确认：

1. 机器型号（NEC8 / M720q / M920 等）和当前 BIOS 版本；
2. 主板是**单块 16 MiB BIOS 芯片**，还是 **16 MiB + 8 MiB 双芯片**；
3. 同时把 `images/05-single-16m-chip.jpg`（绝对路径）发给用户，作为芯片数量示例。
- **单颗 16 MiB + M1UKT 79A**：确认后再进入下面的流程；
- **16 MiB + 8 MiB 双芯片**：暂停执行skill，明确说明不支持，不要继续；
- **明显不是 79A（如 77A / 73A / 67A）或无法确定**：先停下，确认厂商和版本。只有在**该厂商自己的官方升级**明确提供 79A 时，才引导升级到 79A 后重新读取；不要把 Lenovo 79A 升级包套给 NEC（NEC 官方当前列 73A）。用户明确要求支持旧版时，才询问是否转研发模式。

`plan` 只检查镜像，不能证明实物芯片数量；`preflight` 可以先做，但不能替代这个确认。
用户确认之前不得生成镜像，也不要把 16+8 双芯片机型中 16 MiB 芯片读出的 dump（大概率有一半为空）当成完整 dump。

## 1. 必须遵守的规则（违反任意一条：停下、报告、不要试图绕开）

1. 默认只处理 **79A 单芯片 16 MiB**、**用户自有设备的**整片 dump；`plan` 不是 `nec8-79a` 就停下。**例外**：§3.0 中来源明确的共享 dump，以及 §7 的共享 dump / 救砖底包；都必须按对应章节的条件处理。
   机型和芯片数量按 §0：用户一旦表示要改机，就要求确认，并发示例图（不用等待用户发送 dump 文件）。
   共用官方 BIOS 升级工具或升级包，**不等于使用同一主板**：主板可能是**单颗 16 MiB SPI**，也可能是 **16 MiB + 8 MiB 双芯片**；
   本项目用编程器整片读写，**只支持单颗 16 MiB**。`plan` 只检查镜像，不能证明实物芯片数量，刷前必须由用户确认；16+8 双芯片不适用。
   要求用户核查芯片数量时，**必须先把 `images/05-single-16m-chip.jpg`（绝对路径）发给用户**；图中是单芯片机型主板的示例。
2. **只生成镜像，不刷写**。编程器、夹具、电压和回读都归用户负责。
3. **只做用户明确要求的修改**。模板与 live 不一致、身份字段可疑时，只报告，不自行“修复”。
4. 文本必须**等长替换**。不等长时整次拒绝，不写入文件；`--allow-unequal-length` 只在用户明确要求时使用，AI 不得在用户未提出时推荐或默认使用。
5. `SerialNUM == 机型 + 序列号` 只适用于 Lenovo 机型（M720q/M920 等）；NEC 机型没有这个固件约束。但本版 `identity` 对所有机型统一做数据一致性检查：按唯一识别出的机型和序列号来源核对 SerialNUM；不一致时默认停下。只有用户①确认要写入的机型和序列号正确、②明确接受这一具体不一致后，才可用 `--allow-serialnum-mismatch` 放行并记入 manifest。来源记录互相矛盾、没有唯一来源、布局未知，或 SerialNUM 改错后来源无法独立识别时不能绕过；不要用 `--allow-unequal-length` 代替。
6. 用户没有要求改语言，就不要运行 `lang`，也不要写 `PlatformLang`。注意联想机型本就能够显示中文，NEC 机型原版BIOS只有英语，因此这个功能不是必选的。
7. 不改 ME / descriptor / 微码，不改 47 条偏移表，不用软件刷写（AFU 等会被签名拒绝）。
8. 输出路径 ≠ 输入路径（包括 Windows 大小写别名和硬链接；工具会拒绝，不要绕过）。

### 1.1 自主权与例外

AI 可以做只读检查、读文档、联网查资料、列出方案和风险；这些只读操作不需要逐条请求批准。需要生成或修改镜像时，仍按本文件的流程取得用户明确要求。遇到规则覆盖不到的情况，先读 `INTERNALS.md` / `CLAIMS.md`。

- `--allow-unequal-length`、`--allow-partial`、`--overwrite-mtm`、`--allow-serialnum-mismatch` 等放宽开关，只在用户明确要求后使用；AI 不得在用户未提出时推荐或默认加入命令，并在 manifest 记录授权。一次授权只对当次操作有效。用户已明确要求修改身份并确认机型和序列号无误后，AI **可以说明** `--allow-serialnum-mismatch` 的放行范围、后果和必须记入 manifest；这不是主动推荐。救砖底包的 `--allow-unequal-length` 仍须用户明确要求放弃等长后才可给出。
- 正常任务不得通过修改包内代码、47 条表或 `SHA256SUMS.txt` 来绕过检查；这类修改按 §8 走维护流程。
- 不得伪造测试结果、证据或图片。

## 2. 完成判据（DoD）

任务算“做完”必须**同时**满足以下条件；缺任何一条，就只说明已经做到哪一步：

- [ ] `scripts/preflight.py` → `21 checks, 0 failed`（文档里的 21/21 是摘要）；
- [ ] `plan`：平台 `nec8-79a`、身份与语言符合要求；`SerialNUM : consistent with model + serial` 才能当作已核对；若显示 `unverified`，或来源记录互相矛盾，要停下来问用户，不能当成通过。**例外**：用户按 §1 规则 5 完成两步确认并授权 `--allow-serialnum-mismatch` 时，允许只有与该授权对应的同一 SerialNUM 值不一致，并记入 manifest；其它新的不一致仍要停下；
- [ ] `patch`：`volume diffs : 47 (expected 47)`，或 `already patched (47/47)`；
- [ ] `identity`：**零未授权 warning**（用户明确要求并记入 manifest 的 `SerialNUM mismatch allowed`、`partial write allowed` 等授权告警不阻断；其它 warning 仍要停下来询问，不要把 `--allow-partial` 当作默认手段）；
- [ ] `verify-readback` 退出 0（**只证明 NVRAM 之外逐字节一致**；NVRAM 内的差异只报告）；
- [ ] `plan <回读>`：平台、身份、语言与期望一致（身份和语言在 NVRAM 内，必须用这一步核对；`SerialNUM` 按唯一来源核对）；若已记录上述授权，允许同一预期不一致，否则要求一致；
- [ ] 语言：有 live 时 live 为目标；没有 live 时 `StdDefaults` 模板为目标且 `env ok` 即可（NEC8 无 live 的模板路径已真机复测，见 §4）；
- [ ] manifest 交付：输入/输出 SHA256、逐条改动、被重绑定项、回滚镜像、人工待办。

**“镜像生成了”不等于“做完了”**。没达到 DoD 前，不要说“完成”“没问题”或“可以刷了”。

**SerialNUM 例外**：只有 SerialNUM 的机型/序列号段与唯一识别出的来源不一致，且用户完成两步确认（① 要写入的机型和序列号正确；② 接受这一具体不一致）后，才可用 `--allow-serialnum-mismatch`。它只放行这种值不一致，不放宽等长或其它 warning；来源记录互相矛盾、没有唯一来源、布局未知，或 SerialNUM 错到连来源也无法独立识别时不能用它绕过。`plan` 仍会显示不一致；只要它与这次授权对应且已记入 manifest，DoD 按预期例外接受。任何新增的、未授权的不一致仍然停下。不要用 `--allow-unequal-length` 代替。

## 3. 五步流程

### 3.0 先确认你手上是哪一份 dump

**只处理用户明确交给你的那一份**：用户给的文件名，或用户指着说“就这个”的那一个。
没有输入时，正确做法是**询问**，不是**查找**。到磁盘上搜一个“看起来能用”的 `.bin` 来顶替，是这类事故最常见的起点。

**输入是不是用户自己的机器，由用户一句话定义**，不要靠文件长相去猜：

| 用户说的 | 你怎么做 |
|---|---|
| “这是我的 dump” | 按用户自己的机器处理：`plan` → 问需求 |
| “别人给的 / 网上下的 / 共享的 dump” | **可以处理**。先按 §3.1/§3.2 自检并 `plan`，向用户说明这是第三方镜像、来源和可靠性未验证，风险自负；按 §3.5 复核与回读。若要在同一局域网使用，必须避免 MAC 冲突（冲突就改 MAC）。机型/序列号/UUID 是否重写由用户决定。 |
| “包内 `recovery/` 救砖底包” | **不按普通共享 dump 处理**。它是已应用 47 条 + 中文 + 占位身份的救砖底包，可靠性未验证；按 §7 的最后手段处理。 |
| 说不清来源 | **停下来询问**，不要自己挑 |

出现以下任一情况，**停下来询问**：

- 用户没给路径，或说“文件还在机器上”；
- 用户给了好几份镜像，但没有说用哪一份；
- 用户说“读出来了”，但你手上没有文件，或者文件名对不上；
- 文件与用户的描述对不上（例如用户说从没升级过，文件却是 79A；或用户说是自己的，身份却是占位值或别人的）。

你推断出的身份、长度和结论都要标明来源（例如“来自你给我的 `xxx.bin`”），不要把别处的镜像说成“用户的机器”。**共享镜像重写身份不等于清除痕迹**：NVRAM 里的启动项、日志、UUID 历史都可能保留原机信息，这几点要一并告诉用户。

### 3.1 自检

```bash
python scripts/preflight.py
```

退出 0 才继续。非 0 时停下并报告。**不要改 `SHA256SUMS.txt` 让它通过**，也不要重写补丁表。

Python ≥ 3.8，仅使用标准库；Windows 上如果 `python` 是 Store 存根，就用 `py -3` 或绝对路径。

### 3.2 认平台、读现状

```bash
python scripts/bioskit.py plan <dump>
```

`plan` 先打印 `platform`，再打印 `OEM hint`。如果显示 `possibly NEC`（identity 中 model/serial 以 `PC-M` 开头，或 family=`MATE`），把“这可能是 NEC 机型”告诉用户，请用户确认，并对照 `references/MODELS.md`；如果没这个提示，也不要直接假定是 Lenovo，仍要询问用户。**这只是厂商线索，不是平台判定**，不能替代 79A/单芯片确认。

`SerialNUM` 按唯一识别出的机型来源和序列号来源核对：`consistent` 才通过；`unverified` 或来源记录互相矛盾时停下。**NEC** 没有这个固件约束，但本版工具仍做统一的数据一致性检查；要保留某一处具体的不一致，须按 §1 规则 5 完成两步确认后用 `--allow-serialnum-mismatch`。**Lenovo** 有 OEM 规则，同样默认要求一致，补偿方式相同。

只读输出包括：`OEM hint` / `platform` / `identity`（含 `lengths:`）/ `MAC` / `SerialNUM` / `PPR guard` + `patch state` / `language`。
`lengths:` 里的 `serial` 是本次会写入的序列号来源；`serial_other` 是其他旧序列号类字段，不会被 `--serial` 改动。
平台不是 `nec8-79a`（77A、unknown、双芯片）→ 停。已知但不支持的 M1UKT 版本（例如 73A）看 `platform` 给出的原因，不要仅因 `unknown` 就判成坏 dump。

注：`nec8-79a` 是固件族标签（`M1UKT79A`），不是厂商判定；联想 M720q/M920/P330 Tiny 等使用同一 79A 固件的机型也会输出这个值。确认 NEC 或 Lenovo 要看 `OEM hint` 和用户确认。这里的停止条件应理解为“不是 79A 固件才停”，而不是“不是 NEC 才停”。

若想在停下之前查看用户机器的身份和长度，用 `plan <dump> --inspect`：**仅在镜像仍是 16 MiB 时**照样打印身份、`lengths:`、MAC 和语言；
不是 16 MiB 时只打印 `image is not 16 MiB; no further diagnostic`，不做身份诊断。它**不评估 79A 的补丁表**（会明确写 `not evaluated`），并且**仍然退出 2**。也就是说，可以查看诊断信息，但不能据此修改。

### 3.3 问需求（第一反应模板）

把以下三项交给用户，然后**停下来等待回答**：

1. `preflight` 一行结论 + `plan` 摘要（平台、OEM hint、patch state、身份、长度、语言）；
2. 请用户确认要改什么：菜单 / 语言 / 机型 / 序列号 / UUID / MAC；
3. 把 `lengths:` 原样贴给用户（`serial` / `serialnum_serial` 等写入目标必须等长；`serial_other` 不会被写），并确认风险自担（单芯片已在 §0 确认）。

**不要问“首次开机生效还是 F9 默认也生效”**。自动写入功能未能实现（测试了两次，均未成功），统一说明刷写后已有设置不会改变，解除隐藏产生的新项目需要手动设置。

**需求不具体时：只诊断，不产出镜像。** 对“优化一下”“帮我弄一下”“总觉得不对劲”“你看着办吧”这类说法，不要自己挑一件事就去生成。应运行 `preflight` + `plan`，把“能做什么 / 各自代价 / 需要用户提供什么值”列成一份清单让用户选择，然后**停下**。只有当用户说清了**要改什么**（菜单 / 语言 / 某几个身份字段），才进入生成步骤。

区别在于：**“改什么”必须由用户决定**；只有当**值**的决定权被交回时（例如“序列号你编一个”），才可以使用明显的占位值，并在 manifest 里标 `PLACEHOLDER`。

### 3.4 生成

只做 `patch` 时直接输出 `.final.bin`；如果之后还要做 `identity` / `lang`，保留 `.patched.bin` 中间件，便于回滚。命名规则见 §6，命令见 §4。

### 3.5 复核 + 交付

`plan <out>` 复核 → 按 `templates/MANIFEST.md` 生成 manifest → 用户刷写并回读 → `verify-readback`（NVRAM 外）→ `plan <回读>`（身份/语言）。

## 4. 需求 → 命令

| 用户说                                                                         | 命令                                                                                                                                                                                  |
| ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 「解锁菜单」（**用户说法**；这条同时含 7 解锁 + 1 重新隐藏 PPR + 39 字节劫持） | `bioskit.py patch in.bin out.bin`                                                                                                                                                     |
| 改中文（0/47 或部分已打，且 live 不是目标/没有 live）                          | `bioskit.py patch in.bin out.bin --lang zh-cht`；已 47/47 会报错且不产文件，改用 `lang`；live 已是目标时不要再写语言                                                                  |
| 只改语言                                                                       | `bioskit.py lang in.bin out.bin --set <zh-cht\|en-US\|fr-FR>`                                                                                                                         |
| 改身份                                                                         | `bioskit.py identity in.bin out.bin --model … --serial … [--uuid …] [--mac …]`                                                                                                        |
| 改家族（少用）                                                                 | `--family <值>`：参与等长检查，但**不参与 Lenovo 的 `SerialNUM` 不变量**（NEC 本来就不要求）——写错不会报错，`plan` 也不会发现（只有 `lengths: family=` 会变）；只在用户明确要求时使用 |
| 改 UUID（仅明确要求）                                                          | `--uuid <uuid>`；`auto` 是随机 v4、不可复现，必须记入 manifest                                                                                                                        |
| 改 MAC                                                                         | `--mac 02:AA:BB:CC:DD:EE`（**不支持 auto**，必须显式给出）                                                                                                                            |
| 改 SKU（慎用）                                                                 | `--sku …`：写 `0100010700` 且压掉 `--serial` 的正常写入，但仍受序列号槽守卫；**该槽装的是序列号（含截断前缀）时拒绝**。唯一同步例外：`--sku X --serial X`（同一值同时更新 SerialNUM） |
| 强写 `0100010700`                                                              | `--serial … --overwrite-mtm`：显式把该 SKU 槽加入目标（确认该槽是序列号才用，仍需等长/用户授权）；不放宽其他旧槽                                                                      |
| 允许部分写入                                                                   | `--allow-partial`：只放宽 MTM 守卫等 warning；**等长检查它不放宽**                                                                                                                    |
| 放弃等长（需用户明确要求）                                                     | `--allow-unequal-length`：NUL 填充，**不扩大写入目标**；只在用户明确要求放弃等长时使用                                                                                                |
| 用户完成两步确认并接受某一具体 SerialNUM 不一致                                | `--allow-serialnum-mismatch`：只放行 SerialNUM 的机型/序列号段与唯一来源不一致；来源矛盾/无来源/布局未知不绕过；不放宽等长或其它 warning；授权和确认写入 manifest                  |
| 只看当前值                                                                     | `bioskit.py defaults in.bin --show`（首次开机自动写入未实现；`--now/--default` 不要使用）                                                                                              |
| 看一个变量有几份、哪份生效                                                     | `bioskit.py map in.bin <变量名>`                                                                                                                                                      |
| 两次读取是否一致                                                               | `bioskit.py same a.bin b.bin`                                                                                                                                                         |
| 刷后比对回读                                                                   | `bioskit.py verify-readback out.bin readback.bin`：只保证 NVRAM 外一致；身份/语言用 `plan readback.bin` 核对                                                                          |

> **`identity --serial` 写哪些记录**：先识别唯一的序列号来源；只写当前值等于该来源的旧序列号类/SKU 槽（`DmiVar0100010700` 在确认是序列号时优先），并更新 SerialNUM 的序列号段。其他值不同的旧身份槽保持不动；唯一例外是用户明确给出的 `--overwrite-mtm`：它只额外把 `0100010700` 这个 SKU 槽加入目标，仍受等长/授权约束。来源不唯一或找不到时停下。`--allow-unequal-length` 只放宽长度，不会扩大写入目标。改序列号后若无法保留完整的可识别来源，`identity` 拒绝落盘。`plan` 的 `serial` 是目标长度，`serial_other` 是未写入的旧字段长度。

> **已知 `--sku` 误拒（真实 77A 样本）**：77A 真机 model `PC-MKM21CZG4` 与序列号记录共享前缀
> `PC-MKM21CZG`。把该 model 的 9 字符截断值 `PC-MKM21C` 放进 `0100010700` 时，`role_hint`
> 会先按序列号前缀判成 `likely serial (truncated)`，导致 `--sku` 保守拒绝。这不是数据损坏；
> 已确认真实 79A 样本中未观察到。遇到时停下，把 `plan` 输出给用户确认槽位角色，不要绕过守卫。
> `PC-MKM21CZG4` 是公开的 NEC 配置型番，不是个人隐私；公开型号可以引用，但序列号/UUID/MAC 等唯一标识仍不得写入包文档。

**47 字节指 Setup 模块解压后的差异数，不是整片文件只有 47 字节不同。** 固件卷会被 LZMA 重新压缩、
后续文件会位移，所以整片哈希和整片字节差异数会大得多。验收看 `volume diffs : 47` 和工具的不变量；
不要用“整片哈希相等”或“整片 diff 只有 47 字节”来证明只改了 47 字节。

`patch` 一共修改 Setup 模块的 47 字节，**三件事一次做完**，所以不要把整条补丁统称为“解锁”：

- **7 条解锁**（可见性编辑）：把 `SuppressIf` / `GrayOutIf` 条件改成恒不挡 → 隐藏的菜单项出现；
  **Chipset 菜单和显示菜单里的「多显示支持」就是这样出现的**；
- **1 条重新隐藏 PPR**：解锁会连带露出 PPR 工具，这条把它重新隐藏；
- **39 字节劫持**（重绑定 = 19 个 16 位操作数 + 1 个单字节）：修改已有可见行的指向，
  **目的是把 `Above 4GB` / `CFG Lock` / `PROCHOT` 三个开关放到高级菜单首页**（更容易找到，不必进入二级菜单）；
  **不会删除原选项**——原选项还在固件里，只是那一行现在显示新功能（如 `SMT` 行显示 `CFG Lock`）。
  目前只有 `Above 4G` 有 DG1 实机验证；`CFG Lock` / `PROCHOT` 还没有逐项上机验证，不要把它们说成已经全部验证。

注意：这三个开关**不是解锁独有的产物**。按原理，不解锁、只做劫持也能把它们绑到可见行上，原版 BIOS 的 CSM 设置就是这样的；
注：本包没有试过单独走这条路径，本包把解锁和劫持一起做了。

对最终用户来说，它只影响**选项是否显示以及出现位置**，不新增固件功能。
已知行为 R2：重绑定后，**CSM=开启**时 Above 4G 即使仍可改，也不生效。它只在 **CSM=关闭** 且 **Above 4G=开启** 时生效，缺一不可；不要用菜单是否可改或是否置灰来判断它是否生效。

### 4.1 设置项位置：以对应图片为准

AI 只要回答某个设置项在哪里，就必须把对应图片（绝对路径）一起发给用户；文字只能做摘要：

| 设置项                                              | 位置                             | 对应图片                        |
| --------------------------------------------------- | -------------------------------- | ------------------------------- |
| Above 4GB MMIO / CFG Lock / Bi-directional PROCHOT# | **高级菜单**首页（第一页）       | `images/01-advanced-menu.jpg`   |
| Chipset 菜单                                        | **设备**菜单底部（不是高级菜单） | `images/02-chipset-menu.jpg`    |
| 多显示支持                                          | **设备 → 显示菜单**              | `images/03-display-menu.jpg`    |
| 主机型号/序列号/UUID/MAC                            | **主菜单 → 系统概述**            | `images/04-system-overview.jpg` |
| 单/双 BIOS 芯片数量                                 | 主板实物                         | `images/05-single-16m-chip.jpg` |

实际 BIOS 的文字可能因语言或版本不同而变化；**位置以图片为准**。

### 4.2 没有对应图片时

- 包里没有该位置的截图时，**先直接说明**：“包内没有这个位置的图片，我不能确认精确位置。”不要编造，不要生成或拼接截图，也不要把无关的图说成对应图。
- 需要精确位置时，可以**联网搜索**，把结果作为“**可能的位置**”提供：附上来源链接，说明机型和 BIOS 版本差异，并明确标注“未验证”；如果搜索不到，就只说明不知道。
- **仅限“回答设置项位置但没有图”这一场景**：不要胡编乱造，也不要拿其他机型或模拟器的截图冒充本机位置。

**语言要点**：`zh-cht` 是本固件的中文标签，字形实际是**简体**，不要承诺“繁体界面”；`fr-FR` 内建，但由菜单 bug 暴露，按实验性处理；`--language-menu` **已禁用**（暴露它会让语言回跳 `en-US`），不要用 `--i-know-it-breaks-language` 绕开。F9 （恢复默认设置）不会改变语言，不要为了保持语言设定修改默认设置模板。

**有 live 且已经是目标语言时，不要再运行 `lang` / `--lang`**：如果 `plan` 的 live `PlatformLang` 已经是 `zh-cht`，就说明界面已经是中文；模板 `en-US` 不影响显示（`FIELDS.md` 语言节），重写模板只会让同一份输入产出不同的字节（本机实测多改 10 字节 NVRAM）。这种请求的正确做法是**只做 `patch`**，并在回复里说明“界面本来就是中文，没有重写语言记录”。

**没有 live `PlatformLang` 时**（`plan` 显示 `live PlatformLang: none`、模板 `en-US`）：不要因此判定改语言失败或停下。`patch ... --lang <tag>` / `lang ... --set <tag>` 会改两处 `StdDefaults` 模板，并输出 `template 2, live 0 -> zh-cht (env ok)`；**NEC8 真机复测（2026-12-26）**确认，这种无 live、仅改模板的情况刷入后开机界面就是中文。回读仍显示 live none 时，按“模板=目标标签且 env ok”核对，最终以开机目视为准；有 live 时仍以 live 为准。

**已 47/47 时不要再把 `--lang` 当作后续操作**：`patch` 会明确报错，且不写输出文件；改语言应改用 `lang <input> <output> --set <tag>`。

## 5. 停在哪

**回滚基线**：本文件的“原始 dump”/“回滚镜像”统一指**本次刷写前对当前芯片的整片读取**（连同 SHA256 保存），不是最初的共享 dump、救砖底包或更早的备份。即使按 §7 使用共享 dump 或 recovery，也必须先完成这次读取；做不到就如实说明没有可保证的回滚基线，不要承诺“写回原始 dump 就能恢复”。

| 现象                                                                           | 动作                                                                                                                |
| ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------- |
| `preflight` 非 0                                                               | 停；报告失败项；不要修改校验和                                                                                      |
| `plan` 平台不是 `nec8-79a`                                                     | 停；77A/73A/67A 先确认厂商和版本，只有厂商自己的官方升级提供 79A 才引导升级后重读（NEC 73A 不套 Lenovo 79A）；unknown 看原因，可能是双芯片、坏 dump 或已知但不支持的 M1UKT 版本。可加 `--inspect` 只读查看 |
| `plan` 的 `OEM hint` 显示 `possibly NEC`                                       | 只是线索：告知用户并请其确认机型，对照 `references/MODELS.md`；不是平台判定，不能代替 79A/单芯片确认                |
| `plan` 显示 `SerialNUM != model + serial` / `serial records disagree`          | 停。来源记录互相矛盾不能绕过；只有具体 SerialNUM 值不一致，且用户完成两步确认后才可用 `--allow-serialnum-mismatch`。NEC 没有固件约束，但本版工具仍做数据校验 |
| `identity` 因 SerialNUM 来源矛盾、找不到来源或布局未知而拒绝                   | 停；把 `plan` 和 `lengths:` 给用户确认来源；`--allow-serialnum-mismatch` 不能绕过这类问题；不要用 `--allow-unequal-length` 绕过 |
| `identity --serial` 写后无法保留完整 43 B SerialNUM + 唯一来源                  | 停；命令已拒绝落盘（即使带 `--allow-partial` / `--allow-unequal-length`）；不要改工具或事后把 `unverified` 当通过 |
| `plan` / 回读显示 `live PlatformLang: none`，但 `StdDefaults` 模板已是目标语言 | 不是失败，不要因此停下；无 live 时以模板为准（NEC8 真机复测），最终以开机目视为准                                   |
| `plan` 打印 `PPR / patch state : not evaluated` 并退出 2                       | 停；说明镜像布局或压缩不受支持（`references/PLATFORM.md`），不要改表或绕过                                          |
| `patch` 报 "edit(s) do not match this image"                                   | 停；这不是本平台或表已变，不要“试一下”                                                                              |
| `patch` 已 47/47 且带 `--lang` / `--language-menu`                             | 停；语言或菜单未应用、无输出；改用 `lang`                                                                           |
| `--sku` 被拒且 `plan` 显示 `likely serial (truncated)`，用户称该槽是 MTM       | 可能是已知前缀歧义（真实 77A model `PC-MKM21CZG4`）；停下并报告 `plan`，不要绕过                                    |
| `identity` 给出未授权/新增 warning                                             | 停；把 warning 原文和 `lengths:` 交给用户，等用户决定；已记录在 manifest 的授权例外按 §2 DoD 处理                    |
| 等长不满足                                                                     | 停；除非用户**明确**要求放弃等长                                                                                    |
| `verify-readback` 非 0                                                         | 让用户写回本次刷前整片读取（回滚基线），不要连续刷写；若没有这次读取，如实说明无保证回滚基线                         |
| `verify-readback` 退出 0 但 `NVRAM bytes differing > 0`                        | 不要只看退出码；用 `plan <回读>` 核对身份、语言和 `SerialNUM`                                                       |
| 用户要求刷写、改 ME 或换 77A 表                                                | 拒绝，并说明边界                                                                                                    |

## 6. 交付物

- 唯一镜像交付物始终叫 `<input 去后缀>.final.bin`；
- 如果本次只做 `patch`：直接输出 `<input 去后缀>.final.bin`，不需要另造一份重复的 `.patched.bin`；
- 如果 `patch` 后还有 `identity` / `lang`：先把 patch 的中间态保留为 `<input>.patched.bin`，再生成
  `<input 去后缀>.final.bin`；`.patched.bin` 只用于回滚或复核，不要作为交付物交给用户；
- manifest 必填：输入/输出 SHA256、47 条里哪些解锁、哪些重绑定、被重绑定项、回滚镜像、人工待办；
- 刷写步骤和“首次开机手动确认并设置 CSM=关闭、Above 4G=开启（CFG Lock 按需）”写进 manifest，不要只做口头承诺；
- 未经用户同意，不要转发或公开用户的 dump（包内 `recovery/` 救砖底包除外，作者声明可自由传播）。

### 6.1 刷写提醒（写进 manifest，不要只口头带过）

- 只支持**单颗** SPI；双芯片（如 `W25Q128JV + W25Q64JV`）不适用；
- 请用户确认编程器和烧录夹可以正常用于这台机器的芯片；用户不懂时，请用户提供主板、芯片丝印、编程器或烧录夹的型号或照片，由 AI 联网查兼容性并说明依据，再由用户确认。
- 机器完全断电（拔电源，按几下开机键放电）；
- 首次开机进 BIOS：联想和 NEC 的进 BIOS 方式不同，**开机时同时按 F1、F2** 确保进入；进去后手动确认并设置：CSM=关闭、Above 4G=开启；CFG Lock 按需（见 §6）；
- 读不出就停：先检查接触或供电，**不要带着失败的读取去写**。
- 刷写不会改变已有的设置（例如 CSM）；如果 CSM 原来是开启的，需要手动关闭；Above 4G 也需要手动开启。

## 7. 没有原始 dump（少数情况）

> 默认前提是**用户自有设备的 dump**——这个模式需要整片读写，用户通常都有。
> **进入这一节之前，必须先听到用户明确说出：“原机 dump 拿不到了”。**
> 在那句话之前，即使用户手上没有文件，也只能向用户索要；**不要主动提出共享镜像或救砖底包**，
> 更不要因为“目录里有个东西看起来能用”就自行进入这一节。

听到这句话之后，按以下顺序处理：

1. **原厂态（0/47）的同平台共享 dump**——M1UKT 79A / 16 MiB / 单芯片。它比救砖底包干净：
   没有被改过的补丁状态，身份也容易核对；
2. **`recovery/NEC8_79A_cleanbase_v6.bin`**——没有原机 dump、也找不到同平台共享 dump 时的最后手段；不要求机器已经变砖。已应用 47 条 + 中文 +
   占位身份，**可靠性未验证**。修改它的身份时，先按 `lengths:` 选等长值；只有用户明确要求放弃等长，才用 `--allow-unequal-length`，`--allow-partial` 只在出现需要用户确认的 warning 时使用。

共享 dump 通常带原机的机型/序列号/UUID/MAC；救砖底包带的是占位身份。一般建议改成自己的值；如果要改 MAC，必须显式给出。
同一个局域网内不要出现两台同 MAC 的机器；UUID/序列号重复不一定造成网络冲突，但也不建议多台共用。

**正常开机的机器不要仅因没有备份就刷 recovery**：先找同平台共享 dump，或保持不动；只有确实要走到最后手段时才用 recovery。无论走共享 dump 还是 recovery，**刷前必须先对当前芯片做整片读取并保存 SHA256**（§5 的回滚基线）；没有这次读取就没有可保证的回滚，必须如实告诉用户。

**分发共享镜像前要提醒用户**：即使身份字段已重写，镜像里仍可能残留原机的 NVRAM 痕迹
（启动项、日志、UUID 历史）。是否提供、提供给谁，由用户决定，但这件事必须明确告知。

## 7.1 研发模式（BIOS-Skill-Forge）何时调用

本包是**修改-劫持模式**，只处理已验证的 NEC8 / M720q（M920 系列共用同一包，但未逐台验证）单颗 16 MiB、M1UKT 79A 路径。出现以下任一情况时，停在当前包范围之外，向用户说明；旧版本先按 §0/本条下方确认厂商官方升级，其余情况**询问**是否改用研发模式。不要自行研究，也不要自动切换：

- 目标平台、固件版本或芯片布局不在本包支持范围内：77A / 73A / 67A / 其他版本、16+8 双芯片、其他 BIOS 家族、不同压缩/Setup/NVRAM 布局等；
- 用户想为新机型、新版本或新硬件形态建立新的专用 skill；
- 需求超出本包 47 条表和命令的能力边界，需要研究新的可见性/绑定/身份/语言结构；
- 用户问“能不能把这个 skill 泛化到另一台机器或另一个型号”——这需要研发新 skill，不是修改当前 79A 镜像。

边界补充：

- **旧版本先确认厂商官方升级是否真的提供 79A**：Lenovo 77A 可在 Lenovo 官方升级到 79A 后重新读取；NEC 官方当前列 73A，没有已验证的 Lenovo 79A 路径，不要把 Lenovo 升级包套给 NEC。只有在用户明确要求专门支持旧版时，这属于新项目，才询问是否转研发模式；
- **正常 NEC8 任务不调用研发模式**：菜单、语言、身份、风险说明、回读复核都留在本包。`plan` 拒绝、未知或布局不支持时也先停下，不要以“研发一下”为名绕过本包门禁；
- 研发模式是独立的元技能包，**不直接刷写、不直接套用本包 47 条表、不把研究结果直接并回本包**；它的产出是新的平台专用 skill，以及相应的证据和测试；
- **本包不内置研发模式包**：当前环境没有 `BIOS-Skill-Forge` 时，停下并告知用户需要该包；
- 是否切换由用户明确决定；切换前保留本包当前状态、版本、hash 和证据。不要把“研发”当作先改坏再说的理由。

### 7.2 IFR 与复核（正常使用不需要）

正常的 NEC8 `plan` / `patch` / `identity` / `lang` **不需要 IFR**：47 条表已经冻结并有自检。只有用户明确要求复核或重建 47 条表、核对 IFR 证据，或分析新的可见性/绑定时，才需要 IFR：

1. 用本包现成的 FFS 解析器找出或导出 Setup：
   ```text
   python tools/ffsdiff.py <dump> --list
   python tools/ffsdiff.py <dump> --extract-pe32 <Setup GUID> -o setup.pe32
   # 不给 PE32 时可改用 --extract-ffs
   ```
2. IFR 提取器**不在本包内**。它的官方下载地址、版本、校验值、实际命令和 sidecar 输出规则写在研发模式 `BIOS-Skill-Forge` 的 `references/IFR.md`。
3. 当前环境没有研发模式包时，停下并询问用户或说明需要该包；不要靠记忆猜测 IFRExtractor 的下载地址、模块 GUID 或 offset。
4. 不要把“没有 IFR”当作拒绝正常 NEC8 / m720q任务的理由，也不要顺手把 `plan/patch` 变成一次 IFR 研究。

## 8. 维护本包（用户明确要求时）

可以改代码，但必须：① 不动已验证的 47 条偏移与救砖底包；② 升版本号、重新计算 `SHA256SUMS.txt`，再运行 `preflight`（`21 checks, 0 failed`）、`python scripts/selftest.py`（`8 checks, 0 failed`）
**和** `python scripts/regress.py`（CLI 门槛，36 项）——全部通过才继续；
③ 重新打 zip，回填交付 README 的哈希。
**1.1 之后同样照此办理**：内容变了就升版本；不升版本，等于让两个不同产物共用一个名字。

## 9. 当前版本还欠什么

当前版本**保持接口兼容**：命令行参数与 47 条偏移表自 v1.0.22 起保持兼容；输出在 v1.3.1f 有上述 `lengths` 变化。下面这些工作尚未完成，
它们决定的是“能不能放心用在真机上”，而不是“接口稳不稳”：

`identity` 全链路上机、39 字节重绑定逐项核对、救砖底包在第二台机器上点亮、
`map` 的“哪份生效”固件实测、法语入口稳定、77A/73A/双芯片兼容声明。

首次开机自动写入已确认未实现（测试两次均未成功），当前明确不支持；刷后由用户在 BIOS 手动设置。

证据状态见 `PREFLIGHT.md` 的证据表——**接口兼容不等于全都验过**。

这是个开源项目：上机验证需要其他机器或其他操作者，作者一个人做不完。**谁有条件，谁补**——补完后把证据写进 `PREFLIGHT.md` 那张表，并按 §8 升版本。欢迎有能力者 FORK 本项目。

## 10. 参考

- `references/FIELDS.md` — 偏移、槽宽、记录名、不变量（**唯一数据源**）
- `references/PLATFORM.md` — 平台判定与拒绝规则
- `references/TEST_PLAN.md` — 上机验收清单
- 研发模式：独立包 `BIOS-Skill-Forge`（不在本包内）；何时调用见 §7.1
- `references/MODELS.md` — NEC / Lenovo 官方公开机型列表；NEC 官网列 73A、Lenovo 列 79A 的差异说明
- `examples/GOOD_SESSION.md` — 一次正确交互全文 + 六条反例
- `PREFLIGHT.md` — 证据等级（真机 / 离线 / 停用）
