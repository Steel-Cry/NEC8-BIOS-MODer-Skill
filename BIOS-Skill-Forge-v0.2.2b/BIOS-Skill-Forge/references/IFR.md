# IFR 文件是怎么来的

> 题目的直接回答：**IFR 通常不是固件里现成的一个文件，也不是从网上下载的；它是从 BIOS 的 HII/Setup 模块里“提取并转换”出来的文本。**
> NEC8 研发时，先用 FFS 解析器/UEFITool 取出 Setup PE32（或完整 FFS），再用 IFR Extractor / IFRExtractor-RS 转成文本，然后拿 stock 与已知可用的修改镜像的 IFR 做 diff。

## 1. 先分清 IFR 和 BIOS dump

- BIOS dump 是整片 flash 数据；IFR 是 Setup 模块里 HII 表单的可读描述；
- 同一个 BIOS 可以提取出 Setup 的 IFR；不是每个模块都有 IFR；
- IFR 文本里的 `Form` / `OneOf` / `SuppressIf` / `VarStore` / `VarOffset` 能帮助理解菜单和变量，但 **IFR 文本本身通常不直接给出 PE32 文件里的修改偏移**；
- 不要从网上随便下载一份同名机型的 IFR 代替自己镜像的 IFR：版本/区域/机型可能不同。

## 2. 原来的 NEC8 研发是怎么做的

第一会话实际使用的流程是：

1. 从 BIOS 里找出 **Setup** 模块（GUID 在当时的 AMI Aptio V 是 `899407d7-99fe-43d8-9a21-79ec328cac21`，但新平台不保证相同）；
2. 取两份：
   - `setup_stock.pe32` / 原厂；
   - `setup_unlock.pe32` / 已知可用的修改镜像里的 Setup；
   - 另外准备了带 24 字节 FFS 头的 `setup_stock.ffs` / `setup_unlock.ffs` 作为兼容输入；
3. 运行 IFR 提取器。当时 AI 给出的命令示例使用了重定向；实际操作中要留意 IFRExtractor-RS v1.6.1 会把真正的 IFR 写到输入文件旁的 sidecar：

   ```bat
   ifrextractor patch\setup_unlock.pe32
   ifrextractor patch\setup_stock.pe32
   ```

   预期得到 `patch\setup_unlock.pe32.0.0.en-US.uefi.ifr.txt` 之类的 sidecar；不要把 stdout 的状态行当 IFR。如果工具只接受 FFS 外壳，就改用 `.ffs` 版本；不同版本的工具对 `.pe32` / `.ffs` / `.sct` / `.efi` 的容忍度不同，运行无参数命令看 usage（v1.6.1 的 `--help` 不可靠）。
4. 对两份 IFR 文本做 diff，定位到底哪些 Form 的显示条件或问题被改了；
5. 再回到 Setup 的 PE32 字节里，用字符串/操作码/old→new 断言把 IFR 里看到的变化映射成实际 offset。

后期环境中也出现过 `ifrextractor_1.6.1_windows.zip`，它和 IFRExtractor-RS 属于同一类工具：把模块里的 HII 表单数据转成可读文本。

## 3. 推荐的通用步骤

### 3.1 找到 Setup 模块

- 用 UEFITool/UEFITool_NE 打开整片镜像；
- 搜索模块名 `Setup`、`SetupUtility`、`Setup DXE` 或其他 HII/表单驱动；
- 如果知道 GUID，可直接定位；**GUID、模块名、压缩/嵌套卷布局都因平台而异**，不要硬编码；
- 打开嵌套 FFS/压缩卷，找到 Setup 的 PE32 Image section。

### 3.2 导出可转换的输入

- 导出 **完整 FFS**（Extract as is），或导出 **PE32 Image body**；
- 保留两份：stock 和已知可用的 modified；没有 modified 就先用 stock 做分析，但后续需要另一份证据来建立 change hypothesis；
- 记录来源镜像 SHA256、模块 GUID/名、导出命令和导出文件 SHA256。

### 3.3 工具下载（官方 GitHub）

**2026-12-15 核对：** GitHub API 可访问；IFRExtractor-RS 最新 release 为 **v1.6.1**（2026-03-11）。Windows 资产 `ifrextractor_1.6.1_windows.zip` 大小为 172,440 字节，SHA256 `3a0d93ecd3a4cb092d210c499d125ffd782982311f5f8dc40a8b180b58c4ffe7`；本次实际下载后 hash 与 release API 的 digest 一致。

**IFRExtractor-RS**（把 PE32/FFS/二进制里的 HII 表单转成 IFR 文本）：

- Release 页面：<https://github.com/LongSoft/IFRExtractor-RS/releases/tag/v1.6.1>
- Windows：<https://github.com/LongSoft/IFRExtractor-RS/releases/download/v1.6.1/ifrextractor_1.6.1_windows.zip>
- Linux：<https://github.com/LongSoft/IFRExtractor-RS/releases/download/v1.6.1/ifrextractor_1.6.1_linux.zip>
- macOS：<https://github.com/LongSoft/IFRExtractor-RS/releases/download/v1.6.1/ifrextractor_1.6.1_macos.zip>
- FreeBSD：<https://github.com/LongSoft/IFRExtractor-RS/releases/download/v1.6.1/ifrextractor_1.6.1_freebsd.zip>
- 最新版本查询：<https://api.github.com/repos/LongSoft/IFRExtractor-RS/releases/latest>

