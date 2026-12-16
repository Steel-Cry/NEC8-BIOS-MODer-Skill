---
name: bios-skill-forge
description: Research and build a new platform-specific BIOS modification skill from full SPI dumps, IFR evidence, known-good reference mods and hardware validation. This is the "research mode" (研发模式) companion to NEC8-BIOS-Skill. A reference methodology distilled from NEC8 and later AMD/OEM cases: it does not patch or flash a live machine and does not provide a universal BIOS patch engine. It covers platform-stack/board-stack/security analysis for CPU and platform changes as well as menu/identity work. Use only when the task is clearly and completely outside the validated scope of NEC8-BIOS-Skill and the human explicitly agrees to research mode for a new platform/version/hardware form; do not use it for ordinary NEC8/M720q menu, language, identity, or NVRAM work.
---

# BIOS Skill Forge — 研发模式（研发新平台 BIOS 修改 skill 的元技能）

> 作者：@Steel_Cry；AI 整理/维护：DeepSeek V4.1-Flash-1214。
> 这个包**不是** BIOS 修改工具。它不生成镜像、不刷写、不解锁某个具体菜单。
> 它教 AI 怎样把“一个新平台上的 BIOS 修改项目”研究成一个**专用、可验证、可交给 AI 使用**的 skill 包。
> 当前 `NEC8-BIOS-Skill` 的 47 条表、底包和工具代码不是本包的内容，也不能被复制到别的平台。
> **本包就是 NEC8 skill 所说的“研发模式”。** 普通 NEC8 修改-劫持任务不调用它；调用条件是：目标超出 NEC8 已验证的 79A 单芯片范围，或要做新平台/新版本/新结构 skill，且人类明确同意切换（NEC8 skill §7.1）。
> **参考性质**：整个 Forge 是“研发参考”，不是唯一方法、不是标准流程、不保证成功。除“不刷写、不伪造、按证据/恢复条件停”等硬边界外，方法、顺序、文档和 starter 都可以按目标裁剪；最终以目标自己的镜像、IFR、官方资料和真机测试为准。
> **IFR 不是从网上下载的现成文件**：它是从 BIOS 的 Setup/HII 模块提取并转换出来的文本，获取方法见 `references/IFR.md`，不要因为“没有现成 IFR”就猜 offset。

## 可靠性、适用性与失败模式（先读）

- 本包是研发方法，不是通用 BIOS 修改流程，也不是结果保证。完整成功案例主要来自 `NEC8-BIOS-Skill` 的 NEC8/M720q 79A 案例；HP 285 G3/G8 案例只完成离线 L1/L2 研究，没有可刷写或启动验证结果。对跨平台 CPU 支持类目标，没有“用了就能成功”的可靠性证明。
- 对本应由 `NEC8-BIOS-Skill` 直接处理的菜单、语言、身份、默认值等 L3 任务，本包的大部分内容不适用；不要用本包替代 `NEC8-BIOS-Skill`。
- 调用前提（必须全部满足）：目标已经**明确超出且完全不在** `NEC8-BIOS-Skill` 的已验证范围内（不是“可能超出”，也不是“先拿 Forge 试试”）；人类已**明确同意**进入研发模式；镜像来源、恢复路径、硬件测试条件明确。缺一不可。
- 本包可能以“需要更多证据 / 不可行 / 无法安全验证”结束。这是设计结果；不保证产出可刷镜像，也不保证不砖。
- 它不能替代目标镜像、官方文档、真机验证或独立审计；不能把本包的方法当作某个具体修改安全、兼容或必然成功的证据。
- 没有目标机测试或独立审计时，结论只能标记为研究级，不能称为“可用”。

## 0. 什么时候使用

- 现有 `NEC8-BIOS-Skill`（修改-劫持模式）遇到目标/版本/芯片/布局超出范围，或人类要求为新平台/新版本做新 skill；
- 用户要把现有 `NEC8-BIOS-Skill` 的**方法**迁移到另一个机型/BIOS 家族；
- 用户要为一个新目标从 dump、官方 ROM、IFR、已知可用的修改镜像开始做研究；
- 用户要把一个一次性的 BIOS 修改项目整理成 AI 可读、可复核、可复现的 skill 包。

