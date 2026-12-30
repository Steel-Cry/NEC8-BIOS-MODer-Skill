# 断言清单（每条话凭什么是真的）

> 给调用本 skill 的 AI：**文档里的每个断言都该有出处**。
> 这一页把主要断言列出来，标明它是"真机实测 / 离线可复现 / 代码可查 / 官方文档 / 尚未验证"。
> 标着 **未验证** 或 **继承未查** 的句子，不要当事实用——它是待办，不是结论。

## 证据等级

| 记号 | 意思 |
|---|---|
| **真机** | 在作者那台 NEC8/M720q（79A）上刷入或观察过；**单台**，不代表所有机器 |
| **离线** | 用随包工具或 `selftest` / `preflight` 可复现，与硬件无关 |
| **代码** | 读 `scripts/`、`tools/` 即可确认 |
| **官方** | 厂商/标准文档（链接见 `GLOSSARY.md` 末尾） |
| **未验证** | 明确没做过；文档里也写着"未验证" |
| **会话记录** | 当时的会话记录里能查到（设计过程证据）；**不等于技术事实已独立验证** |
| **继承未查** | 从旧版文档抄下来、**没回头核对过**——这类要补证据或改口 |

## 主要断言

| # | 断言 | 出处 | 等级 | 备注 |
|---|---|---|---|---|
| 1 | 只支持 M1UKT **79A**、单芯片 16 MiB；77A 拒绝 | `SKILL.md` §1、`PLATFORM.md` | **代码** + **离线** | `plan` 判 `platform`、退出 2 |
| 2 | 77A 是**旧版本**，不是另一种机型；Lenovo 可按 Lenovo 官方升级到 79A，NEC 官方当前列 73A，不能把 Lenovo 79A 升级套给 NEC | `PLATFORM.md`、`MODELS.md` | **代码**（版本串判定）+ **官方机型页** | 补丁表只在 79A 上验证；不要跨厂商套升级包 |
| 3 | M720 与 **M920 系列共用同一个 BIOS 包**（M1UKT 79A） | `PLATFORM.md` | **官方** | 联想 DS503907，版本 M1UKT79A/1.0.0.121 |
| 4 | M920 具体机型**未逐台验证** | `PLATFORM.md`、`README.md` | **未验证** | 同包 ≠ 每台 dump 等价；仍先 `plan` |
| 5 | 47 条补丁 = 7 解锁 + 1 压 PPR + 39 字节重绑定 | `FIELDS.md` §47 | **离线**（`selftest` 反向/正向回到 `fb29b5e3…`） | 字节管线可复现 |
| 6 | `patch` 只改 47 字节，NVRAM / 身份 / 语言不动 | `SKILL.md` §4、`GOOD_SESSION.md` | **离线** | 产物哈希可核对 |
| 7 | 三个开关（`Above 4GB` / `CFG Lock` / `PROCHOT`）**解锁后出现、可调**；按原理只做劫持也能调到（本包没试过） | `SHOWCASE.md` §一 | **真机**（截图）+ **代码** | 解锁不是唯一前提 |
| 8 | 这三项被**劫持**到高级菜单首页（只是换位置）；**劫持不会删原选项** | `GLOSSARY.md`、`INTERNALS.md` | **代码**（IFR 操作数）+ **真机** | 原选项仍在固件里 |
| 8b | 官方固件里同一变量（`VarOffset 0x1326`）挂两个问题：`CSM Support`（QID `0x2839`，SuppressIf 隐藏）
  + `CSM`（QID `0x29F8`，Startup 页） | `GLOSSARY.md`、`SHOWCASE.md` §一、`FIELDS.md` | **离线/代码**（IFR 文本 + 字节；会话一核对，本机未复跑） | CSM 本身未被本包改动 |
