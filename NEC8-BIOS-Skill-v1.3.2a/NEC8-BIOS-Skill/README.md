# NEC8 BIOS Skill — 修改-劫持模式

> **三种称呼，别混起来：**
> **修改-劫持模式**（本包）——默认以用户自有设备的整片 dump 为基础做最小修改，**保留原 NVRAM、分区表和其余结构**；来源明确的共享 dump 和 §7 的救砖底包按对应章节处理；
> 「修改」指只改 47 个字节；「劫持」指其中 39 字节是把已有选项行**重绑定**成其他功能（如 `SMT` 行变成 `CFG Lock`）；
> **创造模式**——从零构造 NVRAM。只成功过一例（包内 `recovery/` 救砖底包就是它生成、再人工修复的；人工修复后可点亮，只在一台机器上测试过，未验证其稳定性），
> 因实现成本过高已放弃，本包不提供。
> **研发模式**——另一个独立包 `BIOS-Skill-Forge`；用于为新平台/新版本/新硬件形态研发新的专用 skill，不直接修改本包，也不刷写。

> 作者：@Steel_Cry
> 构建/测试模型：**DeepSeek V4.1-Flash-1017**（v1.1.0 基线）；**DeepSeek V4.1-Flash-1214**（v1.1.1–v1.3.2a 维护）
> 包版本：**v1.3.2a**（2026-12-30）

**v1.3.2a = 发布版；代码和文档内容与 v1.3.1g 相同，只更新发布元数据。包含 SerialNUM 来源/写入修正、P1 规则统一、剩余 P2 收尾；输出格式沿用 v1.3.1f 的 `lengths` 变化（新增 `serial_other`，`serial` 是本次写入目标）。不等于全部上机验证完成。**

**兼容的是命令行参数和 47 条偏移表；`lengths` 输出自 v1.3.1f 起有上述变化。尚未完成的是上机验证**——
下面这些只能在别人的机器上做，作者一个人做不完：

- `identity` 全链路（改新值 → 刷入 → 读回）上机；
- 39 字节重绑定逐项核对语义（目前只有 `Above 4G` 有 DG1 实测）；
- `recovery/` 救砖底包在第二台机器上点亮并稳定；
- `map` 的"哪份生效"用固件实测；
- 法语入口、77A/73A/双芯片兼容声明。

**这是个开源项目：谁有条件，谁补。** 证据状态见 `PREFLIGHT.md`，缺口清单见 `SKILL.md` §9。欢迎有能力者 FORK 本项目。
在你补上之前，把它当成"流程与工具链已验证、部分功能待上机"——**不要外推到来源不明的 dump**。

给 AI 用的工具包：默认在用户自有设备的 NEC8 / ThinkCentre M720q（M1UKT 79A，单颗 16 MiB SPI）dump 上做最小修改；来源明确的共享 dump 和 §7 的救砖底包按对应章节处理。M920 系列与 M720 共用同一个 BIOS 包（M1UKT 79A）——**部分 M920 系列机型可能也适用**（未逐台验证）。

**同一官方 BIOS 升级工具/包 ≠ 同一主板。** NEC/Lenovo 这些机型共用的是官方 BIOS 升级工具/包（M1UKT 系列），但实际主板有**单颗 16 MiB SPI** 和 **16 MiB + 8 MiB 双芯片**两种版本。本项目使用编程器整片读写，**只支持单颗 16 MiB 的版本**；16+8 双芯片不适用。`plan` 只检查镜像，不能证明实物芯片数量；刷前必须由用户确认是单颗 16 MiB SPI。
用户一旦表示要用本 skill，AI 必须在**第一条回复**就要求确认机器型号/BIOS 版本和芯片数量，并把单芯片示例图 `images/05-single-16m-chip.jpg` 发给用户（不等 dump）。

**除 `recovery/` 的救砖底包外，不含任何用户/机器的唯一标识或私密 NVRAM 数据**（序列号、UUID、MAC、OA3 key、SSID、账号、日志等）。公开渠道可查的机型、型号族和配置型番（如 NEC Mate 的 `MKM21/C-4`、`PC-MKM21CZG4`，Lenovo 的 ThinkCentre M720q）不属于私密数据，可作为兼容性说明/示例引用并注明来源（见 `references/MODELS.md`）。`recovery/` 内是随包附带的 79A 救砖底包（含原机启动项/SEL，均不敏感；仅同固件版本使用），**可自由公开传播，不设限制**；但救砖底包**可靠性未验证**，只作最后手段。只要求同一个局域网里不要有两台机器用同一个 MAC。

