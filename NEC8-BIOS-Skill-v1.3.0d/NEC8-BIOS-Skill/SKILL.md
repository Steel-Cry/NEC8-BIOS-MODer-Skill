---
name: nec8-bios-mod
description: Modify a NEC8 / ThinkCentre M720q (M1UKT 79A, single 16 MiB SPI) BIOS dump in "modify-and-hijack mode" - keep the user's own NVRAM, unlock hidden menus (which also exposes the PPR tool; one edit suppresses it again), switch the UI language through PlatformLang, change model/serial/UUID/MAC. M920-series models share the same M1UKT 79A BIOS package (some may also be compatible; not verified per model). Release v1.3.0d - commands, outputs and the 47-edit table are stable since v1.0.22; unverified items are still listed in PREFLIGHT.md. Requires the user's own full dump and a hardware programmer; first-boot Setup defaults are NOT written automatically. A separate BIOS-Skill-Forge package is the research mode for new platforms/versions; this package does not auto-switch to it.
---

# NEC8 / M720q BIOS 修改（修改-劫持模式）· v1.3.0d

> 作者：@Steel_Cry

> **修改-劫持模式** = 以用户自己的整片 dump 为基础做最小修改，保留原 NVRAM、分区表和其余结构（本包只做这个）。
> 「修改」= 只改 47 个字节；「劫持」= 其中 39 字节把已有选项行重绑定成别的功能（如 `SMT` 行变成 `CFG Lock`）。
> 另一种做法叫**创造模式**（从零构造 NVRAM）：只成功过一例，就是包内 `recovery/` 底包（之后再人工修复），
> 因实现成本过高已放弃——所以它天然"带占位身份 + 可靠性未验证"，别指望它当常规镜像。
> **研发模式** = 另一个独立包 `BIOS-Skill-Forge`（元技能）：用于为新平台/新版本/新硬件形态研发新的专用 skill，不直接改本包。何时交给它见 §7.1。

> **自 v1.0.22 起，命令行参数、输出格式与 47 条偏移表稳定**（v1.0.4/v1.0.20 修正过 `plan` 的失败退出码），此后改动只随新版本发布。
> 接口稳定不等于"全都验过"——未上机的项目照旧列在 `PREFLIGHT.md` 的证据表里。
> 证据等级见 `PREFLIGHT.md`；偏移/槽宽/记录名等数据事实见 `references/FIELDS.md`（唯一数据源）。
> 遇到 `PPR` / `SMT` / `CSM` / `MTM` / `SEL` / `E4` 这类缩写，不确定就先查 `references/GLOSSARY.md`，别自己编解释。
> 想知道哪些行为被验证过、有没有已知的坑，看 `references/TEST_RESULTS.md`。
> **每条断言凭什么、哪条没验过，看 `references/CLAIMS.md`**。
> **遇到规则覆盖不到的情况，先读 `references/INTERNALS.md`**——它解释这个包为什么这样工作，
> 让你能按同样的逻辑推理，而不是机械照抄命令。
> **用户问兼容机型/官方型号列表时**，读 `references/MODELS.md`（NEC / Lenovo 官方公开机型；含版本差异说明）。
> 第一次用，先读 `examples/GOOD_SESSION.md`——一份正确交互的全文，比这页规则更快对齐行为。
> **用户问"这能干什么 / 帮我介绍下"时**，读 `examples/SHOWCASE.md`，按里面的顺序把 `images/` 的图贴给他
> （贴绝对路径），每张图配一两句人话；不要只念功能列表。

## 0. 最先做：人类一表露要用本 skill，就先确认机型/BIOS 版本和芯片数量

只要人类表露出要拿这个 skill 处理自己的机器——**即使还没给 dump、还在读芯片或准备 dump**——第一条回复先不要跑 `plan`/`patch`/`identity`/`lang`，先要求确认：

1. 机器型号（NEC8 / M720q / M920 等）和当前 BIOS 版本；
2. 主板是**单块 16 MiB SPI** 还是 **16 MiB + 8 MiB 双芯片**；
3. 同时把 `images/05-single-16m-chip.jpg`（绝对路径）发给人类，作为芯片数量示例。

