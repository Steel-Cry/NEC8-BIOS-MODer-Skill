# Claims — BIOS Skill Forge

| ID | Claim | 依据 | 等级/边界 |
|---|---|---|---|
| F-001 | 本包整理自作者 `default-workspace`（第一会话）、`NEC8-BIOS-Audit`（第二会话）及后续 Try 的研发/验证历史 | 原始会话记录、交接文档、当前 `NEC8-BIOS-Skill` 版本 | E0/E1：历史整理，不是独立实验 |
| F-002 | 本包是“研发新平台专用 skill”的元技能，不是通用 BIOS 修改引擎 | 包内容/README/SKILL | 设计声明 |
| F-003 | 本包不包含可直接刷写的 BIOS 镜像、通用补丁表或真实身份数据 | 包清单 | 可核验 |
| F-004 | NEC8 的具体偏移、47 条表、身份长度、硬件结论不能直接用于别的平台 | 研发过程与当前 NEC8 skill 文档 | E1/E3 的案例边界；新平台需重新取证 |
| F-005 | 方法可用于其它 BIOS 家族 | 方法由多个研发阶段抽象而来 | 未对具体新平台验证；必须按 METHOD 重新测试 |
| F-006 | 真实硬件验证必须由人类完成 | 全部研发记录中硬件测试均为人类执行 | 作者/项目边界 |
| F-007 | 不把未验证写成已验证；证据等级见 `references/EVIDENCE.md` | 研发历史中的撤回与审计 | 包规则 |
| F-008 | “双方都认为必要”不是硬限制的授权；硬限制需要新版本/新功能流程 | 当前 NEC8 skill 的例外层级与本包安全边界 | 包规则 |
| F-009 | 本次整理没有修改 NEC8 skill 的 47 条表/底包/代码 | 本包为独立新增目录 | 可核验 |
| F-010 | “不要求人类拍照”只适用于回答设置位置但包内无图的场景；研发/调试/验收时人类拍摄 BIOS 页面、主板/芯片、接线、报警等照片是重要证据 | 作者要求、研发会话记录、`COLLABORATION`/`RND_PROCESS` | 项目边界；不是对研发拍照的限制 |
| F-011 | 本包是 NEC8 skill 的“研发模式”；普通 NEC8 修改-劫持任务不调用；只有目标超出 NEC8 79A 单芯片范围、需要新平台/新版本/新结构 skill，或人类明确要泛化时，才由 NEC8 skill §7.1 经人类同意转入 | `SKILL.md` §0、README、NEC8 skill §7.1 | 调用条件/项目边界；本包不直接刷写或改 NEC8 表 |
| F-012 | IFR 通常不是现成可下载文件；本包提供从 Setup 的 PE32/FFS 提取并转换成 IFR 文本的流程；缺 IFR 时不得猜 offset | `references/IFR.md`、`METHOD.md`、`RND_PROCESS.md`、`NEC8_CASE.md` | 流程/文档；具体模块/GUID/工具因平台而异 |
| F-013 | 2026-12-15 核对时，官方 IFRExtractor-RS 最新 release 为 v1.6.1；Windows asset `ifrextractor_1.6.1_windows.zip` 的 SHA256 为 `3a0d93ecd3a4cb092d210c499d125ffd782982311f5f8dc40a8b180b58c4ffe7`，下载后与 GitHub release API digest 一致；本包不内置该二进制 | GitHub release API + 本次下载校验 | E1/E2；版本会变化，使用前重查 release；工具许可证/再分发另议 |
| F-014 | Forge 的 `templates/` 已降级为可选 `starters/`；没有“必须按这些文件产出”的固定文档集，最终 skill 只需满足证据、边界、自检和行为样例等核心交付要求 | `SKILL.md` §6、`starters/README.md`、README | 包设计/作者要求 |
| F-015 | 整个 Forge 是研发参考，不是唯一方法/强制流程/成功保证；除安全、证据和恢复硬边界外，方法、顺序、文档和 starter 均可按目标调整 | README、`SKILL.md` 顶部说明 | 包定位/作者要求 |
| F-016 | 输入证据应分层：只读研究可用来源明确、结构可核验的完整镜像；可刷写候选需可恢复的已知良好基线；改身份/NVRAM 需要目标机的完整镜像；“用户自己的 dump”不是所有研究的唯一入口 | `SKILL.md` §1/§2/§7、`METHOD.md`、`VENDOR_UPDATES.md` | 方法规则；具体镜像完整性仍需单独验证 |
| F-017 | Intel Flash Descriptor/ME/GbE 不是所有平台的通用完整性判据；AMD/OEM 可能没有 Intel descriptor，却仍是完整镜像 | `METHOD.md`、`PLATFORM_STACKS.md`、`HP_285_CASE.md` | 来自 `NEC8-BIOS-END2` 的 HP AMD B350 案例；具体平台需自行核验 |
| F-018 | 厂商更新包到最终 BIOS 的提取路径因厂商/版本而异；`NEC8-BIOS-END2` 中 AI 的 SoftPaq→CAB→HPWINGUI 尝试没有产出最终 `.bin`/`.sig`；用户澄清最终文件来自官方下载文件 + 官方提取方法（GUI），不是 AI 中间文件；不能把 AI 的路径写成最终来源或通用命令 | `VENDOR_UPDATES.md`、`HP_285_CASE.md`、用户澄清 | E0/E1 案例记录；官方方法按 HP 285 G3 文档待补；不可外推所有 HP/其他厂商 |
| F-019 | CPU/平台支持类改动属于 L1 平台栈/L2 板级栈/L0 安全层的组合，不是 L3 菜单解锁；应做平台/板级/安全/供体边界分析，不能直接整片跨刷 | `PLATFORM_STACKS.md`、`DONOR_RESEARCH.md`、`HP_285_CASE.md` | 方法建议；HP G3 仍是只读研究，未生成可刷写镜像 |