不适用：用户只想对 NEC8 / M720q 等已有平台做一次具体修改。那种情况直接用 `NEC8-BIOS-Skill`；不要拿本包当通用修改器。

## 1. 最先做：确认目标、约束和验收

收到任务后，先向人类问清以下信息；**信息不全就不要进入“改表/写工具/发成品”**：

1. 目标机型、主板/BIOS 家族、当前 BIOS 版本、CPU/平台类型（Intel/AMD/其他/OEM）；
2. 物理芯片数量与容量（单颗还是多颗、每颗容量）和 flash 布局；
3. 已知良好完整镜像的来源：用户自己的 dump / 厂商完整镜像 / 程序员写入过的已知镜像？各自是否整片、是否有回读/来源证明；
4. 官方更新包/BIOS 包及其内层结构、是否已提取、提取到哪一层；是否有已知可用的修改镜像、IFR 文本/二进制；
5. 编程器、电压、读取和回写条件；是否能提供回读文件；
6. 本机能否做真实硬件验证；变砖后是否有恢复路径；
7. 用户希望改哪些功能（菜单/身份/语言/CPU 支持/平台移植等）、哪些明确不做；目标是否可接受“只做研究，不做镜像”；
8. 是否有隐私/对外发布的限制（第三方 dump、序列号、UUID、MAC、账号、日志等）。

可选起点：`starters/TARGET.md`。不用这张表也可以；但上面这些问题至少要有人类/AI 明确回答。

**先问，不要先读用户的工作区，更不要自己去找一个“看起来很像”的 dump。**

## 2. 硬边界

1. **本包不直接修改/刷写任何 BIOS 镜像。** 只做研究、证据、设计和产出新 skill 包。
2. **一个目标，一套证据。** NEC8 的偏移表、补丁数、地址、身份长度、机型支持、语言和硬件结论都不能直接套到新目标上。
3. **不交付未验证的“通用补丁引擎”。** 本包的目标不是做一个能猜所有 BIOS 的工具，而是让 AI 学会每个平台都要重新取证。
4. **不凭单个样本下结论。** 不从一个文件、一次刷机、一个字符串或一个 AI 的回忆推导通用规则。
5. **不碰硬件。** 编程器、电压、刷写、回读和恢复永远由人类做；AI 不能声称已经“刷过”或“测试过”。
6. **不伪造证据。** 没有实测就写“未验证”；没有图就写“无图”；没有 IFR 就写“未解析”；不能用别的机型截图/数据冒充。
7. **不把真实身份和第三方 dump 带进发布包。** 序列号、UUID、MAC、OA3、SSID、账号、日志等唯一/私密数据不得进入包文档；需要示例时用明显占位值。
8. **不因为“双方都觉得必要”就绕过硬边界。** 需要突破边界时，按新功能/新版本处理：改设计、补测试、升版本、重新审计。
9. **不把 Intel 的 descriptor/ME/GbE 当作所有平台的通用完整性判据。** 明确目标 CPU/厂商/平台；AMD/OEM 可能没有 Intel descriptor，却仍是完整镜像。
10. **不绕过安全/校验机制。** Boot Guard、Sure Start、Secure Boot、AMD PSP/PSB、OEM 签名等先列入调查；没有证据时写“未知”，不要把 IFR 看不到当成不存在。
11. **输入证据分级。** 只读研究可以使用来源明确、结构可核验的完整镜像（用户 dump、厂商完整镜像、程序员写入的已知镜像）；可刷写候选必须有可恢复的已知良好基线；改身份/NVRAM 等机器专属数据才需要目标机自己的完整 dump。

## 3. 先读这些

在写任何新文件、给任何结论之前，按顺序读：

1. `references/RND_PROCESS.md` —— 头两个会话和后续 Try 的研发史、失败与转折；
2. `references/METHOD.md` —— 从目标到新 skill 的研发流程；
3. `references/IFR.md` —— **IFR 从哪里来**：找到 Setup 模块、导出 PE32/FFS、用 IFRExtractor 转文本、对照 stock/modified；
4. `references/PLATFORM_STACKS.md` —— 平台栈/板级栈/安全层；CPU 支持不是菜单解锁；
5. `references/VENDOR_UPDATES.md` —— 厂商更新包/BIOS 镜像如何提取/判断；
6. `references/DONOR_RESEARCH.md` —— 供体选择与跨层移植；
7. `references/EVIDENCE.md` —— 证据分级、claim 写法、反例；
8. `references/COLLABORATION.md` —— 人类/AI/审计/子智能体的分工、交接和上下文管理；
9. `references/NEC8_CASE.md` —— NEC8 案例的技术细节（**只学习，不抄数据**）；
10. `references/HP_285_CASE.md` —— HP AMD/OEM 案例（**不保证成功，只学过程**）；
11. `references/GLOSSARY.md` —— 术语；
12. 可选：`starters/` —— 可选脚手架，不是必填表单；见 `starters/README.md`。不需要每个文件都读或产出。

