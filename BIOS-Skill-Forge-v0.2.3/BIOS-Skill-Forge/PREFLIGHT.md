# BIOS Skill Forge — Preflight

> 本包没有可执行 BIOS 工具，因此这里是“读包/接项目”的人工自检，不是代码 preflight。

## 0. 先判断是否该使用本包（门禁）

- [ ] 目标已经明确超出且完全不在 `NEC8-BIOS-Skill` 的已验证范围内；
- [ ] 人类已明确同意进入研发模式。

任一不满足：不要继续本包的读包/接项目流程。任务属于 `NEC8-BIOS-Skill` 时交给它处理；不属于但人类尚未同意研发时，停下说明“这是新平台/新结构，需要先征得同意研发新 skill”。

## 读包

- [ ] 已读 `SKILL.md`；
- [ ] 已读 `references/RND_PROCESS.md`；
- [ ] 已读 `references/METHOD.md`；
- [ ] 已读 `references/PLATFORM_STACKS.md`；
- [ ] 已读 `references/VENDOR_UPDATES.md`；
- [ ] 已读 `references/DONOR_RESEARCH.md`；
- [ ] 已读 `references/EVIDENCE.md`；
- [ ] 已读 `references/COLLABORATION.md`；
- [ ] 已知本包**不是** BIOS 修改工具，**不**刷写、**不**改 NEC8 的表；
- [ ] 已知 `references/NEC8_CASE.md` 只用于学习，复现新平台不能抄表；
- [ ] 已知每个新平台必须重新取证、重新测试。
- [ ] 已知本包整体是参考方法，不是强制流程/标准保证；硬边界和证据要求除外。

## 接项目

- [ ] 如果用 `starters/TARGET.md`，关键目标/来源/恢复问题已回答；不用 starter 也可以，但不能缺少这些事实；
- [ ] 目标机型/BIOS 版本/芯片数量/容量明确；
- [ ] 完整镜像来源已分类（用户自己的 dump / 厂商完整镜像 / 程序员写入的已知镜像），并记录是否整片、来源/hash/回读证明；官方 ROM/参考镜像/IFR 状态明确；
- [ ] 已知“没有用户自己的 dump”不是只读研究的自动停止条件；改身份/NVRAM/可刷写候选另按证据分级处理；
- [ ] 平台/改动层级（L0/L1/L2/L3）、CPU/平台包、板级/安全/供体状态已初步判断；
- [ ] 已知道 IFR 从哪里来（Setup PE32/FFS 的提取/转换方式，或人类已有 IFR）；没有就按 `references/IFR.md` 处理，不能猜 offset；
- [ ] 有恢复路径；
- [ ] 有真机测试条件（或明确只做研究）；
- [ ] 已知哪些操作是硬限制/需要人类授权；
- [ ] 已知不会把真实身份/第三方 dump 数据带入发布物。

## 失败即停

- 包/文档之间矛盾：先建立单一事实来源；
- 目标不明确：先问，不猜；
- 没有恢复路径：不产出可刷写镜像；
- 没有硬件测试：不要称“可用”；
- 需要突破硬限制：按新版本/新功能处理，不在对话里特批。

## 包完整性

- [ ] `VERSION`、`SHA256SUMS.txt` 存在；
- [ ] `starters/` 下的可选脚手架存在（不需要逐个使用/产出）；
- [ ] 包内没有 BIOS 镜像、真实身份、第三方 dump 或授权数据。
