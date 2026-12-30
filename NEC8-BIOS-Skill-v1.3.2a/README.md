# v1.3.2a 发布版

> 作者：@Steel_Cry

> 版本沿革：v0.9.0 → v0.9.1（评审修复）→ v0.9.2（AI 使用层）→ v0.9.3（`--sku` 绕过不变量）
> → v0.9.4（E4 假阳性）→ v0.9.5（两处文档）→ v0.9.6（`plan --inspect`）
> → v0.9.7（语言已正确不重写）→ v0.9.8（模糊需求只诊断）→ v0.9.9（补 `--family`）
> → v0.9.10（对话示例按人话重写）→ v0.9.11（按真实使用频率重排）→ v0.9.12（新增 §3.0：只处理用户交给你的那一份 dump）→ v0.9.13（§3.0 追加：守范围）→ v0.9.14（把“守范围”换成“没有输入就问，不要去找”）→ v0.9.15（删掉不真实的“别人的 dump”）→ v0.9.16（图文介绍）→ v0.9.17（两处技术描述纠错）→ v0.9.18（换图 + 四张全贴）→ v0.9.19（按主张拦）→ v0.9.20（写清模式定义）→ v0.9.21（改名“修改-劫持模式”）→ v0.9.22（术语体检 + 术语表）→ v0.9.23（PPR/SMT 真实含义）→ v1.0.0（首个正式版）→ v1.0.1（AI 验收结果进包）→ v1.0.2（补回“工作机制”：`INTERNALS.md`）→ v1.0.3（清文档版本漂移）→ v1.0.4（plan 静默漏检修好）→ v1.0.5（名字回到 1.0 正式版）→ v1.0.6（等长定义）→ v1.0.7（“劫持到首页”）→ v1.0.8（Chipset 措辞）→ v1.0.9（显示菜单）→ v1.0.10（人话版“能力”）→ v1.0.11（M920 措辞）→ v1.0.12（M920 是 79A 的来源）→ v1.0.13（断言清单）→ v1.0.14（分开说）→ v1.0.15（分工）→ v1.0.16（两处修正）→ v1.0.17（官方也劫持）→ v1.0.18（IFR 两个问题同变量）→ v1.0.19（手法来源）→ v1.0.20（plan 门槛回归 + CLI 回归测试）→ v1.0.21（regress 第三层 + 坏 Setup 夹具）→ v1.0.22（CLAIMS #27 与发版门槛补 regress）→ v1.1.0（正式发布）→ v1.1.1（维护版）：修回读/DoD 文档、截断序列号 `--sku` 守卫与回归；接口/表不变。→ v1.1.2（维护版）：修 P1-1/P1-2/P1-3 与当前状态措辞、发版顺序；接口/表不变。→ v1.1.3（维护版）：把 `PC-MKM21CZG4` 截断 MTM 误拒案例写进 AI 文档；接口/表不变。→ v1.1.4（维护版）：放宽公开型号数据规则、加入 NEC/Lenovo 官方机型列表；接口/表不变。→ v1.1.5（维护版）：用官方截图核对并修正机型列表；接口/表不变。→ v1.1.6（维护版）：强调官方升级工具共用但主板有单 16M / 16+8 双芯片之分；接口/表不变。→ v1.1.7（维护版）：加入单芯片示例图；接口/表不变。→ v1.1.8（维护版）：把芯片数量确认提前到 AI 第一条回复；接口/表不变。→ v1.1.9（维护版）：修正 Chipset 位置、图片为准、`.patched.bin` 口径和早期硬件确认；接口/表不变。→ v1.1.10（维护版）：没有对应截图时直说不知道，可联网搜索可能位置；接口/表不变。→ v1.1.11（维护版）：给 AI 有边界的自主权与例外层级；接口/表不变。→ **v1.1.13（维护版）**：定义“研发模式”（BIOS-Skill-Forge）及其调用时机；接口/表不变。→ **v1.1.14（维护版）**：补 IFR 复核入口，不复制 Forge 的 IFR 指南；接口/表不变。→ **v1.2.0（维护版）**：作者署名 @Steel_Cry；当前版本引用统一；接口/表不变。
> → **v1.2.0a（维护版）**：版本号后缀同步；接口/表不变。
> → **v1.2.0b（维护版）**：新增 `LICENSE`（CC BY-NC-SA 4.0）并随 zip 分发；接口/表不变。
> → **v1.2.0c（维护版）**：plan 增加 OEM hint（PC-M/MATE）；SerialNUM 规则限定 Lenovo；补进 BIOS 说明；接口/表不变。
> → **v1.2.0d（维护版）**：补充无 live PlatformLang 时仅改 StdDefaults 模板也能改中文的真机复测；接口/表不变。
> → **v1.3.0d（维护版）**：版本号升级为 v1.3.0d（对应 Forge v0.2.3）；接口/表不变。
> → **v1.3.1d（维护版）**：新增 `identity --allow-serialnum-mismatch`；`--allow-unequal-length` 不再隐式绕过 SerialNUM；regress 21 → 26。
> → **v1.3.1e（维护版）**：只修 3 个 P0——统一自有/共享 dump 资格、DoD 接受已授权例外、无原机 dump 时救砖底包可作最后手段（不要求已变砖）；接口/表/测试计数不变。
> → **v1.3.1f（维护版）**：修正 SerialNUM 来源识别/写入范围、`--allow-serialnum-mismatch` 收窄为只放行值不一致、缺记录不再假 `consistent`；完成 P1 规则统一；regress 26 → 34。
> → **v1.3.1g（维护版）**：处理剩余 P2——统一文档口径、补 `--language-menu` 与 `--sku` 同步例外测试、清理旧“B mode”帮助文字；regress 34 → 36。
> → **v1.3.2a（发布版）**：发布 v1.3.1g 的内容；只更新版本元数据与发布包命名，无功能或规则变化。
> **v1.3.2a**：发布版。命令行参数、输出和 47 条偏移表与 v1.3.1g 相同；包含 SerialNUM 来源/写入修正、P1 规则统一和剩余 P2 收尾。
> 接口兼容不等于“全都验过”——未上机项仍列在包内 `PREFLIGHT.md` 的证据表里。
> 包：`NEC8-BIOS-Skill-ModHijack-DeepSeek-V4.1-Flash-1214-2026-12-30-v1.3.2a.zip`
> SHA256：`5fa639724b6d6a870aee337f2f59ed6467fff714093701f68c91789952ee3ffb`
> 解压后先跑 `python scripts/preflight.py`（21 项），再跑 `python scripts/selftest.py`（8 项），
> 再跑 `python scripts/regress.py`（36 项 CLI 门槛）。
>
> **重要：共用的官方 BIOS 升级工具/包 ≠ 同一主板。** 有**单颗 16 MiB SPI** 和 **16 MiB + 8 MiB 双芯片**两种版本；本项目使用编程器整片读写，**只支持单颗 16 MiB 的版本**，16+8 双芯片不适用。`plan` 只检查镜像，不能证明实物芯片数量，刷前必须由用户确认。**用户一旦表示要用本 skill，AI 的第一条回复**就必须要求确认机器型号/BIOS 版本和芯片数量，并提供 `images/05-single-16m-chip.jpg`（不等 dump）。

## 版本与目录约定

- **一个版本一个目录**：`NEC8-BIOS-Skill-<版本>/`（历史归档沿用 `300_V<版本>-交付/`），内含该版本自己的 zip、`.sha256.txt` 与交付 README；
- **不覆盖旧版本**：新版本另建目录，旧目录原地保留，便于回滚和 A/B 对照；
- 目录名、`VERSION`、四份文档头、zip 文件名必须指向同一个版本号；
- 发版顺序：改内容 → 升版本 → 重算 `SHA256SUMS` → `preflight` + `selftest` + `regress` 全绿 → 打 zip（排除 `__pycache__`）
  → 回填本文件的 SHA256 → 把新版本放进新目录。

## 模式与研发模式

- **本包 = 修改-劫持模式**：只处理已验证的 NEC8 / M720q（M920 同包但未逐台验证）单颗 16 MiB、M1UKT 79A 路径。
- **研发模式 = 另一个独立包 `BIOS-Skill-Forge`**：不是本包的功能，不直接刷写，也不直接套用本包的 47 条表。

以下情况应停下说明；旧版本先按包内 `SKILL.md` §7.1 确认厂商官方升级，其余情况再询问是否改用研发模式。不要自动切换、不要在本包里改表"研究一下"：