## 4. 研发循环（不能压成一条命令）

每一轮都遵循：**假设 → 最便宜的验证 → 记录证据 → 修改 claim → 再决定下一步**。

1. **目标与可行性**
   - 先判断改动层级：L3（菜单/身份/语言/设置）、L1/L2（平台栈/板级栈）、L0（安全/校验）。CPU/平台支持属于 L1/L2，不是 L3 的“47 条表”问题；
   - 目标、不做清单、恢复路径、硬件验证条件是否具备；
   - 没有恢复路径时，不产出可刷写镜像；最多做只读研究。
2. **地面真相**
   - 按证据分级收集完整镜像：只读研究可一份来源明确、结构可核验的完整镜像；可刷写候选需要可恢复的已知良好基线；用户/程序员读取的镜像建议两次一致，改身份/NVRAM 需要目标机的完整 dump；
   - 官方 ROM/更新包/已知可用的修改镜像/原始 IFR；厂商更新包按 `VENDOR_UPDATES.md` 记录提取层，不要把内层安装器当 BIOS；
   - 记录文件长度、hash、读取次数、读回方式、版本串；不要用 Intel descriptor 作为所有平台的完整性判据；
   - 不覆盖原 dump，不把第三方身份带进发布物；
   - **没有现成 IFR 时，按 `references/IFR.md` 从 Setup PE32/FFS 提取**：不要在缺 IFR 的情况下直接猜 offset，也不要把“IFR 看不到”当成“选项不存在”。
3. **固件地图**
   - 按平台类型取图：Intel（descriptor/ME/GbE/BIOS）、AMD（PSP/AGESA/SMU/APCB/微码/FCH）、OEM（更新包/EC/ACPI/签名）；
   - 芯片/region 布局和平台栈/板级栈边界（见 `PLATFORM_STACKS.md`）；
   - FFS/压缩/卷、Setup PE32、NVRAM 存储区、DMI 记录、语言变量、Setup 默认值；
   - 对比 stock 和已知可用的修改镜像，找出真实差异，而不是猜。
4. **候选修改**
   - 先分清 L0 安全/校验、L1 平台栈、L2 板级栈、L3 可见性/绑定/身份/语言/默认值；平台栈/板级栈改动按 `DONOR_RESEARCH.md` 先做模块边界和供体分析；
   - 先分清**可见性编辑**、**语义/绑定编辑（重绑定/劫持）**、**身份/语言/默认值编辑**；
   - 每条候选都记录：类型、偏移、宽度、旧值、新值、依据、风险、是否真机验证；
   - 一次只验证一组变量；不要把“解锁”“重绑定”“改身份”混成一句“优化菜单”。
5. **原型与工具（如需要）**
   - 只做目标专用的最小工具；
   - 对每个旧字节断言；失败就停、不落盘；保留 NVRAM（除非该次任务明确要改）；
   - 重新压缩/重建后必须有结构和差异校验；输出路径不能等于输入路径；
   - 任何“看起来能通用”的工具都先当作未验证。
6. **证据**
   - 离线验证、代码证据、真机验证必须分开写；
   - 真机至少覆盖：启动、菜单出现、设置保存、冷启动/F9、回读、失败回滚；
   - 需要实测“首次开机默认值”时，不能只看当次 Setup 值；没有测试就明确写“未验证/已停用”。
7. **AI 可用性**
   - 用**新上下文**的 AI/子智能体做用户测试，而不只是作者自己复述；
   - 记录它误读、误用、跳步骤、编造的地方，再改 skill/文档/starters；
   - 提供 `GOOD_SESSION` 或等价的行为样例，并确认它是 AI 实际会照做的行为。