**UEFITool / UEFITool_NE**（查看/提取模块）：

- Release 页面（2026-12-15 时最新为 A78）：<https://github.com/LongSoft/UEFITool/releases/tag/A78>
- Windows x64：<https://github.com/LongSoft/UEFITool/releases/download/A78/UEFITool_NE_A78_win64.zip>
- Linux x64：<https://github.com/LongSoft/UEFITool/releases/download/A78/UEFITool_NE_A78_x64_linux.zip>
- macOS：<https://github.com/LongSoft/UEFITool/releases/download/A78/UEFITool_NE_A78_universal_mac.dmg>
- 最新版本查询：<https://api.github.com/repos/LongSoft/UEFITool/releases/latest>

**Universal IFR Extractor**（旧工具，某些 EFI/FFS 输入可用）：

- <https://github.com/LongSoft/Universal-IFR-Extractor>

只从官方仓库/Release 下载；下载后核对 SHA256（至少核对 Windows 资产），记录版本/来源。工具二进制**不随本包分发**；许可证/来源不明时不要放进发布包。

### 3.4 转 IFR 文本

用 IFRExtractor-RS 的 **v1.6.1** 实际行为（本次在 NEC8 Setup PE32 上验证）：

```text
ifrextractor setup_stock.pe32
```

- 不带参数运行会打印 usage；`--help` 在这个版本里会被当成输入文件名，可能报错，不是可靠的 help 方式；
- 该命令会把状态写到 stdout，并把真正的 IFR 文本写到**输入文件旁边的 sidecar 文件**，例如：
  `setup_stock.pe32.0.0.en-US.uefi.ifr.txt`
- 不要把 `> setup_stock.txt` 得到的状态输出当成 IFR 文本。要分析的是 sidecar 文件；
- 其它模式（运行时看 usage）：`list`（列出 form/string package）、`single`、`lang`、`all`、`verbose`（verbose 会带 opcode 原始字节）；
- 工具有 `.pe32` / `.ffs` 等输入兼容问题；如果当前输入不被接受，按第 3.2 节导出另一种形式再试。

早期 NEC8 会话记录里出现过 `ifrextractor patch\setup_unlock.pe32 > patch\setup_unlock.txt` 这样的重定向；重定向文件可能只包含状态，实际 IFR 是 sidecar。新分析应优先检查 sidecar，并把 sidecar 的 hash/路径记入项目记录。

不要只假设 `ifrextractor` 这个命令名；根据你安装的版本，可执行文件可能叫 `IFRExtractor-RS` / `ifrextractor.exe` 等。运行无参数命令看 usage。

### 3.5 验证输出

IFR 文本至少应看到类似：

```text
Form: ...
  SuppressIf ...
  OneOf Prompt: "..." QuestionId: 0x..., VarStoreId: ..., VarOffset: ...
  ...
```

如果输出为空或只有二进制头，通常是：

- 选错了模块（不是 Setup 的 HII 模块）；
- 输入格式不被该工具接受（试 FFS/PE32 互换）；
- 工具版本/参数不对。

## 4. IFR 只是“地图”，不是 offset 表

IFR 给出的是表单、问题、VarStore、VarOffset、显示条件；它**不直接等于** Setup PE32 的字节 offset。需要：

- 在 PE32 中搜索题目字符串/操作码；
- 对比 stock 和已知可用镜像的字节差异；
- 结合 IFR 的显示条件和目标选项做交叉验证；
- 每次修改记录 old→new 并逐字节断言，不能仅凭 IFR 文本直接下补丁。

## 5. 什么时候还需要别的模块

- 有些菜单级隐藏/权限可能在 AMITSE/SetupData 等模块里，不在 Setup 的 IFR 中；
- NEC8 最初的几项修改主要在 Setup IFR 里能看到，所以当时先只转 Setup；
- 新平台遇到“IFR 里看起来可见/不可见，但实际菜单仍被隐藏”时，要扩大调查到其它 HII/SetupData 模块，不要硬套 NEC8 的模块清单。

## 6. 没有工具时怎么办

- **不要编造 IFR**，也不要把猜的 offset 说成 IFR 结果；
- 如果人类没提供 IFR、环境也没有工具：问人类是否有 UEFITool/IFRExtractor 或愿意用可信来源获取；
- 工具从可信来源获取，记录工具版本/来源/是否用户提供；不要把陌生二进制直接运行在重要机器/镜像上；
- 没有 IFR 时仍可以进行 dump 的结构分析，但不要把“没做 IFR 分析”包装成已经分析。

## 7. 记录格式

每个项目至少记：

| 项 | 值 |
|---|---|
| 来源镜像 | 路径/大小/SHA256 |
| 模块 | 名称/GUID/在镜像中的层级 |
| 导出物 | PE32 / FFS 路径与 SHA256 |
| 工具 | 名称/版本/来源 |
| 转换命令 | 实际命令 |
| IFR 文本 | 输出路径/SHA256 |
| 比较对象 | stock 与 modified 的版本/hash |
| 结论 | 哪些 Form/问题/差异；还没验证什么 |