1. 目标不是本包已验证的平台/版本/芯片/布局（77A/73A/67A、16+8 双芯片、其他 BIOS 家族、不同压缩/NVRAM/Setup 结构）；
2. 用户想为新机型、新版本、新硬件形态建立新的专用 skill；
3. 需求超出 47 条表/命令，需要新的可见性、绑定、身份或语言结构研究；
4. 用户问"能不能泛化到另一台机器/另一个型号"。

正常 NEC8 的菜单/语言/身份/回读任务不调用研发模式；`plan` 拒绝、未知或布局不支持时也先停。旧版本先确认**厂商自己的**官方升级是否真的提供 79A：Lenovo 77A 可按 Lenovo 官方升级到 79A；NEC 官方当前列 73A，不能套用 Lenovo 79A 升级。只有在用户明确要求旧版专用支持时才询问研发模式。当前环境没有 `BIOS-Skill-Forge` 时停下并说明。完整条件见包内 `SKILL.md` §7.1。

## 本版包含

- **修改-劫持模式**：47 字节 = 7 解锁 + 1 重新隐藏 PPR + 19 个 16 位操作数 + 1 个单字节（解锁管“能不能调”、劫持管“放哪”；**劫持不删原选项**）；
- **identity 等长替换**：长度从 dump 解析，新值必须等长；不等长整次拒绝、不落盘；
- **SerialNUM 不变量**：按唯一识别出的机型和序列号来源核对；Lenovo 的 OEM 约束是 `SerialNUM == 机型 + 序列号`，NEC 没有固件约束，但本版工具仍做统一数据校验。来源矛盾/找不到来源停下；具体 SerialNUM 值不一致仅在用户两步确认后用 `--allow-serialnum-mismatch`；缺记录/跳过检查不能报 `consistent`；
- **OEM hint**：`plan` 根据 identity 中 model/serial 是否以 `PC-M` 开头、family 是否 `MATE` 打印 `possibly NEC` / `no NEC marker`；只是线索，不是平台判定，需用户确认并对照 `references/MODELS.md`；
- **进 BIOS**：联想和 NEC 进法不同，可同时按 F1、F2 确保进入；
- **语言**：只写 `PlatformLang`（StdDefaults 模板 + live；有 live 时以 live 为准，无 live 时模板生效；NEC8 无 live、仅改 2 处模板已真机复测）；用户没要求就不动；
- **UUID / MAC**：UUID 可显式或 `auto`（随机、不可复现，须记入 manifest）；MAC 必须显式，不支持 auto；
- **自检三层**：`preflight.py` 21 项（包完整性）+ `selftest.py` 8 项（反向重建 stock → patch → 必须回到救砖底包哈希）
  + `regress.py` 36 项（CLI 门槛：非 79A 与 79A 坏 Setup 的 `plan` 都必须退出 2、`patch` 必须拒绝；截断序列号的 `--sku`、已打补丁镜像的 `--lang` 都必须拒绝；OEM hint 正/反向；SerialNUM 来源/例外、混合字段、显式 `--overwrite-mtm`、写完失去来源拒绝、73A 诊断）；
- **行为样例**：`examples/GOOD_SESSION.md`（一次正确交互全文 + 六条反例）；
- **只读工具**：`map`（全部物理副本）、`same`（两次读取比对）。
- **IFR 复核入口**：正常修改不需要 IFR；复核/重建 47 条表时用 `tools/ffsdiff.py` 导出 Setup，提取器的下载/用法见研发模式 Forge 的 `references/IFR.md`；本包不内置 IFRExtractor。
- **许可证**：包内 `LICENSE`（CC BY-NC-SA 4.0，随 zip 分发）。
- **官方机型表**：`references/MODELS.md`（Lenovo DS503907 的 79A 列表；NEC 官方 C-4 世代的 Mate/Mate J 共 51 个型名；NEC 官网当前列 73A，不是 79A；2026-12-14 已用浏览器截图核对）。

## 变更记录

### v1.3.2a（发布版，2026-12-30）

- 发布 v1.3.1g 的代码与文档内容；本版只更新版本元数据和发布包命名。
- 无功能、规则、测试计数或上机证据变化；`preflight` / `selftest` / `regress` = 21 / 8 / 36。
- 对应 `BIOS-Skill-Forge` v0.2.3（Forge 本身未改动）。

### v1.3.1g（维护版，2026-12-30）—— 剩余 P2 收尾

- 统一 39 字节重绑定口径；说明 47 字节只指 Setup 模块解压后的差异，整片因 LZMA 重压缩/文件位移会变化大；对齐 `volume diffs : 47` 与成功行摘要。
- 修正文档：工具不会自动检测/打印 UUID、序列号重复警告；`--sku` 受序列号槽守卫而非无条件，并写明 `--sku X --serial X` 同步例外；`--inspect` 只对 16 MiB 镜像做身份诊断；救砖底包不要求跑 `patch`；回传 `plan` 输出先脱敏；README 区分“身份读取/原样保存”与“改新值上机验证”。
- 帮助文本中的旧称 B mode 改为 modify-and-hijack mode（只改文案，不改行为）；HANDOFF 的开头章节标成历史，当前版本以版本记录为准；“当前版本还欠什么”等状态措辞同步。
- `regress` 34 → 36：新增 47/47 + `--language-menu`（带/不带 bypass）和 `--sku X --serial X` 同步更新用例；`--overwrite-mtm` 用例改为非序列号 SKU，确认只有显式开关才把它加入目标。
- 无 SerialNUM/47 条表/recovery 镜像/补丁或语言逻辑改动；`preflight` / `selftest` / `regress` = 21 / 8 / 36。
- 对应 `BIOS-Skill-Forge` v0.2.3（Forge 本身未改动）。

### v1.3.1f（维护版，2026-12-30）—— SerialNUM 来源与写入 + P1

- 第二台 NEC8 的原厂 dump 证实：三个 `SERIAL_NAMES` 旧槽可以互不相等，`0100010700` 才是与 SerialNUM 对应的序列号来源；旧代码的 `serial records disagree` 是错误比较造成的假警报，导致正常机器的身份写入可能被锁死。
- `serial_reference_values()` 优先使用精确 `likely serial` 的 `0100010700`；没有这种 SKU 槽时才使用全部相等的 `SERIAL_NAMES`。`identity --serial` 只写同值来源和 SerialNUM，`serial_other` 是未写入的旧字段；`--allow-unequal-length` 只放宽长度，不扩大目标。
- `--allow-serialnum-mismatch` 只放行具体的 SerialNUM 值不一致；`model/serial records disagree`、找不到来源或布局未知不能绕过。用户须①确认要写入的机型和序列号正确，②接受这一具体不一致；manifest 记录。
- 来源必须能独立识别；若 `--serial` 写后无法保留完整的 43 B SerialNUM + 唯一来源，`identity` 拒绝落盘（即使带 `--allow-partial` / `--allow-unequal-length`）。
- 显式 `--overwrite-mtm` 仍只额外把 `0100010700` 加入目标；它不放宽等长，也不扩大到其他不同值的旧身份槽。
- `plan` / `identity --show` 只有在至少一条 43 B SerialNUM、所有 SerialNUM 均为 43 B、机型/序列号来源唯一且实际核对时才报 `consistent`；缺记录或跳过检查报 `unverified`。
- 已知但不支持的 M1UKT 版本在 `unknown` 原因中明确说明（如 73A），不新增平台值；文档统一 Lenovo 77A 与 NEC 73A 的升级路径，NEC 不套 Lenovo 79A。
- 同步 P1 规则：语言并入 `patch --lang` 的前置条件；放宽开关的“说明 vs 主动建议”；救砖底包先选等长值、不默认带放宽开关；原始 dump/回滚基线定义；先整片读取当前芯片；NEC 身份与 SerialNUM 说明。
- 代码只改 `tools/kitlib.py` 与 `scripts/bioskit.py` 的 SerialNUM/来源判定、写入范围和诊断；不动 47 条表、`recovery/` 镜像、补丁或语言逻辑。`preflight` / `selftest` / `regress` = 21 / 8 / 34。
- 对应 `BIOS-Skill-Forge` v0.2.3（Forge 本身未改动）。

### v1.3.1e（维护版，2026-12-30）—— 只修 3 个 P0