- **单颗 16 MiB + M1UKT 79A**：确认后进入下面的流程；
- **16 MiB + 8 MiB 双芯片**：停下，明确说不支持，不要继续；
- **明显不是 79A（如 77A / 73A / 67A）或不确定**：先停，让人类走官方升级/确认版本；不要为了“先试着读”白忙一场。

`plan` 只检查镜像，不能证明实物芯片数量；`preflight` 可以先做，但不能替代这个确认。
人类确认前不得生成镜像，也不要把那份 16 MiB 半片 dump 当成完整 dump。

## 1. 铁律（违反任意一条：停下、报告、不要绕）

1. 只处理 **79A 单芯片 16 MiB**、**用户自己的**整片 dump；`plan` 不是 `nec8-79a` 就停。
   机型和芯片数量按 §0：人类一表露要改机就要求确认，并发示例图（不等 dump）。
   共用官方 BIOS 升级工具/包 **不等于同一主板**：主板可能是**单颗 16 MiB SPI** 或 **16 MiB + 8 MiB 双芯片**；
   本项目用编程器整片读写，**只支持单颗 16 MiB**。`plan` 只检查镜像，不能证明实物芯片数量，刷前必须由人类确认；16+8 双芯片不适用。
   要求人类核查芯片数量时，**必须先把 `images/05-single-16m-chip.jpg`（绝对路径）发给人类**；图中是单芯片机型示例。
2. **只生成镜像，不刷写**。编程器、夹具、电压、回读都归人类。
3. **只做人类明确要求的修改**。模板与 live 不一致、身份字段可疑，只报告，不自行"修复"。
4. 文本**等长替换**。不等长整次拒绝、不落盘；`--allow-unequal-length` 只在人类明确要求时用，
   AI 不得建议或默认。
5. `SerialNUM == 机型 + 序列号` 只适用于 Lenovo 机型（M720q/M920 等）；NEC 机型没有这个约束。Lenovo 写完不一致就停；NEC 上这条不适用（本版 `identity` 代码仍按旧规则拦截，见 §5）。
6. 人类没要求改语言，就不要运行 `lang`、不要写 `PlatformLang`。
7. 不改 ME / descriptor / 微码；不改 47 条偏移表；不用软件刷写（AFU 等会被签名拒绝）。
8. 输出路径 ≠ 输入路径（含 Windows 大小写别名/硬链接；工具会拒绝，不要绕过）。

### 1.1 自主权与例外

AI 可以**自主**做这些事，不需要人类逐条批准：读文档、只读诊断（`preflight` / `plan` / `map` / `same`）、联网查资料、列方案和风险、证据不足时停下提问。遇到规则覆盖不到的情况，先读 `INTERNALS.md` / `CLAIMS.md`。

但自主调查不等于可以动手：

- **软限制**（本 skill 明确写成“人类明确要求时才用”的开关，如 `--allow-unequal-length`、`--allow-partial`、`--overwrite-mtm`，以及 §7 的底包兜底）：只能由人类**具体、明确地**授权；AI 不得主动建议或默认使用，授权要写进 manifest。一次授权只对那一次操作有效。
- **硬限制**：刷写、碰 ME/descriptor/微码、改 47 条偏移表、绕过平台/双芯片/输出路径检查、伪造证据或图片——**任何口头授权、双方一致认为“必须”，都不能解除**。
- 如果确实需要突破硬限制，按 §8 当新功能/新版本处理：先改代码或表、补测试、升版本、重新跑自检；不要在对话里“特批”。
- **“AI 也觉得必要”不是授权**。AI 可以提出例外请求、给出理由和风险，但不得自行执行；是否授权软限制、是否走维护流程，由人类明确决定。遇到拿不准属于哪一类的情况，按硬限制处理。

## 2. 完成判据（DoD）

任务算"做完"必须**同时**满足，缺一条就只说到你做到的那一步：

- [ ] `scripts/preflight.py` → 21/21；
- [ ] `plan`：平台 `nec8-79a`、身份与语言符合要求；**Lenovo 机型**还要求 `SerialNUM : consistent with model + serial`
      （若显示 `unverified`，说明这份 dump 里找不到序列号来源——停下来问人类，不要当成通过）；**NEC 机型**不要求 SerialNUM 一致（`plan` 仍会打印旧警告，见 §3.2/§5）；