## 研发模式（何时切换）

本包只做**修改-劫持模式**。遇到以下情况，停下说明；旧版本先按 `SKILL.md` §7.1 确认厂商官方升级，其余情况再询问用户是否改用研发模式（`BIOS-Skill-Forge`）。不要自行研究或自动切换：

- 目标不是已验证的 NEC8 / M720q / M920 单颗 16 MiB、M1UKT 79A 路径（例如 77A/73A/67A、16+8 双芯片、其他 BIOS 家族、不同压缩/布局）；
- 用户想为新机型/新版本/新硬件形态建立新的专用 skill；
- 需求超出 47 条表/命令，需要新的可见性、绑定、身份、语言或结构研究；
- 用户问"能不能泛化到另一台机器/另一个型号"。

正常 NEC8 的菜单/语言/身份/回读任务**不调用研发模式**；`plan` 拒绝、未知或布局不支持时也先停，不要把"研发"当绕过门禁。旧版本先确认**厂商自己的**官方升级是否真的提供 79A：Lenovo 77A 可按 Lenovo 官方升级到 79A 后重读；NEC 官方当前列 73A，不能套用 Lenovo 79A 升级。只有在用户明确要求旧版专用支持时才询问研发模式。研发模式是独立元技能包，不直接改/刷写本包，不把研究结果直接并回 47 条表。完整条件和边界见 `SKILL.md` §7.1。

## 复核/重建时的 IFR（正常使用不需要）

正常 NEC8 的 `plan/patch/identity/lang` 不需要 IFR。只有用户明确要求复核 47 条表、核对 IFR 证据或重建可见性/绑定时才用：

1. 用本包 `tools/ffsdiff.py` 找/导出 Setup：
   ```text
   python tools/ffsdiff.py <dump> --list
   python tools/ffsdiff.py <dump> --extract-pe32 <Setup GUID> -o setup.pe32
   ```
   （PE32 不行时用 `--extract-ffs`）；
2. IFR 提取器不在本包内；官方下载、版本、SHA256、实际命令和 sidecar 输出规则见研发模式 `BIOS-Skill-Forge` 的 `references/IFR.md`；
3. 当前环境没有研发模式包时停下问用户，不要凭记忆猜下载地址/offset，也不要把没有 IFR 当成拒绝正常修改的理由。

## 前置条件

- Python **≥ 3.8**，仅标准库（`lzma/json/uuid/hashlib/struct`）；
- 解释器优先级：**DSH 内置 Python 的绝对路径** > `py -3` > `python`。
  Windows 上 `python` 常是 Microsoft Store 存根，`py -3` 有时也是失效的壳——两者都要先试一下；
- 三者都不可用时**停下问用户**，不要换解释器硬跑，也不要改脚本去适配；
- 编程器能整片读/写/回读；
- 确认是 **79A 单芯片 16 MiB**。

## 用户怎么用

1. 解压本包；
2. 读 `README.md` / `HANDOFF.md`；
3. 对 AI 说：“用这个 Skill”；AI 的第一条回复会先要求你确认机器型号、BIOS 版本和芯片数量，并发 `images/05-single-16m-chip.jpg`。
   确认是 **79A 单颗 16 MiB SPI** 后再继续；**16+8 双芯片不合适，明显不是 79A 也先停**；
4. 把**自己的整片 dump** 放在**包目录之外**（另建一个文件夹即可），然后把路径告诉 AI；
   **不要放进包目录**——`preflight` 的 `no unlisted files` 会把包目录里的额外文件判为异常，
   那会让自检失败，看起来像包坏了；
5. 告诉 AI“已确认机型和单颗 16 MiB”，再让 AI 跑 preflight 和 plan；
6. 只有用户负责编程器刷写；AI 不自动刷；
7. 刷完后首次开机进 BIOS 设置 CSM / Above 4G / CFG Lock：联想和 NEC 的进 BIOS 方式不同，**开机时同时按 F1、F2** 确保进入。

## 快速开始

