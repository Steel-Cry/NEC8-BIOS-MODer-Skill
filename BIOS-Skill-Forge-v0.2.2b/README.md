# BIOS Skill Forge v0.2.2b（研发模式）

> 面向 AI 的“造 BIOS 修改 skill 的元技能”。
> 作者：@Steel_Cry；AI 整理/维护：DeepSeek V4.1-Flash-1214。
> **参考性质**：整个 Forge 包是研发参考，不是唯一方法、强制流程或成功保证。除“不刷写、不伪造、按证据/恢复条件停”等硬边界外，方法、顺序、文档和 starter 均可按目标调整；最终以目标机自己的镜像、IFR、官方资料和真机测试为准。
> 基于作者最早的 `default-workspace` 研发会话、`NEC8-BIOS-Audit` 审计会话，以及后续 Try1–Try3 的修复/测试史整理。
> **不包含 BIOS 镜像、真实机器身份、第三方 dump 或可直接套用的 47 条表。**
> **本包 = 研发模式**：NEC8 skill 的普通修改-劫持流程不会自动调用本包；只有目标超出其已验证的 79A 单芯片范围、需要新平台/新版本/新结构研究，或人类明确要泛化时，才在人类同意后进入（调用条件见 NEC8 skill 的 §7.1）。

## 它是什么

`NEC8-BIOS-Skill` 是一个范围很窄、证据很具体的平台专用 skill。它的可迁移部分不是某个 offset 表，而是这套研发纪律：

- 从 stock / known-good 参照和 IFR 反推；
- 不轻信一个样本、一次刷机或一个 AI 的记忆；
- 将可见性编辑、重绑定、身份/语言/默认值分开；
- 用证据等级、claim、失败记录、真机回读、独立审计和 AI 用户测试收口。

本包把这些整理成“为新目标做专用 skill”的方法、案例、可选 starters 和协作流程。

## 它不是什么

- 不是通用 BIOS patch 引擎；
- 不生成/刷写 BIOS 镜像；
- 不修改 `NEC8-BIOS-Skill` 的 47 条表、底包或代码；
- 不保证把方法套到新平台就能成功；每个平台需要重新取证/验证。

## 适用性与可靠性

- 完整成功案例主要来自 `NEC8-BIOS-Skill` 的 NEC8/M720q 79A 案例；HP 285 G3/G8 案例只完成离线 L1/L2 研究，没有可刷写或启动验证结果。
- 对 `NEC8-BIOS-Skill` 可直接处理的菜单、语言、身份、默认值等 L3 任务，本包的大部分内容不适用；不要用本包替代 `NEC8-BIOS-Skill`。
- 只有目标已经明确超出且完全不在 `NEC8-BIOS-Skill` 的已验证范围内、且人类明确同意研发模式时才调用。调用前提、失败模式和停止条件见内层 `SKILL.md`。

## 目录

```text
BIOS-Skill-Forge/
  SKILL.md                 给 AI 的操作规则
  README.md                给负责人的说明
  PREFLIGHT.md             读包/接项目自检
  CLAIMS.md                本包自身的 claims
  VERSION
  references/
    RND_PROCESS.md         头两个会话 + 后续 Try 的研发过程
    METHOD.md              新平台立项到 skill 的方法
    IFR.md                 IFR 从 Setup 模块提取/转换的步骤 + 官方下载/校验
    PLATFORM_STACKS.md     平台栈/板级栈/安全层；CPU 支持不是菜单解锁
    VENDOR_UPDATES.md      厂商更新包/BIOS 镜像的提取和判断
    DONOR_RESEARCH.md      供体选择与跨层移植
    EVIDENCE.md            证据等级/撤回/claim
    COLLABORATION.md       人类、AI、审计、子智能体、交接
    NEC8_CASE.md           NEC8 案例技术细节（只学方法）
    HP_285_CASE.md         HP AMD/OEM 案例（只学过程）
    GLOSSARY.md            术语
  starters/                可选脚手架，不是必填表单（见 starters/README.md）
    TARGET.md ...
```

## 核心规则

1. 先确认目标、芯片、输入、恢复路径和硬件测试条件；
2. 不复制 NEC8 的地址/表/结论；
3. IFR 不是现成文件：按 `references/IFR.md` 从 Setup 模块的 PE32/FFS 提取/转换；没有 IFR/工具就停下问，不猜 offset；
4. 目标专用工具也要 fail closed、字节断言、失败不落盘、保留 NVRAM（除非明确要改）；
5. 证据分级；未验证就写未验证；
6. 人类负责硬件；AI 不刷写；
7. 作者与审计分离；用新 AI 用户测试 skill；
8. 回答“设置项在哪”但包里没图时：说不知道、可联网搜索可能位置，不编造/借图，不以“请人类拍照”替代回答；但研发/调试/验收时，人类拍 BIOS 画面、主板/芯片、接线、报警等照片是重要证据，应主动请人类提供；
9. 软限制需人类明确授权；硬限制不能由“双方都觉得必要”解除，突破要按新功能/新版本处理；
10. `starters/` 可选：可以不用任何 starter；不要为了填表而编造字段，也不要把“表填满”当成“研究完成”。
11. 不要用 Intel descriptor/ME 判断所有平台的完整性；先区分 Intel/AMD/其他/OEM，并按平台取证；
12. CPU/平台支持属于平台栈/板级栈改动，不是菜单解锁；安全/签名机制先调查，不绕过。

## 来源与边界

- 来源会话：`default-workspace`（session `d888b95c…`）、`NEC8-BIOS-Audit`（session `222df371…`）、后续 `NEC8-BIOS-Try1` / `Try2` / `Try3`、`NEC8-BIOS-END2` 中的 HP AMD/OEM 案例；
- 参考案例的最终版本：`NEC8-BIOS-Skill` v1.2.0b（不在本包内；仅作为方法来源）；
- 本包里没有真实序列号、UUID、MAC、OA3、SSID、日志或第三方 BIOS；
- 本包没有代码/脚本资产；如需工具，按 `METHOD.md` 为目标另建并测试；
- 本包是 v0.2.2b 文档，claim 等级和限制见 `CLAIMS.md` / `PREFLIGHT.md`。
- 许可证：包内 `LICENSE`（CC BY-NC-SA 4.0）。