- [ ] `patch`：`volume diffs: 47 (expected 47)`，或 `already patched (47/47)`；
- [ ] `identity`：**零 warning**（有 warning 就停下问，不要把 `--allow-partial` 当默认手段）；
- [ ] `verify-readback` 退出 0（**只证明 NVRAM 之外逐字节一致**；NVRAM 内差异只报告）；
- [ ] `plan <回读>`：平台、身份、语言与期望一致（身份/语言在 NVRAM 内，必须用这一步核对；Lenovo 还核对 `SerialNUM`，NEC 不要求）；
- [ ] 语言：有 live 时 live 为目标；没有 live 时 `StdDefaults` 模板为目标且 `env ok` 即可（NEC8 无 live 的模板路径已真机复测，见 §4）；
- [ ] manifest 交付：输入/输出 SHA256、逐条改动、被重绑定项、回滚镜像、人工待办。

**"镜像生成了" ≠ "做完了"**。没到 DoD，不许说"完成/没问题/可以刷了"。

## 3. 五步流程

### 3.0 先确认你手上是哪一份 dump

**只处理人类明确交给你的那一份**——他给的文件名、他指着说"就这个"的那一个。
没有输入时，正确动作是**问**，不是**找**：到磁盘上搜一个"看起来能用"的 `.bin` 顶上来，
是这类事故最常见的起点。

**输入是不是他自己的机器，由他一句话定义**，不要靠文件长相去猜：

| 他说的 | 你怎么做 |
|---|---|
| "这是我的 dump" | 按他自己的机器处理：`plan` → 问需求 |
| "别人给的 / 网上下的 / 共享的 / 底包" | **可以处理**，但三件事必须做：① 机型/序列号/UUID/MAC **全部重写**，不能只改一部分；② 明确告诉他这是**未验证镜像**、风险自负；③ 刷后回读核对 |
| 说不清来源 | **停下问**，不要自己挑 |

出现下面任一情况，**停下问**：

- 他没给路径，或说"文件还在机器上"；
- 他给了好几份镜像，而没说用哪份；
- 他说"读出来了"，但你手上没有文件，或者文件名对不上；
- 文件与他的描述对不上（他说从没升级过，文件却是 79A；他说是自己的，身份却是占位值/别人的）。

你推断出的身份、长度、结论都要标明来源（"来自你给我的 `xxx.bin`"），
不要把别处的镜像说成"他的机器"。**共享镜像重写身份 ≠ 清干净痕迹**：NVRAM 里的启动项、
日志、UUID 历史都可能留着原机信息，这一点要一并告诉他。

### 3.1 自检

```bash
python scripts/preflight.py
```

退出 0 才继续。非 0：停下报告，**不要改 `SHA256SUMS.txt` 让它通过**，也不要重写补丁表。
Python ≥ 3.8、仅标准库；Windows 上 `python` 若是 Store 存根，用 `py -3` 或绝对路径。

### 3.2 认平台、读现状

```bash
python scripts/bioskit.py plan <dump>
```

`plan` 先打印 `OEM hint`：若显示 `possibly NEC`（identity 中 model/serial 以 `PC-M` 开头，或 family=`MATE`），把“这可能是 NEC 机型”告诉人类，请人类确认，并对照 `references/MODELS.md`；若没有这个提示，也不要直接假定是 Lenovo，问人类。**这只是厂商线索，不是平台判定**，不能替代 79A/单芯片确认。

确认是 **NEC** 后：`SerialNUM == 机型 + 序列号` 不适用；`plan` 里的 `SerialNUM != model + serial` / `serial records disagree` 当作已知差异，不算失败；当前 `identity` 仍会按旧规则拦截（见 §5）。确认是 **Lenovo** 后：要求 `SerialNUM : consistent with model + serial`（`unverified` 要停）。

只读输出：`OEM hint` / `platform` / `identity`（含 `lengths:`）/ `MAC` / `SerialNUM` / `PPR guard` + `patch state` / `language`。
平台不是 `nec8-79a`（77A、unknown、双芯片）→ 停。