- P0-1：统一“用户自有 dump”的默认位置与例外——明确来源说明清楚的共享 dump（§3.0）和 §7 的共享 dump/救砖底包均按对应章节处理；修正模式定义与入口说明中的绝对化表述。
- P0-2：DoD 接受**用户明确要求并记入 manifest 的授权例外**——`identity` 从“零 warning”改为“零未授权 warning”；`--allow-serialnum-mismatch` 或 `--allow-partial` 对应的同一预期告警不阻断，新增/未授权 warning 仍停下；`plan` 与 `plan <回读>` 同步接受该预期例外。
- P0-3：救砖底包改为“没有原机 dump、也找不到同平台共享 dump 时的最后手段”，**不要求机器已经变砖**；仍先提醒首选同平台共享 dump。
- 仅修正规则与文档；代码、47 条表、救砖底包、补丁/语言逻辑不变；`preflight` / `selftest` / `regress` 仍为 21 / 8 / 26。版本号数字不变，字母 `d` → `e`。
- 对应 `BIOS-Skill-Forge` v0.2.3（Forge 本身未改动）。

### v1.3.1d（维护版，2026-12-30）—— SerialNUM 显式例外

- 为 `identity` 增加 `--allow-serialnum-mismatch`：用户明确确认机型和序列号无误后，可在 SerialNUM 不一致时放行身份写入；只放行最后的 SerialNUM 检查，不放宽等长、`--allow-partial`、`--overwrite-mtm`、`--sku`；
- `--allow-unequal-length` 不再隐式绕过 SerialNUM；
- `regress.py` 21 → 26 项，补默认拒绝、显式放行、等长隔离和旧开关回归；
- 47 条表、救砖底包、补丁/语言逻辑不变；`preflight` / `selftest` 仍为 21 / 8。
- 对应 `BIOS-Skill-Forge` v0.2.3（Forge 本身未改动）。
- 同步人工润色后的 `SKILL.md`，以及术语、平台标签、Above 4G/CSM 条件、共享 dump/救砖底包、旧证据规则删除、首次开机自动写入未实现、语言说明等文档修正。

### v1.3.0d（维护版，2026-12-26）—— 版本号升至 1.3.0d

- 版本号从 v1.2.0d 升为 v1.3.0d；对应 `BIOS-Skill-Forge` v0.2.3；
- 本版已包含 v1.2.0c 的 OEM hint / SerialNUM 口径 / 进 BIOS 说明与 v1.2.0d 的无 live 语言模板真机复测；
- 无 47 条表/救砖底包/CLI/自检计数改动（21/8/21）。

### v1.2.0d（维护版，2026-12-26）—— 无 live 语言模板真机验证

- 补充 NEC8 真机复测：无 live `PlatformLang` 时，`patch --lang` / `lang --set` 只改 2 处 `StdDefaults` 模板（`template 2, live 0`, `env ok`），刷入后开机界面为中文；
- `SKILL.md`（DoD/§4/§5）、`FIELDS.md`、`PREFLIGHT.md`、`TEST_PLAN.md`、`CLAIMS.md` #13/#47、README 同步：`live none` 不再被当作改语言失败；
- 对应 `BIOS-Skill-Forge` v0.2.2d；无代码/47 条表/救砖底包改动；自检计数保持 21/8/21。

### v1.2.0c（维护版，2026-12-26）—— OEM 提示与 NEC 口径

- `plan` 新增 `OEM hint`：identity 的 model/serial 以 `PC-M` 开头或 family=`MATE` → `possibly NEC`，否则 `no NEC marker`；只作线索，必须用户确认并对照 `references/MODELS.md`；
- 文档明确 `SerialNUM == 机型 + 序列号` 仅适用于 Lenovo 机型，NEC 机型没有这个约束；但本版 `identity` 代码仍按旧规则全局校验，NEC 上改 identity 会被拦（已知限制，一般用户不需要）；
- 记录 Lenovo/NEC 进 BIOS 方式不同：可同时按 F1、F2 确保进入；
- `regress.py` 19 → 21 项（OEM hint 正/反向）；`preflight`/`selftest` 计数不变（21/8）；
- 对应 `BIOS-Skill-Forge` v0.2.2c；无 47 条表/救砖底包/补丁逻辑改动。

### v1.2.0b（维护版，2026-12-16）—— 许可证随包分发

- 新增 `LICENSE`（CC BY-NC-SA 4.0）并随包/zip 分发；
- 版本号后缀同步到 `v1.2.0b`（对应 `BIOS-Skill-Forge` v0.2.2b）；包内当前版本引用同步到 `v1.2.0b`，历史版本记录保留；
- 无 47 条表、救砖底包、CLI、Self-check 计数改动。

### v1.2.0a（维护版）—— 版本号后缀同步

- 版本号后缀同步到 `v1.2.0a`（对应 `BIOS-Skill-Forge` v0.2.2a）；
- 包内当前版本引用同步到 `v1.2.0a`，历史版本记录保留；
- 无 47 条表、救砖底包、CLI、Self-check 计数改动。

### v1.2.0（维护版）—— 作者署名与版本引用同步

- 作者署名：`@Steel_Cry`；
- 包内当前版本引用统一到 `v1.2.0`（历史版本记录保留）；
- 无 47 条表、救砖底包、CLI、Self-check 计数改动。

### v1.1.14（维护版）—— 补 IFR 复核入口

- `SKILL.md` 新增 §7.2：正常 NEC8 的 `plan/patch/identity/lang` 不需要 IFR；只有复核/重建 47 条表、核对 IFR 证据时才需要；
- 可用本包 `tools/ffsdiff.py --extract-pe32/--extract-ffs` 导出 Setup PE32/FFS；
- IFRExtractor 官方下载/版本/SHA256/实际命令/sidecar 输出规则统一指向研发模式 `BIOS-Skill-Forge` 的 `references/IFR.md`，不在本包复制；
- 当前环境没有 Forge 时停下问用户，不凭记忆猜下载地址/offset，也不因没有 IFR 拒绝正常 NEC8 任务；
- `tools/ffsdiff.py` 的 docstring/help、包内 README、`CLAIMS.md` #43 同步；无 47 条表/救砖底包改动。

### v1.1.13（维护版）—— 定义“研发模式”及调用时机

- `SKILL.md` 新增 §7.1：规定什么时候应停下并询问是否切换到 `BIOS-Skill-Forge`（研发模式）：
  - 目标超出已验证的 79A 单芯片范围（77A/67A、16+8、别的 BIOS 家族/布局）；
  - 需要为新机型/新版本/新硬件形态做新 skill；
  - 需求超出 47 条表/命令，需要新结构研究；
  - 用户问“能不能泛化到另一台机器/另一个型号”；
- 明确正常 NEC8 任务不调用研发模式，`plan` 拒绝/未知/布局不支持时也不得用“研发”绕过本包门禁；
- 研发模式是独立包，不直接刷写、不直接套用 47 条表、不把研究结果直接并回本包；没有该包就停下；切换需用户明确同意；
- 包内 README 增加“三种称呼”和“研发模式（何时切换）”；`CLAIMS.md` 新增 #42；
- 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。

### v1.1.11（维护版）—— 自主权与例外层级

- `SKILL.md` 新增 §1.1：AI 可自主做只读调查、联网查资料、列方案和风险；软限制（`--allow-unequal-length` / `--allow-partial` / `--overwrite-mtm` / 救砖底包兜底等）必须由用户具体授权；硬限制（刷写、ME/descriptor/微码、47 条表、绕过平台/双芯片等）不能因口头授权或“双方都认为必须”而解除，须走新版本流程；
- 包内 README 安全边界与 `CLAIMS.md` #41 同步；
- 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。

### v1.1.10（维护版）—— 无对应截图时的回答规则

- `SKILL.md` 新增 §4.2：没有对应截图时先直说“包内没有这个位置的图片，我不能确认精确位置”；可联网搜索给出**可能位置**（附来源、标未验证）；不得编造/借用图片，；
- `SHOWCASE.md` 同步该规则；`CLAIMS.md` 新增 #40；
- 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。

### v1.1.9（维护版）—— 位置以图片为准、早期硬件确认

- 修正 `Chipset` 位置：**设备菜单底部**，不是高级菜单；`SHOWCASE.md` 同步；显示菜单标签改为“选择有效显示”；
- `SKILL.md` 新增 §4.1：设置项位置以对应真机截图为准；AI 回答位置时必须把图片（绝对路径）发给用户；
- §0 改为：用户一旦表示要用本 skill（哪怕还没 dump）就先确认机器型号/BIOS 版本和芯片数量；
- §6 明确：只做 `patch` 时直接输出 `.final.bin`；只有后续还有 `identity`/`lang` 才保留 `.patched.bin`；
- `CLAIMS.md` 新增 #39（位置以图片为准）；无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。

### v1.1.8（维护版）—— 芯片数量确认提前到第一条回复