```bash
python scripts/preflight.py        # 先自检；失败必须停
python scripts/bioskit.py same read1.bin read2.bin   # 两次读取是否一致
python scripts/bioskit.py plan my_dump.bin
python scripts/bioskit.py map my_dump.bin PlatformLang
# 仅当镜像未打满 47/47、且 live 不是目标语言（或无 live）时，才把 --lang 并入 patch
python scripts/bioskit.py patch my_dump.bin my_dump.patched.bin --lang zh-cht
python scripts/bioskit.py identity my_dump.patched.bin my_dump.final.bin --serial ... --mac ...
# --uuid auto 是随机 v4、不可复现；只有用户明确要求改 UUID 时才加
python scripts/bioskit.py verify-readback final.bin readback.bin
python scripts/bioskit.py plan readback.bin   # 身份/语言是否生效；verify-readback 只查 NVRAM 外
```

## 目录

```
SKILL.md                  AI 操作说明（先读这个）
examples/GOOD_SESSION.md  一次正确交互全文 + 反例（比规则更快对齐行为）
examples/SHOWCASE.md      图文介绍：解锁后能看到什么、能改什么（配合 images/）
references/GLOSSARY.md    术语表：PPR / SMT / CSM / MTM / SEL / DoD 等
references/TEST_RESULTS.md AI 验收记录：3 模型 × 5 需求矩阵、怎么判的、已知边界
references/CLAIMS.md       断言清单：每条话的证据等级（真机/离线/代码/官方/未验证/继承未查）
references/INTERNALS.md    工作机制：这个包做什么、为什么、规则没覆盖时怎么推理
references/MODELS.md       NEC / Lenovo 官方公开机型列表与版本差异
images/                   5 张实机 BIOS 图（4 张功能截图 + 1 张单芯片示例，合计约 1.35 MB）
HANDOFF.md                交接/验收说明
PREFLIGHT.md              装载后先做自检 + 证据等级
VERSION                   包版本/模型/日期
LICENSE                   许可证（CC BY-NC-SA 4.0，随包分发）
scripts/preflight.py      包完整性/关键不变量自检（21 项）
scripts/regress.py        CLI 门槛回归：非 79A / 79A Setup 不可读 都必须退出 2；截断序列号 `--sku`、已打补丁 `--lang` 必须拒绝；OEM hint 正/反向；SerialNUM 来源与例外开关、混合字段写入、显式 `--overwrite-mtm`、写完失去来源拒绝（36 项）
scripts/selftest.py       深度自检：反向→正向必须回到救砖底包哈希（8 项）
scripts/bioskit.py        统一 CLI
tools/                    NVRAM/IFR/语言/重建工具（部分历史 CLI 默认拒写；详见安全边界）
patch/setup_v15.json      47 条菜单 + PPR
templates/MANIFEST.md     交付 manifest 模板
recovery/                 79A 救砖底包（最后手段，可靠性未知）
references/               平台、字段、测试
```

## 能做什么（人话版）

一句话：**在你自己机器的 BIOS 备份上改 47 个字节**——不换固件，也不给固件加新功能。

这里的 47 是 **Setup 模块解压后的差异数**，不是整片镜像只有 47 字节不同。固件卷会被 LZMA 重压缩、后续文件会位移，整片哈希和字节差异数会大得多；验收看 `volume diffs : 47` 和工具的不变量，不要用整片哈希/整片 diff 数证明。

**打上菜单补丁后，你能用上的：**（这条补丁 = 7 条解锁 + 1 条重新隐藏 PPR + 39 字节劫持，三件事一次做完）

> 分工：**劫持**负责把这三个功能绑到可见行上（放在高级菜单首页）；**解锁**负责把原来的隐藏菜单/项放出来。
> 按原理，不解锁也能靠劫持调到它们——本包没试过单独走那条。

- **高级菜单首页会多出三个开关**：
  - `Above 4GB MMIO` —— 部分显卡（例如 Intel DG1）不开它就不亮屏；要 **CSM=关闭** 且 **Above 4G=开启** 才生效，缺一不可；
  - `CFG Lock` —— 锁的是 CPU 里 MSR 0xE2 的写保护；黑苹果、以及需要写这个寄存器的功耗工具才用得上，跟虚拟化无关；
  - `Bi-directional PROCHOT#` —— 温度墙相关。
- **显示菜单里的「多显示支持」解除隐藏** —— 打开后核显和独显可以同时输出。
- **换界面语言** —— 中文（已验证；无 live 记录、只改 StdDefaults 模板的情况也已真机复测）、英文；法语是内建的、按实验性算；其他语言没试过。联想机型本就能够显示中文，NEC 机型原版 BIOS 只有英语；因此改中文不是所有机型的必选项。

**顺带露出来、但对你没用的（两个 PPR 相关项）：**