| 8c | 本包的劫持手法**来自 CSM 这个发现**：用户先提假设 → AI 在 IFR 里查到 CSM 两个问题同一 `varoffset` → 随即提出“改可见问题的 VarOffset” | 原始会话 `default-workspace/session-d888b95c…`（turn 29, step 6, seq 2479） | **会话记录** | 原话：*we can repurpose existing visible questions by changing their VarOffset (2 bytes)* |
| 9 | `Above 4G` 已用 **DG1** 实测生效 | `PREFLIGHT.md`、`FIELDS.md` | **真机**（单张显卡） | 其余重绑定目标未逐一上机 |
| 10 | 重绑定后，CSM=开启时 `Above 4G` 即使仍可改也不生效；生效必须同时满足 CSM=关闭、Above 4G=开启。原厂选项默认隐藏；暴露后不会自动禁用/关闭 | `FIELDS.md`、`SKILL.md`、用户实机观察 | **真机观察 + IFR 文本** | “原厂自动禁用/关闭”的说法已撤回 |
| 11 | 两个 PPR 相关项（`SMT`、`Lenovo DRAM PPR Tool`）普通用户用不上 | `README.md`、`GLOSSARY.md` | **官方**（PPR=Post Package Repair）+ **代码** | 一个是返修行修复工具，一个被重新隐藏 |
| 12 | `SMT` 是内存自愈/PPR 项，**不是超线程** | `GLOSSARY.md` | **官方**（专利 CN115705261A） | 超线程是另一项 |
| 13 | 中文**真机验证**；英文可恢复；法语内建但实验性 | `PREFLIGHT.md` | **真机**（中文）+ **未验证**（其他语言） | `--language-menu` 已禁用；无 live 仅模板的真机复测见 #47 |
| 14 | UUID 显式值**真机通过** | `PREFLIGHT.md` | **真机** | `12345678-1234-5678-9abc-def012345678` |
| 15 | `identity` 新代码**离线验证**，未做"改新值→刷入"的 A/B | `PREFLIGHT.md` | **离线** + **未验证**（上机） | 别当成"全链路真机验证" |
| 16 | Lenovo 机型（M720q/M920 等）的 `SerialNUM` 通常应等于机型+序列号，默认不一致拒绝；NEC 机型没有这个固件约束，但工具对所有机型做统一数据校验 | `SKILL.md` §1、`FIELDS.md`、`PLATFORM.md` | **代码 + 离线合成夹具**；**作者陈述 + 两台 NEC dump**（NEC 无此约束） | 来源识别见 #50、`consistent` 判定见 #51；例外见 #48 |
| 17 | 等长替换：比的是**旧文本字符数**，不是槽宽 | `FIELDS.md`、`GLOSSARY.md` | **代码**（`check_equal_lengths()`） | 救砖底包 `sku=9/12` 即此 |
| 18 | 救砖底包身份已规范化为 `PC-MKMNEC888`；两个 10B 副本仍是 `888888888` | `recovery/README.md`、`HANDOFF.md` | **离线**（`plan` 可看） | 槽宽差异导致，修不掉 |
| 19 | 救砖底包改身份先选等长值即可；只有用户明确要求改成长度不同的值才需要 `--allow-unequal-length`；`--allow-partial` 只在出现 warning 时按用户授权使用 | `recovery/README.md` | **代码** + **离线**（v1.3.1f：12 字符模型/序列号不带动两个 10 B 占位副本） | 放弃等长不扩大写入目标 |
| 20 | 首次开机自动写入**未实现**（测试两次均未成功，固件会覆盖） | `PREFLIGHT.md`、`SKILL.md`、`FIELDS.md` | **真机**观察 | 刷后手动设 |
| 21 | `plan` / `verify-readback` / `map` / `same` 离线可用 | `PREFLIGHT.md` | **离线** | 可随时复跑 |
| 22 | `plan` 在**布局不支持**（79A 但 Setup 读不出）时退出 2 并打印 `not evaluated`（v1.0.4 起）；**非 79A** 也必须退出 2（v1.0.20 修回） | `PLATFORM.md`、`scripts/regress.py` | **代码 + 随包回归（两类路径都测）** | 旧版会退 0，别混 |
| 23 | 不支持 EFI 标准压缩 `ctype=1` | `PLATFORM.md` | **代码**（`ffsdiff` 抛 `UnsupportedSection`） | 遇到时 `plan` 报 not evaluated |
| 24 | 创造模式**已放弃**；`recovery/` 是它唯一产物+人工修复 | `PREFLIGHT.md`、`GLOSSARY.md` | **作者陈述** | 只成功过一例 |
| 25 | `recovery/` 救砖底包人工修复后**可点亮**；只在一台机器上测试过，稳定性**未验证**，仅最后手段 | `README.md`、`recovery/README.md` | **作者实测（单台）** | 不保证其他机器可启动 |
| 26 | 包除 `recovery/` 外**不含用户/机器唯一标识或私密 NVRAM**；公开型号可引用（如 `PC-MKM21CZG4`） | `README.md`、`references/MODELS.md` | **代码/清单** | 发布前检查序列号/UUID/MAC/OA3/SSID；公开机型族/配置型番不算私密数据 |
| 27 | `preflight` 21 项 / `selftest` 8 项 / `regress` 36 项 | `PREFLIGHT.md` | **离线**（可复跑） | 只证"包、管线、CLI 门槛没变"；坏 Setup 夹具走“Setup 找不到”分支，`UnsupportedSection`（如 ctype=1）分支未单独覆盖；截断序列号、SerialNUM 来源/例外、真正混合字段、显式 overwrite-mtm、写完失去来源拒绝、73A 诊断、47/47 `--language-menu`（含 bypass）、`--sku X --serial X` 同步例外已覆盖 |
| 28 | 行为验收：3 模型 × 5 需求全过 | `TEST_RESULTS.md` | **离线**（记录在 `试用记录_V11`） | 比哈希，不看自述 |
| 29 | "M920q 同 79A" 最早出现于 v0.9.0（V30 README） | `HANDOFF.md` v1.0.12 | **历史** | 当时**未查证**；v1.0.12 才补官方来源 |
| 30 | 47 条偏移**真机只验了少数项**（菜单、PPR、Above 4G、UUID、中文） | `PREFLIGHT.md` 证据表 | **真机**（少数）+ **未验证**（多数） | 别外推 |
| 31 | `verify-readback` 只保证 NVRAM 之外一致；身份/语言在 NVRAM 内，刷后还要 `plan <回读>` 核对 | `SKILL.md` §2/§3.5、`bioskit.py` | **代码 + 离线** | 不能把它当成整片逐字节比对 |
| 32 | `--sku` 守卫拒绝“当前槽等于序列号或其截断前缀”的不同值写入；`--sku X --serial X` 允许同步更新 SKU 与 SerialNUM | `kitlib.py`、`scripts/regress.py` | **代码 + 离线**（36 项含夹具） | 精确匹配、截断前缀和同步例外都覆盖；`plan` 已显示 `unverified` 时仍应停下 |
| 33 | 已 47/47 的镜像带 `--lang` / `--language-menu` 时必须非 0 退出、不写输出；语言改用 `lang`；`--language-menu` 带/不带 `--i-know-it-breaks-language` 都拒绝 | `bioskit.py`、`scripts/regress.py` | **代码 + 离线**（36 项含夹具） | 不自动协调语言；维持二次 `patch` 不产文件的契约 |
| 34 | 输出路径与输入路径通过 `samefile` / `normcase(realpath(abspath))` 比较；Windows 大小写别名、硬链接、符号链接均拒绝 | `bioskit.py`、`tools/lang.py` | **代码 + 离线**（手工验证） | 所有写入命令共用；输出不存在时走 fallback |
| 35 | `role_hint` 的截断前缀优先级可能保守误拒 `--sku`：真实 77A model `PC-MKM21CZG4` 与序列号记录共享前缀；合成 9 字符截断 `PC-MKM21C` 被报 `likely serial (truncated)` | `SKILL.md` §4/§5、`FIELDS.md` SKU | **代码 + 离线**（合成） | 真实 79A 样本未观察到；`PC-MKM21CZG4` 是公开型号，按数据政策可引用；遇到时停下报告，不改守卫 |
| 36 | 官方机型列表：Lenovo DS503907 列 M1UKT79A 机型；NEC 2019 C-4 e-manual 列 Mate/Mate J 型名；NEC 官网 BIOS 页当前列 M1UKT73A 而非 79A | `references/MODELS.md` | **官方**（2026-12-14 页面截图核对） | 只用于识别同平台硬件；仍以 `plan` 和实际 dump 为准 |
| 37 | 共用官方 BIOS 升级工具/包 ≠ 同一主板：存在**单颗 16 MiB SPI** 与 **16 MiB + 8 MiB 双芯片**版本；本项目只用编程器整片读写单颗 16 MiB，`plan` 不能检测实物芯片数 | `SKILL.md` §1、`PLATFORM.md`、`README.md` | **作者陈述 / 项目边界** | 刷前由用户确认单芯片；不能把双芯片机器的 16 MiB 半片读取当作完整 dump |
| 38 | 用户一旦表示要用本 skill，AI 的**第一条回复**就要求确认机器型号/BIOS 版本和芯片数量，并提供 `images/05-single-16m-chip.jpg`（单芯片机型示例；另一个焊盘为空） | `SKILL.md` §0/§1、`PLATFORM.md`、`SHOWCASE.md` | **作者要求 / 项目边界** | 16+8 双芯片对应位置两颗都装芯片；`plan` 不能替代实物确认 |
| 39 | 设置项位置以对应真机截图为准；Chipset 在**设备菜单底部**，多显示支持在设备→显示菜单，三开关在高级菜单首页，身份在主菜单→系统概述；AI 回答位置时必须随附对应图片 | `SKILL.md` §4.1、`SHOWCASE.md`、`images/` | **真机截图** | 文字随 BIOS 语言/版本可能变；不能只凭文字描述位置 |
| 40 | 回答设置位置但包内无对应截图时，AI 必须直说不知道精确位置；可联网搜索并标注“可能位置/未验证”，不得编造/借用图片 | `SKILL.md` §4.2、`SHOWCASE.md` | **作者要求 / 项目边界** | 只保留“不知道/可搜索/不编图”的规则 |
| 41 | AI 可自主做只读检查、读文档、联网查资料、列方案和风险；放宽开关只在用户明确要求后使用，AI 不得在用户未提出时推荐或默认使用；用户已要求改身份并确认值后，AI 可说明 SerialNUM 例外的范围和后果；正常任务不得改代码、47 条表或校验和绕过检查；不得伪造证据或图片 | `SKILL.md` §1.1、包内 README 安全边界 | **作者要求 / 项目边界** | 改代码按 §8 维护流程；不用“特批”绕门禁 |
| 42 | 研发模式（`BIOS-Skill-Forge`）只在目标超出 NEC8 79A 单芯片范围、需要新 skill/新结构研究时，经用户明确同意后使用；本包不自动切换、不将研发结果直接并回 47 条表 | `SKILL.md` §7.1、README | **作者要求 / 项目边界** | 研发模式是独立元技能包；没有它时停下；普通 NEC8 任务不调用 |
| 43 | 正常 NEC8 修改不需要 IFR；复核/重建 47 条表时用 `tools/ffsdiff.py` 导出 Setup，IFR 提取器的官方下载/用法见研发模式 Forge 的 `references/IFR.md`；本包不内置 IFRExtractor | `SKILL.md` §7.2、README | **作者要求 / 项目边界** | 不要因为没有 IFR 拒绝正常任务；也不要把复核变成绕门禁 |
| 44 | `plan` 的 `OEM hint`：identity 中 model/serial 以 `PC-M` 开头或 family=`MATE` → `possibly NEC`，否则 `no NEC marker`。只是线索，不是平台判定；需用户确认并对照 `MODELS.md` | `kitlib.py`、`SKILL.md` §3.2、`PLATFORM.md`、`MODELS.md` | **代码 + 单台 NEC 样本** | 只有这份 NEC 样本支持；不能保证覆盖所有 NEC 型号；不能用来反向判断“一定是 Lenovo” |
| 45 | 本版 `identity` 对所有机型统一执行 SerialNUM 数据校验；正常混合字段布局按唯一来源核对，不再因三个不同 `SERIAL_NAMES` 误报；来源矛盾/找不到来源仍停下 | `bioskit.py`、`kitlib.py`、`SKILL.md` §4/§5 | **代码 + 离线**（第二台 NEC8 原厂 dump + 合成夹具） | 规则上 NEC 无此约束；`--allow-serialnum-mismatch` 只放行具体值不一致 |
| 46 | 进 BIOS：联想和 NEC 机型方式不同，可同时按 F1、F2 确保进入 | `SKILL.md` §6.1、`README.md`、根 ReadMe | **作者陈述**（未逐机型核对） | 只作人工操作提示，不是固件自动识别 |
| 47 | NEC8 镜像没有 live `PlatformLang` 时，`patch --lang` / `lang --set` 只改两处 `StdDefaults` 模板（输出 `template 2, live 0`）也能让界面变成中文 | `SKILL.md` §4、`FIELDS.md` 语言、`PREFLIGHT.md` | **真机**（用户 2026-12-26 刷入后确认；单台 NEC8） | 有 live 时仍以 live 为准；不能外推到其他语言/其他机型 |
| 48 | `identity --allow-serialnum-mismatch` 只在用户①确认要写入的机型和序列号正确、②接受这一具体不一致后，放行 SerialNUM 值不一致；来源须能独立识别；来源记录矛盾、找不到来源或布局未知不能绕过；不放宽等长或其它 warning | `bioskit.py`、`FIELDS.md`、`SKILL.md` §4/§5 | **代码 + 回归**（mismatch 夹具 + hard 拒绝夹具） | 数据一致性例外，不是刷写安全边界；manifest 记录两步确认；v1.3.1d 引入，v1.3.1e 同步 DoD，v1.3.1f 收窄为只放行值不一致 |
| 49 | 联想机型（M720q/M920 等）原生支持中文；NEC8 原版 BIOS 只有英语，因此改中文不是所有机型的必选项 | 用户确认；网络广泛讨论 | **作者陈述 / 网络讨论**（未逐台核对） | 仅作语言说明，不改变“用户要求才改语言”的规则 |
| 50 | SerialNUM 的序列号核对/写入优先使用 `0100010700`（当 `role_hint` 为精确 `likely serial`）；没有这样的 SKU 槽时才使用全部相等的 `SERIAL_NAMES`。`identity --serial` 只写当前值等于该唯一来源的记录和 SerialNUM 序列号段，`--allow-unequal-length` 不扩大目标；只有显式 `--overwrite-mtm` 额外加入 `0100010700` | `kitlib.py`、`FIELDS.md`、`scripts/regress.py` | **代码 + 离线**（第二台 NEC8 原厂 dump 只读核对 + 合成混合字段夹具） | 真实样本显示三个 `SERIAL_NAMES` 可以互不相等；不能把所有旧序列号类槽都当同一个序列号的副本，也不判断它们各自的具体业务含义 |
| 51 | `SerialNUM : consistent` 只在至少一条 43 B SerialNUM 存在、所有 SerialNUM 都是 43 B、机型来源和序列号来源都唯一且实际参与核对时打印；缺失/跳过/来源矛盾不能当 `consistent`，来源矛盾也不能被 `--allow-serialnum-mismatch` 绕过 | `kitlib.py`、`scripts/bioskit.py`、`scripts/regress.py` | **代码 + 离线**（无 SerialNUM 夹具、模型来源矛盾夹具、正常 recovery base） | 非 43 B 的混合布局没有伪造夹具，只做代码审查；不得声称已逐种布局上机验证 |
| 52 | 非 79A 的 `plan` 若检测到 M1UKT 版本串但不支持，会在原因中说明“M1UKT version is present but is not supported”；不新增 73A/67A 平台值，也不套用 79A 补丁表 | `kitlib.py`、`PLATFORM.md`、`scripts/regress.py` | **代码 + 离线**（79A 镜像等长替换版本串的解析器合成测试） | 合成测试只证明诊断文字，不是真实 73A/67A 固件验证；NEC 73A 不指向 Lenovo 79A 升级 |
| 53 | 显式 `--overwrite-mtm` 仍能把 `0100010700` 这个 SKU 槽加入 `--serial` 的目标；它不放宽等长，也不把其他不同值的旧身份槽加入目标 | `kitlib.py`、`scripts/regress.py` | **代码 + 离线**（SKU 占位/MTM 夹具；需同时显式放弃等长） | 不默认使用；用户仍须确认该槽是序列号并记录授权 |
| 54 | `identity --serial` 写完后若无法保留完整的 43 B SerialNUM 与唯一机型/序列号来源，命令拒绝落盘（即使带 `--allow-partial` / `--allow-unequal-length`），不允许先生成半成品再由 `plan` 事后发现 | `bioskit.py`、`kitlib.py`、`scripts/regress.py` | **代码 + 离线**（无旧序列号字段 + 越界长度夹具） | 防止“来源未更新、SerialNUM 已变”；`unverified` 永远不能当完成 |

## 怎么用这一页

- 引用某个行为之前，先看它在不在表里、是哪一档；
- 标 **未验证** / **继承未查** 的，**只当作待办**：要么先验证，要么在交付时明确说"这条没验过"；
- 发现表里没有的新断言，按同样格式补进来（并升版本）。

## 已知的"继承未查"教训

| 时间 | 断言 | 后来怎样 |
|---|---|---|
| v0.9.0 → v1.0.11 | "M920q 同 79A 但跨型号未确认" | 抄了 12 个版本；v1.0.12 联网查到联想官方包覆盖 M720/M920 |
| v0.9.x → v1.0.5 | "B 模式"（内部编号） | v0.9.20 才定义、v0.9.21 改名"修改-劫持模式" |
| v0.9.x → v1.0.5 | "等长 = 槽宽一致" | v1.0.6 纠正为"旧文本字符数" |
| v0.9.0 → v1.0.1 | 若干"被删掉的工作机制" | v1.0.2 补回 `INTERNALS.md` |