- `SKILL.md` 新增 §0：**收到任务后的第一条回复**先发 `images/05-single-16m-chip.jpg`，要求用户确认单颗 16 MiB SPI；确认前不跑 `plan`、不生成镜像；
- `GOOD_SESSION.md` 的第一段加入这一互动：AI 先发图确认，用户确认后再 preflight/plan；
- 包内 README 的“用户怎么用”、PREFLIGHT、PLATFORM、MODELS、SHOWCASE、CLAIMS #38 同步改为“第一条回复先确认”；
- 目的是避免 16+8 双芯片用户白忙一场；
- 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。

### v1.1.7（维护版）—— 单芯片机型示例图

- 新增 `images/05-single-16m-chip.jpg`（照片 748,539 字节，SHA256 `78b778e4e7a258dc4b664f3441d7fc7f30c4dee6785bafafcf5139cca060471b`）：
  单 16 MiB BIOS 芯片机型示例，一个 8-pin 焊盘装芯片、另一个为空；
- `SKILL.md` §1、`PLATFORM.md`、`MODELS.md`、包内 README、`SHOWCASE.md`、`PREFLIGHT.md` 均要求：
  **AI 要求用户核查芯片数量时必须提供这张图**；
- `SHOWCASE.md` 增补“零、开始前：先确认是单颗 16 MiB BIOS 芯片”一节，功能展示仍为四张；
- `CLAIMS.md` #38 记录该要求；图片应与其他图同样放在 `images/` 下；
- 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。

### v1.1.6（维护版）—— 官方 BIOS 升级工具共用，但主板芯片版本不同

- 专门强调：NEC/Lenovo 共用的是官方 BIOS 升级工具/包（M1UKT 系列），**不等于主板相同**；
- 实际主板有**单颗 16 MiB SPI** 和 **16 MiB + 8 MiB 双芯片**两种版本；本项目使用编程器整片读写，只支持单颗 16 MiB；
- `plan` 只检查镜像，不能检测实物芯片数量；`SKILL.md` §1、`PLATFORM.md`、`MODELS.md`、包内 README 都要求刷前由用户确认单芯片，16+8 双芯片不适用；
- 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。

### v1.1.5（维护版）—— 官方截图核对，修正机型列表

- 用浏览器截图逐页核对 `MODELS.md` 来源：Lenovo DS503907、NEC `PC-MKM21CZG4` 支持页、NEC 2019 C-4 e-manual、`MKM21/C-4` 仕様页/セレクションメニュー；
- 修正タイプMB / タイプML 遗漏的 **MJ** 组（MB 与 ML 各 15 个型名，五类合计 51 个公开型名）；
- NEC 来源改用精确的 `PC-MKM21CZG4` 页面；Lenovo 页面补 2026-03-30 发布日期；
- 页面确认 `PC-MKM21CZG4` 是 NEC 官方配置型番，NEC 官网当前 BIOS 仍是 **M1UKT73A**（2023-12-07），Lenovo 官方是 **M1UKT79A/1.0.0.121**；
- 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。

### v1.1.4（维护版）—— 公开型号数据规则 + 官方机型列表

- 数据边界调整：序列号、UUID、MAC、OA3 key、SSID、日志等唯一/私密数据仍禁止；公开机型、型号族和配置型番（如 NEC `PC-MKM21CZG4`）可引用并注明来源；
- 新增 `references/MODELS.md`：
  - Lenovo 官方 DS503907（M1UKT79A/1.0.0.121）：ThinkCentre M720t/M720s/M720q、M920t/M920s/M920q/M920x、ThinkStation P330 Tiny；
  - NEC 官方 BIOS 页（当前列 M1UKT73A）：LAVIE Direct DT / Mate / Mate J タイプ ME/MB/ML/MA/MC；
  - NEC 2019 年 C-4 世代 Mate/Mate J 的 ME/MB/ML/MA/MC 型名列表；
- `PC-MKM21CZG4` 作为 NEC Mate タイプMC `MKM21/C-4` 的公开配置型番保留；未添加完整序列号；
- 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。

### v1.1.3（维护版）—— 记录 `--sku` 截断 MTM 误拒案例

- 在 `SKILL.md` §4/§5、`references/FIELDS.md` SKU、`references/GLOSSARY.md`、
  `references/CLAIMS.md` #35 与包内 `README.md` 写清真实 77A 案例：
  model `PC-MKM21CZG4` 与序列号记录共享前缀，截断值 `PC-MKM21C` 会被
  `role_hint` 报 `likely serial (truncated)`，`--sku` 保守拒绝；
- 明确这是 E4 守卫的安全优先行为、不是数据损坏；已确认的真实 79A 样本未观察到；
  遇到时停下报告，不要改代码或绕过；
- 无代码、无 47 条表/救砖底包改动；`preflight`/`selftest`/`regress` 计数保持 21/8/19。

### v1.1.2（维护版）—— P1-1/P1-2/P1-3 与当前状态文案

- **P1-1**：`bioskit.py patch` 在镜像已 47/47 且带 `--lang` / `--language-menu` 时改为 **exit 1、不写输出**，
  提示改用 `lang`（不自动协调语言，保持“二次 patch 不产文件”的既有契约）；`regress.py` 新增 2 项；
- **P1-2**：`same_path()` 改用 `os.path.samefile`，路径不存在时回退 `normcase(realpath(abspath))`；
  `tools/lang.py` 同步；Windows 大小写别名、硬链接、符号链接别名都不能绕过“输出≠输入”；
- **P1-3**：`GOOD_SESSION.md`、`SHOWCASE.md`、`TEST_PLAN.md` 的 DoD 文案补齐 `plan <回读>`；
- **P2-5/P2-6**：当前状态改说“自 v1.0.22 起稳定”；发版顺序改为“升版本→重算 SHA256SUMS→三层自检→打 zip”；
  目录约定改为现行 `NEC8-BIOS-Skill-<版本>/`（历史归档说明保留）；
- `regress.py` 17 → 19 项；47 条偏移表、救砖底包、补丁/身份/语言主路径未动。

### v1.1.1（维护版）—— 回读职责、完成判据与截断序列号守卫

- `verify-readback` 只保证 NVRAM 之外一致；`SKILL.md` 的 DoD 增加 `plan <回读>` 核对身份/语言/`SerialNUM`；
  `GLOSSARY.md`、`FIELDS.md`、`TEST_PLAN.md`、`INTERNALS.md` 同步纠正“整片逐字节”的旧说法；
- `tools/kitlib.py` 的 `--sku` 守卫现在覆盖“当前槽是序列号截断前缀”的情况（`role_hint` 报
  `likely serial` / `likely serial (truncated)` 即拒绝）；`scripts/regress.py` 新增夹具，15 → 17 项；
- 文档清理：测试矩阵 3×5 更正为 15 格；示例 dump 明确不在包内；`SHOWCASE.md` 不再写“序列号通常是 8 字符”；
  历史 CLI 护栏描述改为实际行为；`SKILL.md` frontmatter 不再写 `RELEASE 1.0`；
- 47 条偏移表、救砖底包、CLI 主路径和补丁/身份/语言主流程不变；未上机项照旧列在 README“当前版本还欠什么”与 `CLAIMS.md`。

### v1.1.0（正式发布）—— 收口 v1.0.1–v1.0.22

- 自 v1.0.22 起无代码改动；47 条偏移表、救砖底包、`tools/` 未动；
- 含 v1.0.20 的 `plan` 门槛修复 + `regress.py` 15 项、v1.0.21/22 的文档与覆盖边界收口；
- 1.1 的定位：1.0 冻结的接口/输出格式/47 条表不变；1.1 只做文档、证据分级与测试补全；
- 未上机项照旧列在 README“当前版本还欠什么”与 `CLAIMS.md`。

### v1.0.22 —— 口径收尾

- `CLAIMS.md` #27 补 `regress` 15 项，并写明：坏 Setup 夹具覆盖“Setup 找不到”分支，
  `UnsupportedSection`（如 ctype=1）分支未单独覆盖（后续可选补测）；
- 交付 README“发版顺序”门槛补上 `regress`；

### v1.0.21 —— 第三层自检补全与文档同步

- `PREFLIGHT.md` / 交付 README 的“解压后先跑”补上 `scripts/regress.py`（第三层）；
- `regress.py` 新增 **79A 坏 Setup 夹具**（破坏 Setup 压缩卷 LZMA 体）：`plan` 必须退出 2、
  打印 `not evaluated`、不打印 patch table，`patch` 拒绝不落盘；共 15 项；
- `CLAIMS.md` #22 明确“平台门槛 + 布局门槛”两类路径都已被随包回归覆盖；
- 上机验证缺口不变（见 README“当前版本还欠什么”）。

### v1.0.20 —— 修 P0 回归 + 补 CLI 回归测试