- `SMT`（SMT PPR / 内存自愈那一项）—— 被 `CFG Lock` **借用**的那一行；**原选项仍在固件里，没有删掉**；
- `Lenovo DRAM PPR Tool`（含 PPR Tool Operation Mode）—— 被补丁**重新隐藏**，不会出现在菜单里。

两项都是给产线/售后做内存行修复（Post Package Repair）用的，**普通用户完全用不上**。

**代价（要提前知道）：**

- 那三个开关不是新功能，是**重绑定**：借用了原来三行的位置（比如 `SMT` 行现在显示 `CFG Lock`）——**原选项没有删掉**；
- **CSM 开着时 `Above 4G` 即使仍可改也不生效** —— 必须手动把 CSM 设为关闭，并把 Above 4G 设为开启，缺一不可；不要按菜单是否可改/置灰判断。

**改身份**：机型 / 序列号 / UUID / MAC —— **等长替换**（新值必须和原来一样长），否则整次拒绝。改序列号时只写识别出的序列号来源（通常是 `DmiVar0100010700`）和 SerialNUM；值不同的其他旧身份槽保持不动。`--overwrite-mtm` 是显式例外，只额外把 `0100010700` 加入目标，仍受等长/授权约束。

**辅助工具**：`plan` 看现状、`map` 看哪份设置生效、`same` 比较两次读取、`verify-readback` 回读校验。

**做不到**：首次开机自动写入（未实现，测试两次均未成功；刷完手动在 BIOS 里设）、77A/73A/67A 等旧固件、双芯片、创造模式；
没有原机 dump 时只能先找**同平台**的共享镜像，`recovery/` 救砖底包是最后手段（实验性 + 人工修复，可点亮；仅一台机器测试过，未验证稳定性）。
机器能正常开机时，不要仅因没有备份就刷未验证的 recovery；先找同平台共享 dump，或保持不动。无论走共享 dump 还是 recovery，刷前都必须先对当前芯片做整片读取并保存，否则没有可保证的回滚基线。

**首次开机自动写入未实现**（测试两次均未成功）：刷写不会改变已有设置（例如 CSM）；刷完后仍需在 BIOS 里确认/设置 **CSM=关闭**、**Above 4G=开启**，CFG Lock 按需（进 BIOS：联想和 NEC 方式不同，开机时同时按 F1、F2 确保进入）。

**实验性/不承诺**：法语（内建，曾被菜单 bug 露出）、首次开机自动写入（未实现）、77A/73A/67A、双芯片、recovery 跨机型/跨版本通用性。**`--language-menu` 已禁用**（会让语言回跳英文）。其他语言未确认。详见 `SKILL.md` 末尾。

MAC 不提供 `auto`；需要随机 MAC 时由 AI 生成显式值。同一个 MAC 不要出现在同一局域网的两台机器上。

## 平台

- NEC8 / M720q 大概率可互刷；
- M920 系列与 M720 共用同一个 BIOS 包（M1UKT 79A）；**具体机型未逐台验证**——不要直接刷 NEC8/M720q 的 recovery/整片镜像，先用自己的 dump 验证；
- 平台按**固件版本**判定：79A 才支持；
- 77A 是旧版本：Lenovo 可按 Lenovo 官方升级到 79A 后再 dump；没有 77A 专用补丁。NEC 官方当前列 73A，不能套用 Lenovo 的 79A 升级路径；
- `plan` 的 `OEM hint` 只是线索：model/serial 以 `PC-M` 开头或 family=`MATE` 时显示 `possibly NEC`，请用户确认并对照 `references/MODELS.md`；没显示也不代表一定是 Lenovo。
- `platform` 打印的 `nec8-79a` 是固件族标签，不是厂商判定；联想 M720q/M920/P330 Tiny 等使用同一 79A 固件的机型也会输出这个值。

## 安全边界