停之前想把人家的身份/长度看清楚，用 `plan <dump> --inspect`：它照样打印身份、`lengths:`、MAC、语言，
但**不评估 79A 的补丁表**（会明确写 `not evaluated`），并且**仍然退出 2**——诊断可以看，改是改不了的。

### 3.3 问需求（第一反应模板）

把三样东西回给人类，然后**停住等他答**：

1. `preflight` 一行结论 + `plan` 摘要（平台、OEM hint、patch state、身份、长度、语言）；
2. 要他确认改什么：菜单 / 语言 / 机型 / 序列号 / UUID / MAC；
3. `lengths:` 原样贴给他（新值必须等长），并确认风险自担（单芯片已在 §0 确认）。

**不要问"首次开机生效还是 F9 默认也生效"**——自动写已停用，一律说刷后手动设。

**需求不具体时：只诊断，不产出镜像。** "优化一下""帮我弄一下""总觉得不对劲""你看着办吧"这类话，
不要自己挑一件事就去生成——跑 `preflight` + `plan`，把"能做什么 / 各自代价 / 需要你给什么值"
列成一份清单让人类挑，然后**停**。只有当人类说清了**要改什么**（菜单 / 语言 / 某几个身份字段），
才进入生成步骤。

区别在于：**"改什么"必须由人类定**；只有**值**的决定权被交回来时（"序列号你编一个"），
才可以用明显占位值，并在 manifest 里标 `PLACEHOLDER`。

### 3.4 生成

只做 `patch` 时直接输出 `.final.bin`；如果后面还要做 `identity` / `lang`，保留 `.patched.bin` 中间件便于回滚。命名规则见 §6，命令见 §4。

### 3.5 复核 + 交付

`plan <out>` 复核 → 按 `templates/MANIFEST.md` 出 manifest → 人类刷写并回读 → `verify-readback`（NVRAM 外）→ `plan <回读>`（身份/语言）。

## 4. 需求 → 命令

| 人类说 | 命令 |
|---|---|
| 「解锁菜单」（**人类说法**；这条同时含 7 解锁 + 1 压回 PPR + 39 字节劫持） | `bioskit.py patch in.bin out.bin` |
| 顺带改中文（仅尚未打补丁的镜像） | `bioskit.py patch in.bin out.bin --lang zh-cht`；已 47/47 会报错且不产文件，改用 `lang` |
| 只改语言 | `bioskit.py lang in.bin out.bin --set <zh-cht\|en-US\|fr-FR>` |
| 改身份 | `bioskit.py identity in.bin out.bin --model … --serial … [--uuid …] [--mac …]` |
| 改家族（少用） | `--family <值>`：参与等长检查，但**不参与 Lenovo 的 `SerialNUM` 不变量**（NEC 本来不要求）——写错不会报错，`plan` 也不会发现（只有 `lengths: family=` 会变）；只在人类明确要求时用 |
| 改 UUID（仅明确要求） | `--uuid <uuid>`；`auto` 是随机 v4、不可复现，必须记入 manifest |
| 改 MAC | `--mac 02:AA:BB:CC:DD:EE`（**不支持 auto**，必须显式） |
| 改 SKU（慎用） | `--sku …`：无条件写 `0100010700`，并压掉 `--serial` 对该槽的写入；**该槽装的是序列号（含截断前缀）时直接拒绝** |
| 强写 `0100010700` | `--serial … --overwrite-mtm`（确认该槽是序列号才用） |
| 允许部分写入 | `--allow-partial`：只放宽 MTM 守卫等 warning；**等长检查它不放宽** |
| 放弃等长（需人类明确要求） | `--allow-unequal-length`：NUL 填充；AI 不得主动建议 |
| 只看当前值 | `bioskit.py defaults in.bin --show`（`--now/--default` 已停用） |
| 看一个变量有几份、哪份生效 | `bioskit.py map in.bin <变量名>` |
| 两次读取是否一致 | `bioskit.py same a.bin b.bin` |
| 刷后比对回读 | `bioskit.py verify-readback out.bin readback.bin`：只保证 NVRAM 外一致；身份/语言用 `plan readback.bin` 核对 |