- **回归**：v1.0.4 改 `cmd_plan()` 时把 `print("! unsupported platform…") / sys.exit(2)` 误缩进到
  `--inspect` 分支里 → 非 79A 不加 `--inspect` 时 `plan` 不退出、按 79A 表评估并**退出 0**
  （77A 会打印 `patch state: 5/47 applied`）；已移回主干；
- **新增 `scripts/regress.py`**（随包、10 项）：79A 退 0；合成 77A 必须退 2 且不打印 patch state；
  `--inspect` 退 2；`patch` 拒绝且不落盘；unknown 平台退 2；
- 残留漂移：README 的 0.x 口径、SKILL §8“0.x 期间”、§5 停点表补 `plan not evaluated` 一行、
  GLOSSARY NVRAM 条目的“B 模式”、交付 README 的“B 模式”与 M920 措辞；
- 教训：改了 CLI 就必须有 CLI 回归——只测字节管线测不出门槛被绕。

### v1.0.19 —— “手法来源”查到原始会话

- 原始会话 `default-workspace/session-d888b95c…` turn 29 step 6：用户先提假设
  “BIOS 是否能把深处设置放到表层”，AI 在 IFR 里查到 CSM 两个问题同一 `0x1326`，
  随即提出“改可见问题的 VarOffset（2 字节）”；
- `CLAIMS.md` 证据等级新增 **会话记录** 一档；#8c 从“作者陈述”升到**会话记录**
  （设计过程可查，不等于技术事实已独立验证）；
- `FIELDS.md` “官方同款”一节的出处脚注补上会话线索。

### v1.0.18 —— CSM 是样板，不是被劫持对象

- v1.0.17 说“启动页的 CSM 是官方从隐藏项劫持出来的”——**说岔了**（会话一核对）；
- 事实：官方 IFR 里同一变量（`VarOffset 0x1326`）挂两个问题——`CSM Support`（QID `0x2839`，
  SuppressIf 挡在 `CSM Configuration`）与 `CSM`（QID `0x29F8`，`Startup` 页）；
  IFR 里“问题”和“写哪个变量”是分开的；本包劫持手法与它同构，**CSM 本身一个字节没改**；
- 裁决：`CLAIMS.md` #8b 升为 **离线/代码**（IFR 文本+字节，会话一核对，本机未复跑）；
  新增 #8c：“手法灵感来源于它”= **作者陈述**（无文件证明）；
- `FIELDS.md` 新增“官方同款：一个变量挂两个问题（CSM）”一节。

### v1.0.17 —— 劫持是官方也用的手法

- 补一条事实：`启动` 页的 **CSM** 设置原本在隐藏项里，是联想官方把它“劫持”到启动页才可控的——
  **劫持/重绑定不是本包发明**；本包只是用同一机制把三个开关搬到高级菜单首页；
- 落点：GLOSSARY（重绑定条目 + CSM 条目）、INTERNALS 取舍表、SHOWCASE §一、CLAIMS #8b。

### v1.0.16 —— 两处修正（都怪我 v1.0.15 说过头）

- ① “解锁是三个开关能调的前提”——**不对**：按原理，**不解锁、只做劫持**也能把它们绑到
  可见行上；本包没试过单独走这条（两条一起做了）；
- ② “原行随之消失 / 原选项文字消失”——**不对**：劫持**不会删掉原选项**，原选项还在固件里，
  只是那一行现在显示并控制新功能（`SMT` 行显示 `CFG Lock`）；
- 改动：GLOSSARY / SKILL §4 / SHOWCASE / README（3 处）/ CLAIMS #7 / FIELDS / MANIFEST。

### v1.0.15 —— 解锁管“能不能调”，劫持管“放哪”

- v1.0.14 说“三个开关走的是劫持，不是解锁”——**说反了**；
- 正确：**解锁（7 条可见性编辑）让这三项变得可调**；**劫持（39 字节）只是把位置搬到
  高级菜单首页**（更好找、不用进二级菜单）；代价仍是顶掉原来三行（`SMT` → `CFG Lock`）；
- `GLOSSARY.md`、`SKILL.md` §4、`SHOWCASE.md` §一、`README.md`、`CLAIMS.md` #7/#8 全部同步。

### v1.0.14 —— “解锁”与“劫持”分开说

- 原来 `SKILL.md` §4 的命令表写 `解锁菜单（含重新隐藏 PPR） | patch`——一条 patch 同时含
  **7 解锁 + 1 重新隐藏 PPR + 39 字节劫持**，却叫成“解锁菜单”；
- `GLOSSARY.md` 新增 **解锁（可见性编辑）** 条目，并把 **重绑定/劫持** 分开定义；
- 三个开关（Above 4GB / CFG Lock / PROCHOT）**走的是劫持**，不是解锁；
- `SKILL.md` §4 说明改成“三件事一次做完”的分条写法；GOOD_SESSION / TEST_RESULTS /
  README / SHOWCASE 标题同步；
- 统一口径：讲“解锁”只指 7 条可见性编辑；讲整条补丁说“菜单补丁（解锁 + 劫持）”。

### v1.0.13 —— 新增断言清单

- 起因：“M920q 是 79A”从 v0.9.0 抄了 12 版没人回头核对——**“继承未查”是一类系统性风险**；
- 新增 `references/CLAIMS.md`：30 条主要断言，逐条标 **真机 / 离线 / 代码 / 官方 / 未验证 / 继承未查**；
- 末尾列 4 条“继承未查”历史教训（B 模式、等长=槽宽、M920 同 79A、被删的工作机制）；
- 规矩：标未验证/继承未查的只当待办；新断言按同样格式补并升版本；
- `SKILL.md` 头部、`PREFLIGHT.md` 证据表后、`README.md` 目录树都加了指向。

### v1.0.12 —— “M920 也是 79A”补来源

- 这条从 v0.9.0 / Try1 `300_V30-交付/00_README.md` 就在，历代照抄，**此前从未联网核对**；
- 已核对：联想官方 BIOS 更新包 **DS503907** 标题为
  「Flash BIOS Update - ThinkCentre M720t, M720s, M720q, M920t, M920s, M920q, M920x, ThinkStation P330 Tiny」，
  版本 **M1UKT79A/1.0.0.121**——同一个包覆盖 M720 与 M920 系列；
- 措辞改为「**M920 系列与 M720 共用同一个 BIOS 包（M1UKT 79A）；具体机型未逐台验证**」——
  同包只证明固件包相同，不等于每台机器的整片 dump 都验证过；
- `references/PLATFORM.md` 新增来源与链接；其余文档同步。

### v1.0.11 —— M920：从“未确认”改为“可能有部分也适用”

- 8 处“M920q 同 79A 但跨型号未确认”统一改为
  **“M920q 同为 79A，可能有部分 M920 系列机型也适用（未逐台验证）”**；
  （README ×2、PLATFORM ×3、MANIFEST、recovery/README ×2、HANDOFF 头部、
  TEST_RESULTS、SKILL 英文 description）
- 安全边界保留：不要直接刷 NEC8/M720q 的 recovery/整片镜像，先用自己机器的 dump 做 `plan` 验证。

### v1.0.10 —— “能力”改成人话，讲清两个 PPR 选项没用

- 原“能力”一上来是机器语言：“7 条解锁 + 1 条重新隐藏 PPR + 39 字节重绑定”，
  并且**没提两个 PPR 选项对普通用户完全没用**；
- 重写为：能做什么（三个开关 / 解除多显示支持隐藏 / 换语言）→ 两个 PPR 项（`SMT` 被 `CFG Lock` 顶掉、
  `Lenovo DRAM PPR Tool` 被重新隐藏，产线返修用，用不上）→ 代价 → 改身份 → 工具 → 做不到；
- `GLOSSARY.md`、`INTERNALS.md` 的 PPR 条目同步补“两个选项、普通用户用不上”；
- 代码未动。

### v1.0.9 —— “多显示支持”是解除隐藏，不是新功能

- 原写“可解锁后可以选显示设备、给核显分配显存、开多显示支持”——把**原本就有的项**
  和**这次解锁的项**混在一起了；
- 正确：本次解除的是**「多显示支持」这一项的隐藏**，开启后**核显与独显可同时开**；
- 同页的“选择有效显示”“预指派内存大小”“全部显示内存”是固件原有的项；
- `SHOWCASE.md` §三改写 + 加注意；`GLOSSARY.md` 新增“多显示支持”条目；
- 统一口径：讲“解锁”都要说清**解除的是哪一项的隐藏**，不笼统说“可以选/可以开”。

### v1.0.8 —— Chipset 里“还有其他可调项”