- 只支持 79A 单芯片 16 MiB；77A/73A/67A/未知/**16+8 双芯片**拒绝；`plan` 不能检测实物芯片数，刷前由用户确认；
- 只能编程器整片刷写；不碰 ME/descriptor/微码；
- `identity --serial` 不会静默覆盖像真实 MTM 的 `0100010700`；有 warning 默认不写文件；
- 救砖底包可自由公开传播；只要求**同一局域网**内不出现两台同 MAC 的机器。UUID/序列号重复可能造成身份冲突，建议每台各自生成；工具**不自动检测或打印**这类重复警告，需 AI/用户自行提醒；
- AI 只执行你**明确要求**的修改；模板/语言不一致之类的发现只报告，不自行“修复”；
- `identity` 只做**等长替换**：长度从 dump 解析，新值必须等长；不等长直接拒绝（`--allow-partial` 不放宽）。`--serial` 只写识别出的序列号来源及 SerialNUM，不碰值不同的其他旧身份槽（显式 `--overwrite-mtm` 除外，只额外加入 `0100010700`）。改序列号后若无法保留完整来源检查，命令拒绝落盘；
- `--allow-unequal-length` 只有在**用户明确要求**放弃等长检查时才用；AI 不得在用户未提出时推荐或默认使用；
- `SerialNUM == 机型 + 序列号` 只适用于 Lenovo 机型（M720q/M920 等）；NEC 没有固件约束，但本版工具对所有机型做统一数据校验。`--allow-serialnum-mismatch` 只放行具体 SerialNUM 值不一致，且用户须先确认要写入的机型和序列号正确、再接受这一具体不一致；来源须能独立识别，来源矛盾、找不到来源或布局未知不能绕过。授权记入 manifest；
- 刷前必须**对当前芯片整片读取并保存**，刷后必须回读；这份“刷前整片读取”才是回滚基线（§7 的共享 dump / recovery 之前也要做）；`verify-readback` 只证明 NVRAM 外一致，身份/语言用 `plan <回读>` 再核对；
- `patch` 已 47/47 且带 `--lang` / `--language-menu` 时明确失败、不产文件；改语言用 `lang`；输出路径比较包含 Windows 大小写别名/硬链接；
- 已知保守误拒：截断 MTM 与序列号共享前缀时，`0100010700` 可能被 `role_hint` 判成 `likely serial (truncated)`，`--sku` 拒绝（真实 77A model `PC-MKM21CZG4`）；见 `SKILL.md` §4/§5 与 `FIELDS.md`；
- `tools/` 里的历史 CLI：`patch_identity.py` / `patch_set_defaults.py` 默认拒绝写文件；`lang.py --set` 必须给输出路径；`build_image.py` 会写文件。不要用它们绕开 `bioskit` 的等长替换和 SerialNUM 校验。
- 自主权与例外见 `SKILL.md` §1.1：只读检查、读文档、联网查资料、列方案和风险不需要逐条批准；`--allow-unequal-length`、`--allow-partial`、`--overwrite-mtm`、`--allow-serialnum-mismatch` 等放宽开关只在用户明确要求时使用；正常任务不得改包内代码、47 条表或校验和绕过检查，改代码走 §8；不得伪造证据或图片。

## 状态

- 真机验证：菜单/PPR/中文/UUID/当前机器的身份读取与原样保存；
- 离线验证：`identity` 新代码、`patch` 部分已打/已打、`plan`、`verify-readback`；
- 首次开机自动写入：未实现（测试两次均未成功），刷后手动。

## 当前版本还欠什么

命令行参数与 47 条偏移表自 v1.0.22 起保持兼容；下面这些是**上机验证**还欠的证据（对照 `PREFLIGHT.md` 的证据表）：

1. `identity` 全链路上机：改一组新机型/序列号/UUID/MAC → 刷入 → 回读 → BIOS 显示正确
   （现在只有离线验证，加上"当前身份可原样保存"）；
2. 39 字节重绑定逐项上机核对语义（现在只有 `Above 4G` 有 DG1 实测）；
3. `recovery/` 救砖底包在第二台机器上点亮并稳定（目前只在第一台机器单次点亮；第二台机器从未验证，作者自己标"可靠性未验证"）；
4. `map` 的"哪份生效"从日志链推断改为固件实测；
5. 法语入口稳定（现在是菜单 bug 露出的内建功能）；
6. 77A / 73A / 双芯片：维持"拒绝"，并写成明确的兼容性声明。

**已确认未实现**：首次开机自动写入（测试两次均未成功），当前明确不支持；刷后由用户在 BIOS 手动设置。

所以当前版本是"**接口兼容（自 v1.0.22 起）、上机验证未完成**"的状态。把上面这张表当成使用前的检查清单，
有条件就补一条，补完写进 `PREFLIGHT.md` 的证据表。

## 许可

本包原创文档、图片与脚本采用 CC BY-NC-SA 4.0 许可（见包内 `LICENSE`）。第三方内容（例如 NEC/Lenovo 官方 BIOS/固件、`recovery/` 救砖底包所含的厂商固件）不在本许可范围内，遵循其各自条款。