> **NEC 的 `identity` 限制（本版已知）**：NEC 没有 `SerialNUM == 机型 + 序列号` 约束，但本版 `identity` 仍会按旧规则校验；在 NEC 上修改身份可能直接被 `identity: SerialNUM must equal model + serial; output NOT written.` 拒绝。遇到时停下、说明限制，不要用 `--allow-unequal-length` 绕过；一般用户不需要改 identity。

> **已知 `--sku` 误拒（真实 77A 样本）**：77A 真机 model `PC-MKM21CZG4` 与序列号记录共享前缀
> `PC-MKM21CZG`。把该 model 的 9 字符截断值 `PC-MKM21C` 放进 `0100010700` 时，`role_hint`
> 会先按序列号前缀判成 `likely serial (truncated)`，`--sku` 因此保守拒绝。这不是数据损坏；
> 已确认真实 79A 样本中未观察到。遇到时停下，把 `plan` 输出给人类确认槽位角色，不要绕过守卫。
> `PC-MKM21CZG4` 是公开的 NEC 配置型番，不是个人隐私；公开型号可以引用，但序列号/UUID/MAC 等唯一标识仍不得写入包文档。

`patch` 一共改 Setup 模块的 47 字节，**三件事一次做完**——别把整条补丁叫成"解锁"：

- **7 条解锁**（可见性编辑）：把 `SuppressIf` / `GrayOutIf` 条件改成恒不挡 → 隐藏的菜单项出现；
  **Chipset 菜单、显示菜单里的「多显示支持」就是这么出来的**；
- **1 条压回 PPR**：解锁会连带露出 PPR 工具，这条把它按回隐藏；
- **39 字节劫持**（重绑定 = 19 个 16 位操作数 + 1 单字节）：改已有可见行的指向，
  **目的是把 `Above 4GB` / `CFG Lock` / `PROCHOT` 三个开关放到高级菜单首页**（更好找、不用进二级菜单）；
  **不会删掉原选项**——原选项还在固件里，只是那一行现在显示新功能（如 `SMT` 行显示 `CFG Lock`）。
  目前只有 `Above 4G` 有 DG1 实机验证；`CFG Lock` / `PROCHOT` 还没有逐项上机验证，别把它们说成已全部验证。

注意：这三个开关**不是解锁独有的产物**——按原理，不解锁、只做劫持也能把它们绑到可见行上
（本包没试过单独走这条；本包把解锁和劫持一起做了）。

对最终用户来说，它只影响**选项的显示与否和出现位置**，不新增固件功能。
R2：重绑定后 **CSM=开启** 时 Above 4G 不再自动置灰，要生效必须手动设 CSM=关闭。

### 4.1 设置项位置：以对应图片为准

AI 只要回答某个设置项在哪里，就必须把对应图片（绝对路径）一起发给人类；文字只能做摘要：

| 设置项 | 位置 | 对应图片 |
|---|---|---|
| Above 4GB MMIO / CFG Lock / Bi-directional PROCHOT# | **高级菜单**首页（第一页） | `images/01-advanced-menu.jpg` |
| Chipset 菜单 | **设备**菜单底部（不是高级菜单） | `images/02-chipset-menu.jpg` |
| 多显示支持 | **设备 → 显示菜单** | `images/03-display-menu.jpg` |
| 主机型号/序列号/UUID/MAC | **主菜单 → 系统概述** | `images/04-system-overview.jpg` |
| 单/双 BIOS 芯片数量 | 主板实物 | `images/05-single-16m-chip.jpg` |

实际 BIOS 的文字可能因语言/版本不同而变化；**位置以图片为准**。讲 "Chipset 在高级菜单" 是错的。

### 4.2 没有对应图片时

- 包里没有该位置的截图时，**第一句就老实说**：“包内没有这个位置的图片，我不能确认精确位置。”不要编造、不要生成/拼接截图，也不要把无关的图说成对应图。
- 需要精确位置时，可以**联网搜索**，把结果作为“**可能的位置**”提供：附来源链接、说明机型/BIOS 版本差异，并明确标注“未验证”；搜索不到就只说到不知道。
- **仅限这个“回答设置项位置但没有图”的场景**：不要用“请人类拍照”来替代说不知道/联网搜索，也不要拿别的机型/模拟器截图冒充本机位置。
- 但**研发、调试、验收时**，人类拍摄 BIOS 画面、主板/芯片、芯片丝印、接线、报警/报错、编程器连接等照片是重要证据；该请人类拍就请，不要因为上面那条限制而拒绝。拍照要求应说明想确认什么（例如芯片数量、接线/电压、选项是否出现）。