8. **独立审计与发布**
   - 作者和审计者尽量是不同上下文/不同会话；用手工隔离的 handoff 文件夹传递工件，而不是靠记忆；
   - 先审平台/证据/代码，再审文档漂移和 AI 误导；
   - 发布前有版本号、SHA256、自检结果、已知边界和回滚路径。

## 5. 什么能复用，什么不能

| 可以复用的“方法” | 必须为新目标重新取证的“数据” |
|---|---|
| 先看 stock/known-good 对比，再提假设 | version string、芯片数量/容量 |
| IFR 与字节层互证 | Setup PE32 的位置、压缩方式、offset 表 |
| 可见性 vs 重绑定分开 | 旧字节/新字节、校验和、重绑定项 |
| 小步真机验证、读回、回滚 | NVRAM 布局、记录长度、语言支持 |
| 证据分级、claim、失败停 | 身份字段长度和不变式 |
| 人类做硬件、AI 做分析 | 硬件行为（F9/冷启动/默认值/CSM 关系） |
| 独立审计、naive AI 测试、handoff | 机型兼容性、恢复底包、已测硬件 |

**不要复制 NEC8 的 47 条表、地址、身份长度或“已验证”的结论。** 要复制的只是方法和文档纪律。

## 6. 产出物（新 skill 包的 DoD）

最终 skill 的核心交付物（名称/形式可以等价替换，不要求照抄 starter）：

- `SKILL.md`：AI 的操作说明和停点；
- `README.md`：人看的范围、使用方式和边界；
- `VERSION`、`SHA256SUMS.txt`；
- `references/`：平台、字段、内部机制、证据/claims、测试计划、术语；
- `PREFLIGHT.md`（或等价自检）；能自动检查的就做脚本，不能检查的写人工清单；
- 一份 `GOOD_SESSION.md` 或等价行为样例；
- 明确的 `CLAIMS`：每条主张都附证据等级、复现方式和边界；
- 没有真实身份、第三方 dump 和未授权数据；
- 没有把“未验证”写成“已验证”。

可选：`starters/` 里的 manifest、TODO、回滚、测试记录等，按项目需要采用；不需要把每个 starter 都产出一份。

## 7. 停在哪

- 目标平台/芯片数量/版本不明：停，先确认；
- 没有可恢复的读取/刷写路径：停在只读研究，不产出可刷写镜像；
- 只有厂商完整镜像/程序员基线、没有用户自己的 dump：**不要仅凭这一点停掉只读研究**；按证据分级判断来源/完整性；改身份/NVRAM/可刷写候选仍需目标机的完整镜像或确认一致的基线；
- 没有 Intel descriptor 或前几 KiB 是 0xFF：不是自动判“不完整”的理由；按平台厂商和实际结构判断；
- 目标属于 L1/L2（CPU/平台/板级）但供体、模块边界、板级栈或安全校验未明：停在离线研究，不产出可刷写镜像；
- 厂商更新包未提取到最终镜像/未确认是否完整 flash：不要拿内层安装器或 update payload 当整片镜像；
- 安全/校验模块（Boot Guard、Sure Start、Secure Boot、PSP/PSB、OEM 签名）未知或有阻止：不绕过，先调查/真机验证；
- 没有 IFR/工具：先按 `references/IFR.md` 说明需要什么工具/模块；可以请人类提供现有 IFR 或工具，不能凭空补一个位置/offset；
- 没有硬件验证、不能回读：验证级别只能停在离线，不能称“可用”；
- 关键证据互相冲突：停，列出冲突和下一项最便宜实验；
- 新目标出现 NEC8 没有的机制（新压缩、不同 FFS/NVRAM、不同身份/语言、不同芯片）：按新项目研究，不套旧表；
- 需要改 47 条表之外的结构、绕过平台门禁或升级硬边界：停下，按新功能/新版本流程处理。

## 8. 参考

- `references/RND_PROCESS.md`
- `references/METHOD.md`
- `references/PLATFORM_STACKS.md`
- `references/VENDOR_UPDATES.md`
- `references/DONOR_RESEARCH.md`
- `references/EVIDENCE.md`
- `references/COLLABORATION.md`
- `references/NEC8_CASE.md`
- `references/HP_285_CASE.md`
- `references/GLOSSARY.md`
- `starters/`（可选脚手架；见其中 README）
