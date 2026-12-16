# BIOS Skill Forge v0.2.2b（研发模式）

> 一个写给 AI 的“造 BIOS 修改 skill 的元技能”。
> 作者：@Steel_Cry；AI 整理/维护：DeepSeek V4.1-Flash-1214。
> **参考性质**：整个 Forge 是研发参考，不是唯一方法、强制流程或成功保证；除硬边界外，方法/文档/starter 可按目标调整。最终以目标机自己的镜像、IFR、官方资料和真机测试为准。
> **它不是 BIOS 修改工具，不刷机、不改现有 NEC8 skill 的 47 条表。**
> 它把 NEC8 从实机试验到 AI 可读 skill 的研发过程，整理成可迁移的方法、证据规则、协作流程和可选 starters。
> **本包就是 NEC8 skill 所说的“研发模式”。** 普通 NEC8 的修改-劫持任务不调用本包；调用条件见 NEC8 skill 的 §7.1。

## 它解决什么

`NEC8-BIOS-Skill` 是一个很窄的平台专用 skill。它能被复用的不是“具体改哪 47 个字节”，而是：

- 怎样从 stock / known-good 镜像和 IFR 出发研究一个 BIOS；
- 怎样区分平台栈、板级栈、安全/校验和 UEFI 菜单/身份层；
- 怎样处理 AMD/Intel/OEM 平台、厂商更新包、供体和 CPU 支持类目标；
- 怎样区分可见性编辑、语义重绑定、身份/语言/默认值修改；
- 怎样把代码/IFR/离线/真机证据分开；
- 怎样让另一个新 AI 正确使用，而不是只让原作者自己会用；
- 怎样用独立审计、交接包、版本和自检避免文档漂移与记忆错误。

本包把上述内容做成一套“新平台 skill 研发流程”。它不会把 NEC8 的偏移表变成通用补丁。

## 可靠性与适用性

- 完整成功案例主要来自 `NEC8-BIOS-Skill` 的 NEC8/M720q 79A 案例；HP 285 G3/G8 案例只完成离线 L1/L2 研究，没有可刷写或启动验证结果。
- 对 `NEC8-BIOS-Skill` 可直接处理的菜单、语言、身份、默认值等 L3 任务，本包的大部分内容不适用；不要用本包替代 `NEC8-BIOS-Skill`。
- 调用前提（必须全部满足）：目标已经明确超出且完全不在 `NEC8-BIOS-Skill` 的已验证范围内；人类已明确同意进入研发模式；镜像来源、恢复路径、硬件测试条件明确。缺一不可。
- 它可能以“需要更多证据 / 不可行 / 无法安全验证”结束；不保证产出可刷镜像，也不保证不砖。
- 它不能替代目标镜像、官方文档、真机验证或独立审计；没有目标机测试或独立审计时，结论只能算研究级，不能称为“可用”。

## 先读什么

1. `SKILL.md` —— AI 的操作规则、硬边界和停点；
2. `references/RND_PROCESS.md` —— 头两个研发会话 + 后续 Try 的真实过程；
3. `references/METHOD.md` —— 新平台从 target 到 skill 的步骤；
4. `references/IFR.md` —— **IFR 从哪里来**（Setup 模块 → PE32/FFS → ifrextractor → IFR 文本；含官方下载链接/校验值/实际 sidecar 输出）；
5. `references/PLATFORM_STACKS.md` —— 平台栈/板级栈/安全层；CPU 支持不是菜单解锁；
6. `references/VENDOR_UPDATES.md` —— 厂商更新包/BIOS 镜像的提取和判断；
7. `references/DONOR_RESEARCH.md` —— 供体选择与跨层移植；
8. `references/EVIDENCE.md` —— 证据分级和 claim 规则；
9. `references/COLLABORATION.md` —— 人类/AI/审计/子智能体的合作；
10. `references/NEC8_CASE.md` / `references/HP_285_CASE.md` —— NEC8 与 HP AMD/OEM 案例（只学方法/过程，不抄数据）；
11. 可选：`starters/` —— 可选脚手架，不是必填表单；见 `starters/README.md`。

## 怎么用

1. 让 AI 按 `SKILL.md` 读完上面的文件；
2. 可以用 `starters/TARGET.md` 做 intake 起点，但不用它也行；关键目标/来源/恢复/验证条件必须有人类或 AI 明确回答；
3. 先按 `PLATFORM_STACKS.md` 判断 L0/L1/L2/L3；厂商更新包按 `VENDOR_UPDATES.md` 提取，不要假设 Intel descriptor 或一步解出最终镜像；
4. 用 `references/IFR.md` 从 Setup 的 PE32/FFS 得到 IFR 文本（或确认人类已有 IFR）；
5. 按 `references/METHOD.md` 的循环推进，每一步产出证据/文件；L1/L2 走 `DONOR_RESEARCH.md`；
6. 用 `references/EVIDENCE.md` 写 claim，不要把“IFR 看了一眼”写成“真机验证”；
7. 新平台的 skill 不是复制 NEC8：复制结构，重新做表、字段和证据；
8. 发布前用新 AI/子智能体做用户测试，并让独立会话审计；
9. 最终 skill 可参考 `starters/` 里的 `SKILL.md`、`CLAIMS`、`PREFLIGHT`、`MANIFEST` 等骨架；starter 可自由增删/改名合并，不必每个都产出。

## 内容范围

- 文档 + 可选 starters；
- 不包含 BIOS 镜像、真实用户身份、第三方 dump、可执行补丁脚本或通用修改引擎；
- 不要求现有 `NEC8-BIOS-Skill` 作为运行依赖：它只是本包方法的一个已完成案例；
- 新平台需要自己的代码、表、测试和证据，必要时另开版本/仓库。

## 交付一个新平台 skill 的底线

- 目标机型、BIOS 版本、CPU/平台类型、芯片数量/容量、恢复路径、硬件测试条件明确；
- 输入证据层级明确；不把“没有用户自己的 dump”直接当成所有研究都不行；
- 不用 Intel descriptor/ME 判断所有平台；平台栈/板级栈/安全层已分类；
- 候选改动有旧字节/新字节、证据等级、边界；
- 失败不落盘、能拒绝不支持平台/结构/身份；
- 身份/语言/Patch 不变量有测试；
- 不把未验证说成已验证；
- 不包含真实身份或第三方私有数据；
- 有独立审计、任何新 AI 用户都能正确拒绝/询问/继续的检查；
- `VERSION`、`SHA256SUMS`、`PREFLIGHT`、`CLAIMS` 齐备。

## 版本与来源

- 版本：`v0.2.2b`（2026-12-16）
- 来源：作者 `default-workspace` 第一研发会话、`NEC8-BIOS-Audit` 第二审计会话、后续 Try1–Try3 的修复/测试历史，以及 `NEC8-BIOS-END2` 的 HP AMD/OEM 案例；
- 当前 NEC8 skill 的最终版本为 v1.2.0b（不在本包内）；案例只提取方法，不复制数据；
- 本包由 DeepSeek V4.1-Flash-1214 整理。

## 许可

本包原创文档与脚本采用 CC BY-NC-SA 4.0 许可（见包内 `LICENSE`）。