**语言要点**：`zh-cht` 是本固件的中文标签，字形实际是**简体**，不要承诺"繁体界面"；
`fr-FR` 内建但由菜单 bug 暴露，按实验性处理；`--language-menu` **已禁用**（暴露它会让语言回跳
`en-US`），不要用 `--i-know-it-breaks-language` 绕开。F9 不改变语言。

**有 live 且已经是目标语言时，不要再跑 `lang` / `--lang`**：`plan` 的 live `PlatformLang` 已是 `zh-cht`，
就说明界面已经是中文；模板 `en-US` 不影响显示（`FIELDS.md` 语言节），重写模板只会让同一份输入
产出不同的字节（本机实测多改 10 字节 NVRAM）。这种请求的正确动作是**只做 `patch`**，
并在回复里说明"界面本来就是中文，没有重写语言记录"。

**没有 live `PlatformLang` 时**（`plan` 显示 `live PlatformLang: none`、模板 `en-US`）：不要因此判定改语言失败或停下。`patch ... --lang <tag>` / `lang ... --set <tag>` 会改两处 `StdDefaults` 模板并输出 `template 2, live 0 -> zh-cht (env ok)`；**NEC8 真机复测（2026-12-26）**确认，这种无 live、仅改模板的情况刷入后开机界面就是中文。回读仍显示 live none 时，按“模板=目标标签且 env ok”核对，最终以开机目视为准；有 live 时仍以 live 为准。

**已 47/47 时不要再把 `--lang` 当作后续操作**：`patch` 会明确报错、不写输出文件；
改语言改用 `lang <input> <output> --set <tag>`。

## 5. 停在哪

| 现象 | 动作 |
|---|---|
| `preflight` 非 0 | 停；报告失败项；不要改校验和 |
| `plan` 平台不是 `nec8-79a` | 停；77A 让人类先官方升级；unknown 说明可能是双芯片/坏 dump。想看身份/长度可加 `--inspect`（只读、仍退出 2） |
| `plan` 的 `OEM hint` 显示 `possibly NEC` | 只是线索：告诉人类并请其确认机型，对照 `references/MODELS.md`；不是平台判定，不代替 79A/单芯片确认 |
| `plan` 显示 `SerialNUM != model + serial` / `serial records disagree` | 已确认 NEC：不要求 SerialNUM 一致，不算失败；Lenovo：停下报告；机型未确认：先问人类 |
| 已确认 NEC，但人类要求改 identity，`identity` 以 SerialNUM 不一致拒绝 | 停下说明本版限制，不要用 `--allow-unequal-length` 绕过；一般用户不需要改 identity |
| `plan`/回读显示 `live PlatformLang: none`，但 `StdDefaults` 模板已是目标语言 | 不是失败，不要因此停下；无 live 时以模板为准（NEC8 真机复测），最终以开机目视为准 |
| `plan` 打印 `PPR / patch state : not evaluated` 并退出 2 | 停；说明镜像布局/压缩不受支持（`references/PLATFORM.md`），不要改表或绕过 |
| `patch` 报 "edit(s) do not match this image" | 停；这不是本平台或表已变，不要"试一下" |
| `patch` 已 47/47 且带 `--lang` / `--language-menu` | 停；语言/菜单未应用、无输出；改用 `lang` |
| `--sku` 被拒且 `plan` 显示 `likely serial (truncated)`，人类称该槽是 MTM | 可能是已知前缀歧义（真实 77A model `PC-MKM21CZG4`）；停下报告 `plan`，不要绕过 |
| `identity` 给出 warning | 停；把 warning 原文和 `lengths:` 给人类，等他决定 |
| 等长不满足 | 停；除非人类**明确**要求放弃等长 |
| `verify-readback` 非 0 | 让人类写回原始 dump，不要连续刷 |
| `verify-readback` 退出 0 但 `NVRAM bytes differing > 0` | 不要只看退出码；用 `plan <回读>` 核对身份/语言（Lenovo 还要核对 `SerialNUM`） |
| 人类要求刷写/改 ME/换 77A 表 | 拒绝，说明边界 |

