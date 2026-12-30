# 术语表

> 只在需要解释某个词时读这一页。缩写展开已核对公开资料（见文末来源），这里定义的是**它在本包里的作用**。

## 模式

- **修改-劫持模式**（本包）——默认以用户自有设备的整片 dump 为基础做最小修改；来源明确的共享 dump 和 §7 的救砖底包是例外（见 `SKILL.md` §3.0/§7）。「修改」= 只改 47 个字节；
  「劫持」= 其中 39 字节把已有选项行重绑定成其他功能。对应地，**创造模式**（从零构造 NVRAM）已放弃，
  唯一产物是 `recovery/` 救砖底包。
  - 旧称 **B 模式 / B mode**；当前 CLI 帮助和文档统一使用“修改-劫持模式”。
- **救砖底包 / recovery**——`recovery/NEC8_79A_cleanbase_v6.bin`。创造模式生成 + 人工修复，
  带占位身份、可靠性未验证；没有原机 dump、也找不到同平台共享 dump 时的最后手段，不要求机器已经变砖。

## 补丁表

- **47 条 / 补丁表**——**三件事一次做完**：**7 条解锁**（可见性编辑）+ **1 条重新隐藏 PPR** +
  **39 字节重绑定（劫持）**。所以「解锁菜单」只是其中一部分，**不能拿它当整条补丁的名字**。
- **解锁**（可见性编辑）——改 `SuppressIf` / `GrayOutIf` 的条件，让被隐藏的菜单项出现。
  **只管显示与否**，不改选项语义；`Chipset` 菜单（设备菜单底部，见 `images/02-chipset-menu.jpg`）、显示菜单里的「多显示支持」走的是这条。
  三个开关（`Above 4GB MMIO` / `CFG Lock` / `Bi-directional PROCHOT#`）**不是解锁独有的产物**：
  按原理，**不解锁、只做劫持**也能把它们绑到可见行上（本包没试过单独走这条）；
- **重绑定 / 劫持**——改某一行的指向（值 / 选项绑定），让它显示并控制另一个功能
  （`SMT` 行显示 `CFG Lock` 就是这么来的）。被劫持的项出现在**高级菜单首页（一级）**，
  不用进二级菜单就能调。**不会把原选项删掉**——原选项还在固件里；也不是"多开一个开关"。
  **它的目的**：把这三个功能放到**更容易找的位置**（高级菜单首页）。
  **不是本包发明的做法**——官方固件里就有同样的结构：同一个变量（`VarStore 1`，`VarOffset 0x1326`）
  在 IFR 里挂了**两个问题**：
  - `CSM Support`（QuestionId `0x2839`，被 `SuppressIf` 挡在 `CSM Configuration` 里）；
  - `CSM`（QuestionId `0x29F8`，在 `Startup` 页，带 `GrayOutIf` 守卫）。
  
  两行的 `VarOffset` 都是 `0x1326`——**IFR 里“问题”和“写哪个变量”是分开的**。
  本包的劫持手法与它同构（换 prompt/help 字符串 ID + 改 VarOffset）。
  **CSM 本身我们一个字节都没改**（与官方 ROM 逐字节相同）。
- **PPR = Post Package Repair（后封装修复）**——DDR4/DDR5 里的备用行机制：BIOS 在开机阶段把故障行换成
  同一颗 DRAM 里的备用行。分 soft / hard 两型。本包的 `PPR guard` 在 `0x4FF77`（原厂 `0x12`，压制后 `0x46`），
  该字节控制 PPR 入口在高级菜单里的暴露状态；解锁会把它露出来，所以补丁表里有一条专门恢复隐藏态。
  **PPR 相关的选项有两个**（`SMT` 那一行、以及 `Lenovo DRAM PPR Tool`），都是给产线/售后
  做内存行修复用的，**普通用户完全用不上**——本包的补丁把其中一个顶掉、另一个重新隐藏。
- **SMT = Smart Test（内存自愈/自检）**——BIOS 启动阶段的内存扫描与行级替换，常和 PPR 配合使用
  （先扫出坏行，再修）。**不是超线程**，超线程是另一项、不受影响。本包里 SMT 就是被劫持掉的那一行：
  它的选项值被改指向 `CFG Lock`，所以解锁后那个位置显示的是 CFG Lock，而不是内存自愈。
- **E1–E4 / R1–R2**——本包内部给补丁修订和重绑定风险的编号（出现在 `HANDOFF.md`、`TEST_PLAN.md` 里），
  不是公开标准术语。

## 数据与记录