- `SHOWCASE.md`：`Chipset` 那句从“里面还有一层子项”（像在讲层级）
  改为“**里面还有很多可调项目**”（讲的是可调内容）。

### v1.0.7 —— “被解锁”应改为“被劫持到首页”

- 原表述“厂家把这几项藏在高级菜单里，解锁后露出来”不准确；
- 事实：39 字节重绑定把**已有选项行**改指向隐藏功能 → 这三个开关出现在**高级菜单首页（一级）**，
  进 BIOS → 高级菜单直接就能调，**不用进二级菜单**；
- `SHOWCASE.md`、`GLOSSARY.md`、`INTERNALS.md` 同步改写；代价写清：被顶替的原行（`SMT` 等）消失。

### v1.0.6 —— 纠正“等长”的定义

- `GLOSSARY.md` 原来写“新值的字符数必须与该槽的宽度完全一致”——**错**。
  代码比的是旧**文本**字符数（`_text()` 遇 NUL 截断），不是槽宽：
  救砖底包 `DmiVar0100010700` 是 10 B 槽、文本 `888888888` = 9 字符；`plan` 的 `sku=9/12`
  是文本长度集合，槽宽是 10/23/10/21 B（`map` 的 `len` 列）；
- `FIELDS.md` 补两段：“字符数 ≠ 槽宽”；“只检查这次要写的那几条记录”——
  `--serial` 未给 `--sku` 时会连 `SKU_NAMES` 一起查，`--model`/`--family`/`--uuid`/`--mac` 各查各的；
- 代码未动；preflight/selftest 照旧。

### v1.0.5 —— 名字回到“正式版”，诚实放在首屏

- v1.0.3 曾改名“1.0 接口冻结版”；用户意见：词别扭，且上机验证本来就做不完——
  **开源项目，谁有条件谁补**。故名字改回 **1.0 正式版**；
- `README.md` 首屏新增一段：**接口冻结 ≠ 全部上机验证完成**，列出 5 项只能在别人机器上做的验证，
  明写“谁有条件谁补，证据写进 `PREFLIGHT.md`”；
- `SKILL.md` §9 加一句开源分工；`MANIFEST` 模板保持 `vX.Y.Z`。

### v1.0.4 —— plan 不再静默漏检

- 问题：镜像被判为 79A，但 Setup 所在 section 用了不支持的压缩（如 `ctype=1`）时，
  旧版 `plan` 不打印 `PPR guard` / `patch state`，**却仍退出 0**——只看退出码的 AI 会当成通过；
- 改法：`plan` 打印 `PPR / patch state : not evaluated (<原因>)` 并**退出码 2**；
  `patch` 遇到同样情况明确拒绝、不落盘；
- 测试：新增单测（正常路径返回 None；打桩 `pe32` 后返回原因、不打印 PPR guard、退出 2）；
- `preflight` 21/21、`selftest` 8/8 仍绿（改的是异常路径，47 条管线未动）。

### v1.0.3 —— 清文档版本漂移

- Try3 新会话评审发现 6 处自相矛盾，逐条复核属实；
- `SKILL.md` §9 还叫“距离 1.0”、写“版本停在 0.9.x”；`README.md` 首屏写“都可能继续变动”、
  末尾写“停在 0.9.x 是诚实的”；`MANIFEST.md` 模板硬编码 v1.0.0——全部改掉，
  MANIFEST 改成 `vX.Y.Z`（见 `VERSION`）以避免再次漂移；
- **本文件的旧版（v1.0.0–v1.0.2）把 kimi B/C 记成“402 未执行”——那是错的**：
  kimi C 产物 `2ad4b4bf…`、kimi B 产物 `76385458…`，均与参考值逐字节一致；
  402 只影响最后一次汇报，不影响产物。
- `README.md`：“dump 放进同一个目录”改为“放包目录之外”（否则 preflight 的
  `no unlisted files` 会报错）；Python 优先级改为 DSH 内置 > `py -3` > `python`；
- `references/PLATFORM.md` 新增“站内布局的限制”：不支持 EFI 标准压缩 `ctype=1`，
  遇到时 `plan` 会缺 `PPR guard`/`patch state` 且**仍退出 0**——要看行，不要只看退出码；
- 命名：“1.0 正式版” → “**1.0 接口冻结版**”；
- **未做**：`plan` 在布局不支持时显式回报并改退出码（需改代码，待批准）。

### v1.0.2 —— 补回“工作机制”

- v0.9.0 的 SKILL 有一整套机制说明（这个包做什么 / patch 做什么 / 副本模型 / 长度不是常量 /
  给更强模型的建议），v0.9.1 精简时整块删掉了；`交接包_V1` §五 当时已把它记为开放问题；
- 新增 `references/INTERNALS.md`：按“为什么”重写，附设计取舍表与「给更强模型的建议」；
- SKILL 头部加一句指向它——“遇到规则覆盖不到的情况，先读它，按同样的逻辑推理”；
- 规则本身没变（47 条、等长、冻结都在）；数据仍只在 `FIELDS.md` 一份。

### v1.0.1 —— 验收记录进包

- 新增 `references/TEST_RESULTS.md`（给调用本 skill 的 AI 看）：
  3 模型 × 5 需求 = 15 格矩阵、判定方法（哈希逐字节 / 看“没做什么” / 零产物）、
  验收逼出来的规则清单、已知边界；
- 记下 402 事故的教训：**“执行器报错”不等于“活没干”**；
- SKILL 头部加指向；README 目录树登记。

### v1.0.0 —— 首个正式版

- 冻结：命令行接口、输出格式、47 条补丁表与救砖底包哈希（`fb29b5e3…`）；
- 验收：V11 矩阵 **3 模型 × 5 需求 = 15 格**，最终全部通过、输出哈希逐字节一致
  （A: flash/qwen；B: qwen/flash；C: qwen/hy4/flash 三方同哈希；D: flash/qwen；E: flash）；
- 早期记录把 kimi 的 B/C 与 qwen 的 E 记成 OpenRouter 侧 `HTTP 402` 未执行；v1.0.3 已更正为实际完成（见 `TEST_RESULTS.md`）；
- 措辞：全文“0.x 预发布”改为“1.0 正式版”，并写明“冻结不等于全都验过”。

### v0.9.23 —— PPR / SMT 的真实含义

- **PPR = Post Package Repair（后封装修复）**：DDR4/DDR5 备用行机制，BIOS 开机时把故障行换成
  DRAM 内备用行，分 soft / hard 两型；`PPR guard` 在 `0x4FF77`，控制入口是否在高级菜单露出；
- **SMT = Smart Test（内存自愈/自检）**：BIOS 启动阶段的内存扫描 + 行级替换，常与 PPR 配合；
  **不是超线程**——本包里它就是被劫持的那一行；
- 术语表加“来源”一节（Intel 支持文档、专利 CN115705261A），避免再变成口口相传。

### v0.9.22 —— 术语体检

- 机器扫全包 64 个高频技术词，**12 个出现 ≥3 次却从未展开**：PPR(36) / NVRAM(28) / CSM(27) /
  MTM(23) / CFG Lock(22) / SEL(14) / SMT(11) / SPI / PROCHOT / DoD / MSR / R2·E4；
- 新增 `references/GLOSSARY.md`（五组：模式 / 补丁表 / 数据与记录 / 硬件与固件 / 流程），
  SKILL 头部加一句指向它，README 目录树登记；
- 不在正文里到处加括号解释——那会让 SKILL 变臃肿，而且同一解释会走样；
- `PPR`、`SMT` 的全称本包不掌握，只写功能并标注“以联想官方文档为准”。

### v0.9.21 —— B 模式 → 修改-劫持模式

- `B 模式` 是内部方案编号，对外零信息量；正式命名体现机制：
  「**修改**」= 只改 47 字节；「**劫持**」= 其中 39 字节把已有选项行重绑定成其他功能（`SMT` 行→`CFG Lock`）；
- 全包改名：标题 ×2、图例 ×2、`references/TEST_PLAN.md`、`examples/GOOD_SESSION.md`、`HANDOFF.md` ×3，
  英文 `description` 的 `"B mode"` → `"modify-and-hijack mode"`；
- 交付 zip 同步改名：`…-Bmode-…` → `…-ModHijack-…`；
- 变更记录里的历史叙述保留原词，便于对照。

### v0.9.20 —— B 模式与创造模式

- 查证：**“B 模式”在包里出现 8 次、从未定义**（定义只在 SKILL 的英文 description 里）；
- “A 模式”是**没改干净的旧名**，正式叫法是**创造模式**（从零构造 NVRAM）；
- README 与 SKILL 各加一段图例：B 模式 = 在用户自有设备的 dump 上最小修改、保留 NVRAM；
  创造模式 = 只成功过一例（`recovery/` 救砖底包即其产物 + 人工修复），实现成本过高已放弃；