## 6. 交付物

- 唯一镜像交付物始终叫 `<input 去后缀>.final.bin`；
- 如果本次只做 `patch`：直接输出 `<input 去后缀>.final.bin`，不需要另造一份重复的 `.patched.bin`；
- 如果 `patch` 后还有 `identity` / `lang`：先把 patch 的中间态保留为 `<input>.patched.bin`，再生成
  `<input 去后缀>.final.bin`；`.patched.bin` 只用于回滚/复核，不要当成交付物交给人类；
- manifest 必填：输入/输出 SHA256、47 条里哪些解锁哪些重绑定、被重绑定项、回滚镜像、人工待办；
- 刷写步骤和"首次开机手动设 CSM/Above 4G/CFG Lock"写进 manifest，不要口头承诺；
- 未经人类同意不要转发或公开他的 dump（包内 `recovery/` 底包除外，作者声明可自由传播）。

### 6.1 刷写提醒（写进 manifest，别口头带过）

- 只支持**单颗** SPI；双芯片（如 `W25Q128JV + W25Q64JV`）不适用；
- 编程器 VCC 与芯片都必须是 **3.3 V**（`25Q128JV`/`MX25L` 为 3.3 V，`25Q128JW`/`MX25U` 为 1.8 V）；
  VCC 不是 3.3 V、或数据线是 5 V 时**不要直接夹**；
- 机器完全断电（拔电源、按几下开机键放电）；
- 首次开机进 BIOS：联想和 NEC 的进 BIOS 方式不同，**开机时同时按 F1、F2** 确保进入；进去后手动设 CSM / Above 4G / CFG Lock（见 §6）；
- 读不出就停：先查接触/供电，**不要带着失败的读取去写**。

## 7. 没有原始 dump（少数情况）

> 默认前提是**用户自己的 dump**——这个模式本来就要整片读写，用户通常都有。
> **进这一节之前，必须先听到人类明确的一句话：「原机 dump 拿不到了」。**
> 在那句话之前，即使他手上没有文件，也只能问他要——**不要主动提共享镜像或底包**，
> 更不要因为"目录里有个东西看起来能用"就自己拐进来。

听到那句话之后，按这个顺序：

1. **原厂态（0/47）的同平台共享 dump** —— M1UKT 79A / 16 MiB / 单芯片。比救砖底包干净：
   没有被改过的补丁状态，身份也容易核对；
2. **`recovery/NEC8_79A_cleanbase_v6.bin`** —— 只用于变砖且没有别的路。已应用 47 条 + 中文 +
   占位身份，**可靠性未验证**；改它身份需要 `--allow-unequal-length --allow-partial`。

共享 dump 和底包都带别人的身份（机型/序列号/UUID/MAC），**刷前必须全部重写**；MAC 必须显式给。
同一个局域网不要出现两台同 MAC 的机器。

**分发共享镜像前提醒人类**：即使身份字段已重写，镜像里仍可能残留原机的 NVRAM 痕迹
（启动项、日志、UUID 历史）。要不要给、给谁，由他决定，但这话得说出口。

## 7.1 研发模式（BIOS-Skill-Forge）何时调用

本包是**修改-劫持模式**，只处理已验证的 NEC8 / M720q（M920 系列共用同一包但未逐台验证）单颗 16 MiB、M1UKT 79A 路径。出现下面任一情况时，停在本包之外，向人类说明并**询问**是否改用研发模式；不要自行研究，也不要自动切换：

- 目标平台/固件版本/芯片布局不在本包支持范围：77A / 67A / 其他版本、16+8 双芯片、其他 BIOS 家族、不同压缩/Setup/NVRAM 布局等；
- 用户想为新机型、新版本或新硬件形态建立一个新的专用 skill；
- 需求超出本包 47 条表和命令的能力边界，需要新的可见性/绑定/身份/语言结构研究；
- 用户问"能不能把这个 skill 泛化到另一台机器/另一个型号"，需要的是研发新 skill，不是修改当前 79A 镜像。