- **整片 dump**——用编程器把整颗 SPI 芯片读出来的完整 16 MiB 镜像，本包唯一的输入形式。
- **NVRAM**——非易失存储区，Setup 变量（`PlatformLang`、启动项等）都在这里；菜单 `patch` 不改它，`identity` 会写 DMI/身份记录，`lang` 会写 `PlatformLang`，这些是 NVRAM 内的改动。
- **PlatformLang**——UEFI 变量，决定 Setup 界面语言（`zh-cht` / `en-US` / `fr-FR`）。中文固件里
  「繁体」标签下的字形实际是简体。
- **SerialNUM**——固件里的派生记录；Lenovo 机型（M720q/M920 等）通常要求它等于「机型 + 序列号」，NEC 没有这个固件约束，但本版工具对所有机型做统一数据校验。工具先用唯一识别出的机型来源和序列号来源核对；只有具体 SerialNUM 值不一致，且用户①确认要写入的机型和序列号正确、②接受这一具体不一致后，才可用 `--allow-serialnum-mismatch`。来源须能独立识别；来源记录矛盾、找不到来源或布局未知时不能绕过。详见 `FIELDS.md` 与 `SKILL.md` §1/§5。
- **MTM**——Machine Type Model，机型的编码（10 字符）。注意 `M1UKT79A` 是**固件版本串**，不是 MTM。
  MTM 也可能与序列号共享前缀（真实 77A model `PC-MKM21CZG4` 就是例子）；截断槽位可能被
  `role_hint` 报成 `likely serial (truncated)`，见 `FIELDS.md` SKU 与 `SKILL.md` §4/§5。
- **占位身份 / 占位值**——示例件与救砖底包里那套假身份（`NEC8&M720Q` / `BIOS16MB` / 全 `12345678-…` /
  `E8:6A:64:88:88:88`），用来让演示可复现，不是任何真机的值。

## 硬件与固件

- **SPI**——芯片的串行总线；「单芯片 SPI」= 主板上只有一颗 16 MiB 的 flash。
- **CSM**——Compatibility Support Module；`Above 4G` 必须 **CSM=关闭** 且 **Above 4G=开启** 才生效，缺一不可。CSM 开启时即使菜单仍可改也不生效。
  顺带一提：官方 IFR 里这个变量（`VarOffset 0x1326`）挂了两个问题——`CSM Support`（藏于
  `CSM Configuration`）与 `CSM`（`Startup` 页）。这是官方自带的“同变量双问题”样板；
  本包的劫持手法与它同构，但**没改 CSM 一个字节**。
- **CFG Lock**——锁 `MSR 0xE2` 写保护的开关；黑苹果/需要写 `0xE2` 的工具才需要关，与虚拟化无关。
- **MSR**——Model-Specific Register，CPU 的专用寄存器。
- **PROCHOT**——处理器过热降频信号；`Bi-directional PROCHOT#` 是它的双向版本。
- **多显示支持**——"设备 → 显示菜单"里的一项；原厂隐藏/灰掉，解锁后露出、可开启，
  让核显与独显同时输出（不是新增功能，是解除隐藏）。
- **SEL**——System Event Log，原机的事件日志；救砖底包里会带着，属于"共享镜像的痕迹"之一。

## 流程

- **等长**——新值的**字符数**必须等于 dump 里该字段**旧文本的字符数**（`_text()` 遇 NUL 截断，
  **不是槽宽**），否则整次拒绝、不落盘。例：救砖底包 `DmiVar0100010700` 有 10 B 槽、旧文本 `888888888`
  = 9 个字符 → 新值只能是 9 字符，不是 10。
- **回读 / `verify-readback`**——刷完回读：只要求 NVRAM 之外与写入镜像逐字节一致；NVRAM 内差异只计数、不判失败。身份/语言是否生效要用 `plan <回读>` 核对。
- **DoD**——Definition of Done。完整判据见 `SKILL.md` §2；本包要求镜像生成、用户刷写、回读校验（`verify-readback` + `plan <回读>` 核对）都通过才叫完成。

## 来源

- PPR：Intel 支持文档《Post Package Repair (PPR) Types and SEL Events on Purley and Whitley Platforms》
  （<https://www.intel.com/content/www/us/en/support/articles/000100102/server-products.html>）；
  Intel 13/14 代酷睿数据手册《Post Package Repair》（JEDEC，DDR4/DDR5）。
- SMT：专利 CN115705261A（"SMT: Smart Test，在 BIOS 启动阶段执行的一种内存异常扫描检测技术"）。