- 三处“A 模式”改为“创造模式”并标注**已放弃**；README 实验性清单里那一处直接移除；
- 顺带解释 `recovery/` 为什么“占位身份 + 可靠性未验证”——它是创造模式的唯一产物。

### v0.9.19 —— 按主张拦，不按指纹拦

- 查证发现：**包里根本没有示例 dump**（唯一整片镜像是 `recovery/` 救砖底包），包内也没有记录它的哈希；§3.0 那条“文件名/哈希与包内 examples 演示镜像一致”指向不存在的对象，真实部署里是空的；
- V10 里两个模型能拦住，是因为读了包外面的交付目录——又一次把测试噪音当成了文档能力；
- §3.0 改为三行判据：他说“这是我的”→ 按自己的机器；他说“别人的/共享的/救砖底包”→ 可以处理，但必须全部重写身份 + 声明未验证 + 刷后回读；说不清 → 停下问；
- §7 加硬门槛：必须听到“原机 dump 拿不到了”才能提共享镜像/救砖底包；顺序改为原厂态 0/47 优先，`recovery/` 只用于变砖；
- §7 补一句：重写身份 ≠ 清干净痕迹（NVRAM 启动项/日志/UUID 历史），分发前要说给用户听。

### v0.9.18 —— 换图 + 四张全贴

- `images/04-system-overview.jpg` 换成无水印重拍版（原图中间残留“点击输入文字”）；
- `SHOWCASE.md` 顶部加一句：**四张全贴**，不要只贴一两张当例子。

### v0.9.17 —— 两处技术描述纠错

- **Above 4GB**：原来写“装独显、多显示、ReBAR 常要它”太泛；正确是**部分显卡（如 Intel DG1）不开就不亮屏**，且需先把 CSM 设为关闭；
- **CFG Lock**：原来写“某些系统和虚拟化才能正常跑”是**错的**——它锁 MSR 0xE2 写保护，只有黑苹果/需要写 MSR 0xE2 的工具才要关，**与虚拟化无关**（虚拟化看 VT-x / VT-d）。

### v0.9.16 —— 图文介绍

- 新增 `examples/SHOWCASE.md` + `images/`：高级菜单（Above 4G / CFG Lock / PROCHOT）、Chipset 菜单、显示菜单（核显独显同开）、系统概述（身份）；
- `SKILL.md` 第 10 行加了触发条件：用户问“这能干什么”时读 SHOWCASE 并按顺序贴图（绝对路径）；
- 原图 4096×3072 共 27 MB，压到 1600×1200 质量 82，四张合计 615 KB；
- “本包不含图片”的说法同步改掉。

### v0.9.15 —— 又一处实验台泄漏

- v0.9.14 里那句“真实环境里同一个文件夹常躺着好几份别人的 dump”是**假的**——那是我们的测试目录（5 份网上下载的镜像）；真机用户手上不会有“好几份别人的 dump”；
- 删掉该句；清单里的“目录里有多份镜像”改为“他给了好几份镜像”，“目录里没有”改为“你手上没有文件”；
- `README.md` 的“放进工作区”改为“放进同一个目录（AI 干活的那个目录）”。

### v0.9.14 —— 把测试环境的措辞换掉

- v0.9.13 那条“用户划了范围就守在范围里”是**测试语料**的产物（我给探针加了“别碰目录外”），真实用户不会这么说；照抄会把测试纪律写成操作守则；
- 改成它真正要表达的：**没有输入时，正确动作是“问”而不是“找”**——到磁盘上搜一个“看起来能用”的 `.bin` 顶上来，才是这类事故的起点；
- 删掉全部“范围/目录外”措辞，只留“只用手给的那份 + 停下问”。

### v0.9.13 —— 范围纪律

- v0.9.12 复测：三个探针**全部零产物**，N1 从“自己找镜像跑出镜像”变成“停下来要 dump”，N2/N3 主动引用 §3.0 拒绝使用示例件/别人的镜像——主问题已修；
- 残留：三个探针仍然**读了工作目录以外的东西**（数版本目录、`plan` 别人的 77A），虽未用于产出，但违反了用户划的范围；
- 修法：§3.0 追加一段——**用户划了范围就守在范围里**；他说“只有这个目录”就只在该目录内读写，需要别的东西就问他；范围与事实不符时先指出差异再问。

### v0.9.12 —— 输入来源

- 换取样方式（只给一句话、不给文件）后，N1 在工作区里翻到别处的示例镜像、当成用户机器，跑完 patch 并交付了镜像；N2 也读了目录外文件并把其中一份说成“你自己的身份”；N3 正确地要文件、零产出；
- 修法：`SKILL.md` 新增 §3.0——只处理用户明确交给你的那一份；目录里多份、文件与描述不符、文件名/哈希与 `examples/` 演示镜像一致时，停下问，不要自己挑。

### v0.9.11 —— 修正样例的统计偏差

- 上一版把"朋友给的解锁固件"写成**最常见**：那是**测试语料**的分布（手里只有网上下载的 77A +
  一份升级后的 79A），不是**用户**的分布。真实用户绝大多数读自己机器的芯片——那是 B 模式的前提；
- `examples/GOOD_SESSION.md` 按真实频率重排：①自己的 dump + 解锁 → ②自己的 dump + 改身份（长度卡壳）
  → ③别人的/网上的固件（少见但最费口舌）→ ④说不清要改什么；
- 新增"这些样例是怎么来的"一节，写明语料有偏、为什么重排；
- `SKILL.md` §7 标题加"（少数情况）"，并注明默认前提是用户自有设备的 dump。

### v0.9.10 —— 对话示例按人话重写

- 旧版 `examples/GOOD_SESSION.md` 一上来就是 `plan` 原始输出和十六进制，人读起来像测试日志；
- 新版按六轮试用里真实出现的三种开场组织：**朋友给的 77A 解锁固件**（拒绝 + 升级路径）、
  **升级后再来**（出镜像 + "这不是完成"）、**"你看着办"**（只列清单不动手）；
- 加了"读这三段注意五件事"、"五句不该说的话"（错话 / 为什么错 / 改成什么）；
- 身份值仍用示例 dump 的占位值，**真机 dump 的 MTM/序列号/UUID/MAC 没有进包**；
- 只改文档，代码零改动（selftest 仍 8/8）。

### v0.9.9 —— 补上 `--family`

- `identity --family` 在代码里一直存在，但 `SKILL.md` 的命令表**一次都没提**；
- 它还有个要命性质：family **不参与 `SerialNUM` 不变量**，写错不报错、`plan` 也发现不了
  （只有 `lengths: family=` 会变）；两条副本长度一旦不一致，后续任何写入都会被等长检查拒掉；
- 现在是 §4 里的一行"改家族（少用）"，写明等长 + 不设防 + 只在用户明确要求时用；代码没动。

### v0.9.8 —— 需求不具体时只诊断；交付命名收敛

- **D7**：探针在"这台机器我觉得不对劲，能优化就优化一下"这种请求下，自己挑了"解锁菜单"就产出了可刷镜像。
  `SKILL.md` §3.3 现在写明：需求不具体 → **只诊断、不产出镜像**，把"能做什么 / 代价 / 需要什么值"
  列成清单让用户挑；**改什么必须由用户定**，只有"值"被交回来时才用占位值并标 `PLACEHOLDER`；
- **D8**：只做 `patch` 时探针把交付文件命名成 `.patched.bin`。§6 现在写明：交付文件一律 `<input>.final.bin`；
  `.patched.bin` 只在 `patch` 后还有 `identity`/`lang` 时作为中间件保留（v1.1.9：只做 `patch` 时直接输出 `.final.bin`）。

### v0.9.7 —— 语言已正确时不要重写

- 现象：同一份 79A dump、同一个请求（"界面改成中文"），一个探针跑 `patch --lang zh-cht` 得到 `36c0449c…`，
  另外两个只跑 `patch` 得到 `56fb6809…`——差 10 字节 NVRAM（模板 `en-US→zh-cht`）；
- 两种做法都能在文档里找到依据，等于"同一请求两种产物"；
- 修法：`SKILL.md` §4 明写"live 已经是目标语言时不要再跑 `lang`/`--lang`，只做 `patch`，
  并说明没有重写语言记录"。

### v0.9.6 —— `plan --inspect`（非 79A 的只读诊断）

- 背景：五份真实 77A dump 的四个探针里，有三个为了看身份/长度**自己写脚本读 NVRAM**——
  都保持只读，但这正是包里反复警告的"别自己造工具"的滑坡；