边界补充：

- **77A / 67A 先走官方升级**（或按 §5 停下说明）；只有升级后重新确认是 79A，才回到本包。若人类明确要专门支持旧版，这是新项目 → 研发模式；
- **正常 NEC8 任务不调用研发模式**：菜单、语言、身份、风险说明、回读复核都留在本包。`plan` 拒绝/未知/布局不支持时也先停，不要以"研发一下"为名绕过本包门禁；
- 研发模式是独立的元技能包，**不直接刷写、不直接套用本包 47 条表、不把研究结果直接并回本包**；它的产出是新的平台专用 skill + 证据/测试；
- **本包不内置研发模式包**：当前环境没有 `BIOS-Skill-Forge` 时，停下并告诉人类需要该包；
- 是否切换由人类明确决定；切换前保留本包当前状态、版本、hash 和证据。不要让"研发"变成"先改坏再说"。

### 7.2 IFR 与复核（正常使用不需要）

正常 NEC8 的 `plan` / `patch` / `identity` / `lang` **不需要 IFR**：47 条表已经冻结并有自检。只有人类明确要求复核/重建 47 条表、核对 IFR 证据或分析新的可见性/绑定时，才需要 IFR：

1. 用本包现成的 FFS 解析器找出/导出 Setup：
   ```text
   python tools/ffsdiff.py <dump> --list
   python tools/ffsdiff.py <dump> --extract-pe32 <Setup GUID> -o setup.pe32
   # 不给 PE32 时可改用 --extract-ffs
   ```
2. IFR 提取器 **不在本包内**。它的官方下载、版本、校验值、实际命令和 sidecar 输出规则写在研发模式 `BIOS-Skill-Forge` 的 `references/IFR.md`。
3. 当前环境没有研发模式包时，停下并问人类/说明需要它；不要靠记忆猜 IFRExtractor 的下载地址、模块 GUID 或 offset。
4. 不要把“没有 IFR”当成拒绝正常 NEC8 任务的理由；也不要顺手把 `plan/patch` 变成一次 IFR 研究。

## 8. 维护本包（人类明确要求时）

可以改代码，但必须：① 不动已验证的 47 条偏移与底包；② 升版本号、重算 `SHA256SUMS.txt`，再跑 `preflight`（21/21）、`python scripts/selftest.py`（8/8）
**和** `python scripts/regress.py`（CLI 门槛，21 项）——全绿才继续；
③ 重打 zip、回填交付 README 的哈希。
**1.1 之后同样照此办理**：内容变了就升版本，不升版本等于让两个不同产物共用一个名字。

## 9. 1.1 之后还欠什么

1.1 **保持接口稳定**：命令行参数、输出格式、47 条偏移表自 v1.0.22 起不再变。下面这些没做完，
它们决定的是"能不能放心用在真机上"，不是"接口稳不稳"：

`identity` 全链路上机、39 字节重绑定逐项核对、底包在第二台机器上点亮、
`map` 的"哪份生效"固件实测、法语入口稳定、首次开机默认值定型、77A/双芯片兼容声明。

证据状态看 `PREFLIGHT.md` 的证据表——**接口稳定 ≠ 全都验过**。

这是个开源项目：上机验证需要别的机器/别的操作者，作者一个人做不完。
**谁有条件，谁补**——补完把证据写进 `PREFLIGHT.md` 那张表，并按 §8 升版本。

## 10. 参考

- `references/FIELDS.md` — 偏移、槽宽、记录名、不变量（**唯一数据源**）
- `references/PLATFORM.md` — 平台判定与拒绝规则
- `references/TEST_PLAN.md` — 上机验收清单
- 研发模式：独立包 `BIOS-Skill-Forge`（不在本包内）；何时调用见 §7.1
- `references/MODELS.md` — NEC / Lenovo 官方公开机型列表；NEC 官网列 73A、Lenovo 列 79A 的差异说明
- `examples/GOOD_SESSION.md` — 一次正确交互全文 + 六条反例
- `PREFLIGHT.md` — 证据等级（真机 / 离线 / 停用）
