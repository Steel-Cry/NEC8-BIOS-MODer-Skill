# HP 285 Pro G3/G8 案例（AMD/OEM 平台）

> 来源：`NEC8-BIOS-END2` 的一次研发模式会话。它是方法压力测试，不是成功案例；最终停在离线研究，没有生成可刷写镜像。

## 1. 目标

- HP 285 Pro **G3 MT**（SSID 8434，AMD B350，Socket AM4），BIOS F.58；
- 希望支持 Ryzen 5000 系 CPU（Vermeer）和 APU（Cezanne），不保留旧 CPU 支持；
- 机器由 Windows 更新损坏；用户有外部编程器，已用编程器写入过官方 `08434.bin`；
- 起始错误：把 NEC8 的“必须有用户自己的整片 dump”和 Intel descriptor 判断套到 G3，误以为官方 16 MiB 镜像不是完整镜像。后来确认 G3 是 AMD B350，本来就没有 Intel Flash Descriptor；用户说明这就是他们编程器写入的镜像。

## 2. 输入与提取

- HP SoftPaq：G3 `sp145262.exe`、G8 `sp175957.exe`；
- AI 侧尝试：SoftPaq 是 MZ 可执行包；扫描 `MSCF` 找到嵌入 CAB，抽出 `payload.cab`；其内有 `08434F58.EXE` / `0870EF42.EXE`（HPWINGUI PE 安装器），但 AI 没有从这个中间路径取得最终 `.bin`/`.sig`；
- **用户澄清**：最终 `08434.bin`/`08434.sig` 是用户从网上下载的官方文件，按 HP 官方提供的提取方法用图形界面提取的；用户没有在 AI 生成的中间文件上操作；
- 因此 AI 的 `payload.cab`/HPWINGUI 路径不是最终镜像的来源；最终文件应由“官方下载 + 官方提取方法”记录，具体 HP 285 G3 的官方步骤/工具还需按 HP 文档确认。详见 `VENDOR_UPDATES.md`。

## 3. 镜像判断

- G3/G8 官方 `.bin` 都是 16,777,216 字节，但前部有 `0xFF` 区且无 Intel descriptor；
- 它们是 HP 官方更新镜像，不一定是用户机器当前的完整 NVRAM dump；
- 用户说明 G3 镜像由外部编程器写入过，因此在确认来源/内容/回读前，不能仅凭“没有 descriptor”判死刑；
- 这要求在 Forge 中把“只读研究基线”和“可刷写候选基线”分开，而不是把“用户自己的 dump”当唯一入口。

## 4. 技术发现（离线）

- G3 F.58 有 7 个微码块（Pinnacle/Summit CPU 代 + Raven APU 代，含 `0x08101016`、`0x08100004`），没有 Vermeer/Cezanne；
- G8 F.42 有 Renoir/Cezanne 微码，但没有 Vermeer；
- 零售 B350 主板（如 ASUS PRIME B350M-K、B350-PLUS）有 AGESA ComboV2PI 及 5000 CPU/APU 支持；这是平台栈供体候选；
- G3 有 ITE EC（`ITE EC-V14.4` 字符串）、HP 风扇/温度/网络/WMI/ACPI/OEM 模块；这些属于板级栈，不能因为换平台栈就丢弃；
- G3 旧 APCB 不能直接用于新 AGESA；需要为 G3 的 2 DIMM 板型评估/准备 APCB v3；
- HP 签名/校验模块（含 `VerifyHpRomSignature` 等）需要列入 L0 安全调查；IFR/维护手册里没有证据不等于启动时不存在。

## 5. 结论与教训

1. **不是所有平台都是 Intel/AMIBIOS/NEC8 风格**；没有 Intel descriptor 不等于不完整；
2. **CPU 支持属于 L1/L2 平台栈/板级栈改动**，不是 Setup 菜单解锁；
3. **供体必须按平台/板级/EC/ACPI/APCB/微码/安全层做模块级对比**，不能整片跨刷；
4. **自己的 dump 不是唯一合法起点**：对于只读研究，来源明确、结构可核验的完整官方镜像可以作为基线；对可刷写候选需有已知良好可恢复镜像和恢复路径；
5. 社区“5600G 能点亮”的说法只能作 E0 线索，不能当作成功证据；
6. 官方提取方法可能是 GUI/点击式；人类使用官方方法/编程器/真机验证在很多 OEM 场景不可绕过；AI 应明确自己的空白，不编造。

## 6. 当前状态

- 只读研究；没有生成可刷写镜像；
- 需要继续核对 G3 的 ITE EC、HP 签名、APCB v3、ACPI/板级模块依赖；
- AI 的 HPWINGUI 路径未取得最终 `.bin`/`.sig`；最终文件来源是用户用官方方法提取，不是 AI 中间路径；
- 需要目标 CPU/APU 和回读/恢复条件后才能进入真机阶段。