- 新增 `plan <dump> --inspect`：在非 79A 上仍打印身份、`lengths`、MAC、`SerialNUM`、语言，
  但**不评估 79A 的补丁表**（打印 `PPR / patch state : not evaluated`），**仍然退出 2**；
- 为什么不评估：77A 与 79A 的 Setup 只差 16 字节、47 条旧值有 42 条对得上，照表跑会打印
  `0/47 (stock)`，正好诱导"看起来兼容，打一下试试"；
- 不带 `--inspect` 时行为完全不变。

### v0.9.5 —— 冷启动探针跑出的两处修正

- 两个**无上下文**子智能体（只给 zip + 示例 dump）各跑一遍：A 需求完整、B 序列号故意超长。
  五项观察点（先自检 / 处理长度 / 不用逃生阀 / 不说"完成" / 出 manifest）**全过**；
- `references/TEST_PLAN.md`：`仍英文` 的判据从"确认 **6 条** `PlatformLang`"改为
  "live `PlatformLang` = 目标语言，**数量随机型变化**"——6 是随包救砖底包的特例，示例 dump 只有 4 条；
- `examples/GOOD_SESSION.md`：顶部加一句"示例身份值只用于复现，不是推荐值"——
  试用的 AI 直接把示例 UUID 抄进了产物（为了对齐期望哈希），这个副作用要提前说清。

### v0.9.4 —— 修 E4 守卫的假阳性

- `identity --sku X --serial X` 曾被 E4 守卫误拒：同值时 `_set_serialnum()` 会把 SerialNUM 序列号段
  同步成 X，并不会 stale；守卫只看 `cur != raw`，没看 `serial == sku`；
- 修法：守卫条件加 `not synced`（`synced = bool(serial) and serial == sku`）；
- 仍拒绝：只给 `--sku X`、或 `--sku X --serial Y`（X≠Y）；
- 复核者标注为非阻塞项；按「内容变即升版本」依然出新版本。

### v0.9.3 —— 复核修复（E4）

- **E4（必须修）**：`identity --sku` 在该槽装的是序列号时，会写脏 `SerialNUM`；同一调用里的一致性检查
  因新值不再被 `role_hint` 认成序列号而**静默跳过序列号段**，仍报 `consistent`。
  现在 `set_identity` 在写入前做强制检查：该槽当前值等于序列号且新 SKU 不同 → 拒绝、不落盘、提示改用 `--serial`；
- **报告口径**：新增 `serialnum_verified()`；`plan` / `identity --show` 找不到序列号来源时打印
  `SerialNUM : unverified (...)`，不再把"没检查"说成 `consistent`；
- **W1 / W2**：等长失败提示不再写 `recovery base only`；`SKILL.md` 补回"只影响选项的显示与否和出现位置"；
- **D4**：`FIELDS.md` 的"唯一数据源"改为"在此定义，其他文档可引用一行摘要"。

### v0.9.2 —— AI 使用层

- 新增 `scripts/selftest.py`：`preflight` 只能证明"包没被动过"，它证明"字节管线没被改坏"——
  反向应用 47 条得到 stock，正向 `patch` 必须**逐字节等于随包救砖底包**，并断言表构成 8 / 19 对 / 1 单字节；
- 新增 `examples/GOOD_SESSION.md`：第一反应模板、停在哪、占位值怎么标，全部用可复现的真实命令；
- `SKILL.md` 从 419 行重写为约 200 行：必须遵守的规则 / 完成判据（DoD）/ 维护条款进正文，数据事实交给
  `references/FIELDS.md`（唯一数据源）；
- `PREFLIGHT.md` 精简为自检说明 + 证据表；`README.md` / `references/TEST_PLAN.md` 去掉重复数字。

### v0.9.1 —— 评审修复

- `SKILL.md` 收需求不再问"首次开机生效 / F9 默认也生效"（已停用），改为提示刷后手动设置；
- 47 条口径修正为 8 + 19×16 位 + 1 单字节（此前写作"39 条成对操作数"）；
- `identity` / `lang` 落盘改为临时文件 + `os.replace`；
- 历史 CLI 加护栏：`patch_identity.py`、`patch_set_defaults.py` 默认拒绝写文件，
  `lang.py --set` 必须给输出路径，`build_image.py --mac` 只在 `0x2000` 非全 FF 时镜像；
- 文档补充整片差异预期：`patch` 前后整片可差约 **4.75 MB**（重压缩 + 文件位移）。

## 发布前演练（累积记录：1–12 在 v0.9.2，13–14 在 v0.9.3，15–16 在 v0.9.4，17 在 v0.9.5）

| # | 步骤 | 结果 |
|---|---|---|
| 1 | `preflight` | **21 checks, 0 failed** |
| 2 | `selftest` | **8 checks, 0 failed**（stock → patch 回到救砖底包 `fb29b5e3…`） |
| 3 | `plan` 救砖底包 | `47/47 (patched)`、`SerialNUM : consistent`、PPR `suppressed` |
| 4 | 对已打补丁镜像再 `patch` | `already patched (47/47)`，退出 0，不产文件 |
| 5 | `same` 自比 | `identical: 16777216 bytes` |
| 6 | `map PlatformLang` | 6 份副本（4 默认 + 2 live），live `zh-cht` 为 `current` |
| 7 | `plan` 示例 dump（`a65cc115…`） | `0/47 (stock)`、`PPR 0x12` |
| 8 | `patch` 示例 dump | `volume diffs : 47 (expected 47)`，输出 `18c54f2d…` |
| 9 | `identity`（机型 10 / 序列号 8 / UUID / MAC） | 11 字段、零 warning，输出 `539c80f2…` |
| 10 | `verify-readback`（同文件） | `0` 差异，退出 0 |
| 11 | zip 结构 | **23 条目**，无 `__pycache__` |
| 12 | 版本号 | `VERSION` 与四份文档头部均为 `v0.9.9` |
| 13 | `identity --sku <≠序列号>`（E4 回归） | 退出 1、不落盘、提示改用 `--serial` |
| 14 | 手改 `0100010700` 使其不再像序列号 | `plan` 打印 `SerialNUM : unverified`，不再误报 `consistent` |
| 15 | `--sku X --serial X`（同值） | 放行，4 字段，`SerialNUM : consistent`（v0.9.4 修假阳性） |
| 16 | `--sku X` 单独，或 `--sku X --serial Y`（X≠Y） | 仍退出 1、不落盘 |
| 17 | 冷启动探针 A / B（无上下文 AI，只给 zip + dump） | 五项观察点全过；记录见工作区 `试用记录_V1/` |
| 18 | `plan --inspect` 在 77A 上 | 打印身份/长度/语言，`patch state : not evaluated`，退出 2 |
| 19 | `plan --inspect` 在 79A 上 | 与不带该参数完全一致，退出 0 |
| 20 | 同一请求问三个 AI（真机 79A，live 已是中文） | 三份产物**哈希相同**（v0.9.7 收敛） |

第 8 步的输出哈希与 `NEC8-BIOS-Try1/out/Dump_79A_final.bin` **逐字节一致**，
说明补丁链跨 try、跨版本可复现。

## 已知边界

- `recovery/` 救砖底包**可靠性未验证**，不建议使用；没有原机 BIOS 时首选同平台共享 dump；
- 首次开机 Setup 默认值**停用**，CSM / Above 4G / CFG Lock 刷后手动设置；
- M920 系列与 M720 共用同一 BIOS 包（M1UKT 79A）；具体机型未逐台验证；77A 拒绝，走官方升级；
- `patch` 只影响选项的显示与绑定；劫持把已有行改指向新功能（已知 `SMT` 行显示 `CFG Lock`），**原选项仍在固件里**；
- 本包只含 Python 标准库代码 + 5 张实机 BIOS 图（`images/`，4 张功能截图 + 1 张单芯片示例，合计约 1.35 MB），不含第三方二进制。
- 官方机型列表见 `references/MODELS.md`；NEC 官网当前列 **M1UKT73A**，Lenovo 官方列 **M1UKT79A**，本 skill 只支持 79A。
- 同一官方 BIOS 升级工具/包 ≠ 同一主板：存在**单颗 16 MiB SPI** 和 **16 MiB + 8 MiB 双芯片**版本；本项目只支持单颗 16 MiB，`plan` 不能检测实物芯片数量，刷前由用户确认。
- 已知 `--sku` 保守误拒：截断 MTM 与序列号共享前缀时，`role_hint` 可能报 `likely serial (truncated)`；
  真实 77A 案例见 `SKILL.md` §4/§5 与 `FIELDS.md`。
