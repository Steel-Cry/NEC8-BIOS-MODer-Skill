# 官方机型列表（M1UKT / NEC Mate / Lenovo ThinkCentre）

> 本页只列公开机型、型号族和配置型番；不含序列号、UUID、MAC、OA3 key、SSID 或用户 NVRAM 内容。
> 截取日期：2026-12-14；来源页面已用浏览器截图逐页核对。OEM 页面可能继续更新，最终以官方页面为准。

> **重要：共用的官方 BIOS 升级工具/包 ≠ 同一块主板。** NEC/Lenovo 这些机型共用的是官方 BIOS 升级工具/包（M1UKT 系列），但实际主板有**单颗 16 MiB SPI** 和 **16 MiB + 8 MiB 双芯片**两种版本。本项目使用编程器整片读写，**只支持单颗 16 MiB 的版本**；16+8 双芯片版本不适用。`plan` 只检查镜像，不能证明实物芯片数量；刷前必须由用户确认是单颗 16 MiB SPI。
> 用户一旦表示要用本 skill，AI 的第一条回复就应同时提供 `images/05-single-16m-chip.jpg` 作为单芯片机型示例，要求用户确认芯片数量（不等 dump）。

## Lenovo 官方（M1UKT79A / 1.0.0.121）

来源：Lenovo Support 下载页 **DS503907**，
“Flash BIOS Update - ThinkCentre M720t, M720s, M720q, M920t, M920s, M920q, M920x, ThinkStation P330 Tiny”
（页面列出 M1UKT79A/1.0.0.121，发布日期 2026-03-30）：

<https://pcsupport.lenovo.com/us/en/downloads/DS503907>

官方兼容设备列表：

- ThinkCentre M720t、M720s、M720q
- ThinkCentre M920t、M920s、M920q、M920x
- ThinkStation P330 Tiny

## NEC 官方（同一 M1UKT 系列；官网当前列 M1UKT73A）

NEC LAVIE 支持页的 BIOS 标题是：
“LAVIE Direct DT / Mate / Mate J タイプ ME/MB/ML/MA/MC BIOSアップデートモジュール
Ver.M1UKT73A”（2023-12-07 更新，模块号 11713）。

来源（NEC LAVIE 支持页，型番直接为 PC-MKM21CZG4）：
<https://support.nec-lavie.jp/driverlist?productId=PC-MKM21CZG4>

> **版本注意**：NEC 官网这个页面当前列出的最新版是 **M1UKT73A**，没有列出 79A。
> 本 skill 只处理 79A；下面这些 NEC 机型用来识别同一代硬件，**不能替代 `plan`**，
> 也不代表 NEC 官方声明这些机器支持 79A。实际输入仍必须是 79A、单芯片 16 MiB 的整片 dump。
> **不要把 Lenovo 79A 升级包套给 NEC 73A**；NEC 73A 只能停下确认，不能宣称有官方 79A 升级路径。

NEC 官方 2019 年 C-4 世代「活用ガイド」列出的 Mate / Mate J 型名：

| タイプ | 型名 |
|---|---|
| タイプME | MKH32/E-4、MKM30/E-4、MKL36/E-4、MKE31/E-4、MJH32/E-4、MJM30/E-4、MJL36/E-4、MJE31/E-4 |
| タイプMB | MKH32/B-4、MKM30/B-4、MKL36/B-4、MKR37/B-4、MKE31/B-4、MRH32/B-4、MRM30/B-4、MRL36/B-4、MRR37/B-4、MRE31/B-4、MJH32/B-4、MJM30/B-4、MJL36/B-4、MJR37/B-4、MJE31/B-4 |
| タイプML | MKH32/L-4、MKM28/L-4、MKL36/L-4、MKR37/L-4、MKE31/L-4、MRH32/L-4、MRM28/L-4、MRL36/L-4、MRR37/L-4、MRE31/L-4、MJH32/L-4、MJM28/L-4、MJL36/L-4、MJR37/L-4、MJE31/L-4 |
| タイプMA | MKH32/A-4、MKM28/A-4、MKL36/A-4、MKR37/A-4、MKE31/A-4 |
| タイプMC | MKH24/C-4、MKM21/C-4、MKL31/C-4、MKE29/C-4、MJH24/C-4、MJM21/C-4、MJL31/C-4、MJE29/C-4 |

（共 51 个公开型名。）

来源（NEC LAVIE 官方活用ガイド）：

- タイプME：<https://support.nec-lavie.jp/e-manual/m/nx/ma/201901/pdf/kg/v1/mst/index_ME10.html>
- タイプMB：<https://support.nec-lavie.jp/e-manual/m/nx/ma/201901/pdf/kg/v1/mst/index_MB10.html>
- タイプML / MA：<https://support.nec-lavie.jp/e-manual/m/nx/ma/201901/pdf/sys/v1/mst/index_ML_MA10.html>
- タイプMC：<https://support.nec-lavie.jp/e-manual/m/nx/ma/201901/pdf/kg/v1/mst/index_MC10.html>

NEC 支持页直接以 `PC-MKM21CZG4` 返回上述 M1UKT73A 列表；它是 NEC Mate タイプMC `MKM21/C-4` 的一个配置型番。
`MKM21/C-4` 的 NEC 官方仕様页：
<https://support.nec-lavie.jp/navigate/support/productsearch/old_number/MKM21C4/spec.html>

> NEC BIOS 标题还包含 **LAVIE Direct DT**（`PC-GD...` 系列）和 Mate / Mate J 的类型 ME/MB/ML/MA/MC；
> 这里只展开 Mate / Mate J 的型名。LAVIE Direct DT 的具体 `PC-GD...` 配置型番以 NEC 官方页面为准。

## NEC dump 里的 OEM 线索

- 本包验证样本（NEC Mate タイプMC `PC-MKM21CZG4`）的 identity：family `DmiVar0100011a00` = `MATE`，model `DmiVar0100010500` = `PC-MKM21CZG4`，且有多条以 `PC-M` 开头的 model/serial 记录。
- `plan` 的 `OEM hint` 看这些字段：出现 `PC-M` 前缀或 `MATE` 就报 `possibly NEC`，否则报 `no NEC marker`。这只是线索，不是平台判定；请用户确认机型，并对照本页 Lenovo / NEC 列表。
- 这份 NEC 样本里没有 `NEC`、`NEC8`、`M720`、`LAVIE` 字样，却有 `Lenovo` / `LENOVO` 字样；不要用全盘字符串判断厂商。
- 目前只确认了这一个 NEC 样本的 `MATE` / `PC-M` 线索；本页其他 NEC 型名（MKH/MKL/MKE/MJH/MJM/MJL/MJE 等）尚未逐个验证，所以 hint 只写“possibly NEC”。

## 怎么用这张表

- 兼容性判断仍由 `plan <dump>` 做：看 `platform` 是否为 `nec8-79a`、是否 16 MiB、单芯片；
  不能仅凭机箱型号或型号族下结论。
- Lenovo 官方列表对应 **M1UKT79A**；NEC 官网列表当前对应 **M1UKT73A**。
  这张表用于识别同平台硬件，不代表 NEC 官方提供 79A，也不代表 Lenovo 79A 已在每台 NEC 机器上验证。
- 表中只出现公开型号/配置型番；序列号、UUID、MAC、OA3 key、SSID、日志等唯一或私密数据仍按
  `README.md` 的数据边界处理，不得随包分发。
