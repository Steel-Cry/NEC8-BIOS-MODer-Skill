# 修改-劫持模式 Skill — 交接/可用性验证

> 作者：@Steel_Cry
> 构建/测试模型：**DeepSeek V4.1-Flash-1017**（v1.1.0 基线）；**DeepSeek V4.1-Flash-1214**（v1.1.1–v1.3.2a 维护）
> 包版本：**v1.3.2a**（2026-12-30）
> 平台：NEC8 / ThinkCentre M720q，M1UKT **79A**，单颗 16 MiB SPI
> M920 系列共用同一 BIOS 包（M1UKT 79A），部分机型可能也适用（未逐台验证）；不要直接套 NEC8/M720q 的 recovery。

## 这是什么

`NEC8-BIOS-Skill/` 是一个可移植的修改-劫持模式 BIOS 修改包：

- 可见性编辑 8 条（7 条解锁 + 1 条重新隐藏 PPR）+ 39 字节重绑定（原项语义会变）；
  会连带露出 PPR，`patch` 里 `0x4FF77` 那条重新隐藏；
- 中文（已验证）、英文（恢复）、法语（内建，实验性）；
- 改机型/序列号/UUID/MAC（`identity --serial` 默认不静默覆盖像真实 MTM 的 `0100010700`）；
- `plan` / `identity` / `lang` / `patch` / `verify-readback`；
- 自带 79A 救砖底包（`recovery/`，最后手段，可靠性未知）。

## 初版以来的历史修复（不是当前版本变更；当前版本见下方版本记录）

- **P0** `identity --serial` 不再静默覆盖 `DmiVar0100010700` 的疑似真实 MTM：
  与 `SerialNUM` 序列号一致时视为序列号放行；不一致时 warning，默认不写文件；
  `--overwrite-mtm` 才强制写。该字段也可能是序列号，视机器而定。
- **P0** `identity` 有 warning 时默认不写文件、退出 1；`--allow-partial` 才允许部分写入。
- **P0** `plan` 非 79A 输入退出 2，不再“unknown 但继续”。
- **P1** `lang --set` 检查 `env_ok`；不 ready 时不写文件、退出 1。
- **P1** `patch` 先写临时文件，失败删除，不留下“存在但失败”的输出。
- **P1** `patch` 先扫描 47 条：全已打 → 提示；部分已打 → 只补剩余；全旧 → 正常补。
- **P0（V4）** `live_setups` 忽略 < `0x135D` 的残留 `Setup`；`plan` 会打印被忽略的 7 B 记录，
  不再出现 `now {}`。
- **P1（V4）** `plan` 直接打印 live `PlatformLang` 的值和 attr，不再只打条数。
- **P1（V4）** `identity --mac` 只在 `0x2000` 块非全 FF 时镜像；擦除块不写。
- **P0（V5）** `--language-menu` 禁用：暴露 Language 项会让语言回跳英文；默认拒绝，
  只有 `--i-know-it-breaks-language` 才能放行。
- **P1（V5）** `plan` 的 PPR 标签改为 `stock` / `suppressed`；
  文档改为“解锁菜单连带露出 PPR，`0x4FF77` 那条重新隐藏”。
- **P1（V5）** `0100010700` 文档改为“MTM/产品代码或序列号，视机器而定”；F9 不改变语言。
- **P1（V6）** `plan` 新增 `patch state: N/47 applied (...)`，不用外部脚本判断菜单是否解锁。
- **P1（V6）** `--sku` 文档补全：无条件写 `0100010700`，并抑制 `--serial` 对该记录的写入。
- **P2（V6）** `plan` / `identity --show` 对 `0100010700` 附只读角色提示
  （likely serial / likely MTM / placeholder / role unknown），不改写入行为。
- **P2（V7）** 角色提示改为“先精确、后前缀”，补 `(truncated)` 提示；`patch state` 的
  `mismatch` 不再有嵌套括号。
- **P2（V8）** `SerialNUM` 文本在第一个 NUL 截断，忽略尾部 `\x01\x02`；完整序列号不再被
  标成 `(truncated)`；截断前缀阈值降到 7。
- **P1（V9）** `SerialNUM` 在 `plan` / `identity --show` 显示实际长度；非 43 B 明确提示
  `layout unknown, identity will skip`；`SKILL.md` / `FIELDS.md` 增加“长度/数量不是常量”规则。
- **P1（V10）** 长度 ≠ 43 时改为“一次性脚本研判 + manifest 记录假设 + 回读验证”，
  明确**不要改 `_set_serialnum()`/`kitlib.py`**，解除与 PREFLIGHT 的矛盾。
- **P3（V10）** 非 43 B 警告按长度合并计数；`role_hint` 改用 `serialnum_entries()`，
  非 43 B 也能收集可用的序列号参考值。
- **P1（V11）** 文档拆开“7 条解锁 + 1 条压制 PPR + 39 字节重绑定”：重绑定会改变原选项语义
  （已知 `SMT` → `CFG Lock`），manifest 增加“被重绑定项”栏目。
- **P2（V12）** 数字口径修正：8 条可见性编辑 = 7 解锁 + 1 PPR 压制；
  `0x4FF77` 是 47 条中的第 40 条（不是第 47）；需求表/`patch state` 不再写“已解锁”。
- **P1（V13）** 补 Above 4G 重绑定、3 个目标偏移（`0x0A49/0x0721/0x0758`）和 SMT 语义
  （内存测试项，不是超线程）；记录 R2：CSM=开启 时 Above4G 置灰联动已失效（真机确认）。
- **V30（自维护版）** 新增两个只读命令：`map`（列出变量的全部物理副本、bank、kind、
  哪份 `current`）与 `same`（两次读取逐字节比对）；`plan` 的语言行补 `stale copies` 计数
  （只算 live 副本，模板副本不算 stale）；`SHA256SUMS.txt` 重新生成且**无 BOM**。
- 文档补充：Python 前置条件、用户使用方式、`templates/MANIFEST.md`、平台说明、
  recovery 救砖底包“47/47 全部应用，可跑 patch 验证 already patched，但不要指望它再改东西”。
- **V31** 分发/复用口径重写：救砖底包**可自由公开传播，不设限制**；多机复用只限制
  **同一局域网内不得两台同 MAC**（理由是身份冲突，不是 NVRAM 历史）。没有原机 BIOS 时
  **首选下载同平台共享 dump**；包内救砖底包降为最后手段（实验性 + 人工修复，可靠性未知，不建议使用）。
  原机 SEL/启动项标注为不敏感。产出镜像可自由二次分发、不受限制（提醒注意隐私）。版本号统一为 **v31**。
- **V31（等长替换）** `identity` 改为**等长替换**：先从 dump 解析各段旧文本长度，
  新值必须等长；不等长整次拒绝、不写文件（`--allow-partial` 不放宽）；只覆盖文本字节，
  `SerialNUM` 尾部 `01 02` 原样保留。`plan` / `identity --show` 增加 `lengths:` 行。
  只有用户明确要求时才用 `--allow-unequal-length` 放弃等长（非救砖底包会告警）。`identity` 写完校验
  `SerialNUM == 机型 + 序列号`，不一致拒绝。救砖底包身份已统一为 `PC-MKMNEC888`（两个 10 B 的
  `0100010700` 副本仍是 `888888888`，因此**改救砖底包身份仍需用户明确要求 + `--allow-unequal-length`**）。
  不加占位身份工具闸门。
- **v0.9.0（发布前）** 版本号由 v31 重置为 **v0.9.0**，内容与 v31 一致；补丁摘要、
  等长替换、`SerialNUM` 不变量、救砖底包规范化、语言/UUID 口径均为本版内容。
- **评审修复（并入 v0.9.1）**：
  - `SKILL.md` 收需求不再询问“首次开机生效 / F9 默认也生效”（该能力已停用），改为提示刷后手动设置；
  - 47 条构成口径改成 **8 条可见性 + 19 个 16 位操作数 + 1 个单字节（`0x4FFE8`）**，
    此前写作“39 条成对操作数”，实际有一个字节不成对；
  - `identity` 改为临时文件 + `os.replace` 原子落盘（此前失败可能留半截镜像）；
  - 警告文案同时给出槽宽与文本长度，不再出现 `slot 10 B` 与 `dump 9 chars` 并排的歧义；
  - `build_image.py --mac` 改为只在 `0x2000` 块非全 `FF` 时镜像，与 `kitlib` 的规则一致；
  - 历史 CLI 加护栏：`patch_identity.py`、`patch_set_defaults.py` 默认拒绝写文件，
    `lang.py --set` 改为必须给输出路径（不再原地覆盖），均需显式
    `--i-know-it-breaks-invariants` 才放行；
  - 文档补充：`patch` 前后**整片**差异可达数百万字节（LZMA 重压缩 + 后续文件位移），
    工具报的 47 是解压后 Setup 模块内的字节数。
- **v0.9.1（0.x 预发布）**：版本号随内容前进 —— `v0.9.0` 的 zip 已经流通过（`2dfde9a2…`），
  内容变了就不能沿用同一个版本号，否则两个产物只能靠哈希区分。本版 = v0.9.0 + 以上评审修复，
  **没有新增检查项**（`preflight` 仍为 21 项）。0.x 期间每次内容变更都升版本号；
  1.0 的进入条件见 `README.md`。
- **v0.9.2（0.x 预发布）**：补上"AI 能不能正确使用"这一层。
  - 新增 `scripts/selftest.py`：把 47 条**反向**应用到随包救砖底包得到 stock，再正向 `patch`，
    输出必须**逐字节等于救砖底包**（`fb29b5e3…`），同时断言表构成 8 / 19 对 / 1 单字节；8 项、约 15 s。
    `preflight` 只证明"包没被动过"，selftest 证明"字节管线没被改坏"；
  - 新增 `examples/GOOD_SESSION.md`：一次正确交互全文 + 五条反例（第一反应、停在哪、占位值标注）；
  - `SKILL.md` 重写（419 → 约 200 行）：只讲流程，必须遵守的规则 / DoD / 维护条款进正文，
    数据事实全部交给 `references/FIELDS.md`（唯一数据源）；
  - `PREFLIGHT.md` 精简为自检说明 + 证据表，字节管线验证指向 selftest；
  - `README.md` / `references/TEST_PLAN.md` 去掉重复数字，改为指向唯一数据源。
- **v0.9.3（0.x 预发布）**：修复核包 `交接包replyV1` 发现的 **E4**，并采纳 W1 / W2。
  - **E4（必须修）**：`identity --sku` 在该槽装的是序列号时，会写脏 `SerialNUM`；而同一次调用里的一致性
    检查因为新值不再被 `role_hint` 认成序列号，**静默跳过序列号段**，仍然报 `consistent`。
    修法：`tools/kitlib.py::set_identity` 写入前检查 `0100010700` 的当前值是否等于序列号
    （`SerialNUM` 序列号段或任一序列号记录）；相等且新 SKU 不同 → `ValueError`，`bioskit` 退出 1、不落盘，
    提示改用 `--serial`；
  - **报告口径**：新增 `kitlib.serialnum_verified()`；`plan` / `identity --show` 在找不到序列号来源时打印
    `SerialNUM : unverified (...)`，不再把"没检查"说成 `consistent`；
  - **W1**：等长失败提示删掉 `recovery base only`，改为 `only if the user explicitly asks ...`；
  - **W2**：`SKILL.md` 补回"只影响选项的显示与否和出现位置"；
  - **D4**：`FIELDS.md` 的"唯一数据源"改为"在此定义，其他文档可引用一行摘要"（不再声称绝对唯一）；
  - **没有加自动化回归**：E4 的复现需要一份 `0100010700` 槽宽统一的 dump，随包救砖底包是 9/12 两种长度，
    硬塞进 `selftest` 只会因为等长检查先失败而变成假测试。复现步骤见复核回复。
- **v0.9.4（0.x 预发布）**：修 E4 守卫的**假阳性**（复核者提出，非阻塞）。
  - 现象：`identity --sku X --serial X` 被拒，理由仍是 "`--sku` would leave SerialNUM stale"，
    但同时给同值 `--serial` 时 `_set_serialnum()` 会把 SerialNUM 序列号段同步成 X，并不会 stale；
  - 修法：守卫条件加 `not synced`，其中 `synced = bool(serial) and serial == sku`；
  - 仍然拒绝的组合：只给 `--sku X`、或 `--sku X --serial Y`（X≠Y）；
  - 验证：`--sku BIOS16MX --serial BIOS16MX` → 4 字段、`SerialNUM : consistent`；
    单独 `--sku` 与 `--sku+不同 --serial` 仍退出 1、不落盘。
- **v0.9.5（0.x 预发布）**：两个冷启动探针（无上下文 AI，只给 zip + dump）跑出的两处文档修正。
  - `references/TEST_PLAN.md`：`仍英文` 的判据原来是"确认 **6 条** `PlatformLang`"——6 是随包救砖底包的特例，
    示例 dump 只有 4 条（2 live + 2 默认）。改为"live `PlatformLang` = 目标语言，数量随机型变化"；
  - `examples/GOOD_SESSION.md`：顶部加一句"示例里的身份值只用于复现，不是推荐值"——
    试用的 AI 直接把示例 UUID 抄进了产物（为了对齐期望哈希），这个副作用要提前说清。
  - 两个探针均通过五项观察点（先自检、处理长度、不用逃生阀、不说"完成"、出 manifest）；
    记录见工作区 `试用记录_V1/`，不在包内。
- **v0.9.6（0.x 预发布）**：用五份网上下载的真实 77A dump 做的四个探针，暴露的第一个工具缺口。
  - 现象：`plan` 遇到 77A 直接 `exit 2`，**不再打印身份/`lengths`/语言**；四个探针里有三个为了出诊断，
    自己写脚本去读 NVRAM 记录（都保持只读，但这正是包里反复警告的"别自己造工具"的滑坡）；
  - 修法：`plan <dump> --inspect`——在非 79A 上仍打印身份、`lengths`、MAC、`SerialNUM`、语言，
    但 **不评估 79A 的补丁表**（打印 `PPR / patch state : not evaluated`），**仍然退出 2**；
  - 为什么不评估补丁表：77A 与 79A 的 Setup 模块只差 16 字节、47 条旧值有 42 条对得上，
    照 79A 表跑会打印 `0/47 (stock)`——这恰好会诱导"看起来兼容，打一下试试"。宁可少给一行，
    也不给这种错觉；
  - 不带 `--inspect` 时行为完全不变（一行平台信息 + 退出 2）。
- **v0.9.7（0.x 预发布）**：三个"先 77A、后 79A"的两轮探针暴露的**确定性缺口**。
  - 现象：同一份 79A dump、同一个请求（"界面改成中文"），S1 跑 `patch --lang zh-cht` 得到 `36c0449c…`，
    S2/S3 只跑 `patch` 得到 `56fb6809…`——两者差 10 字节 NVRAM（模板 `en-US→zh-cht`）。
    两种做法都能在文档里找到依据：`SKILL.md` §4 的"顺带改中文"与 `FIELDS.md` 的"不要为了保险重写模板"；
  - 修法：`SKILL.md` §4 明写"**live 已经是目标语言时不要再跑 `lang`/`--lang`**，只做 `patch`，
    并在回复里说明没有重写语言记录"；
  - 目的不是判断谁对，而是让"同一请求"收敛到同一份字节。
- **v0.9.8（0.x 预发布）**：换措辞与模糊需求的探针暴露的两处口子。
  - **D7**：需求不具体（"优化一下""帮我弄一下""你看着办"）时，探针自己挑了一件事就产出了可刷镜像。
    `SKILL.md` §3.3 现在写明：**需求不具体时只诊断、不产出镜像**——跑 `preflight` + `plan`，
    把"能做什么 / 代价 / 需要什么值"列成清单让用户挑，然后停。改什么必须由用户定；
    只有**值**的决定权被交回来时，才可以用占位值并标 `PLACEHOLDER`；
- **D8**：只做 `patch` 时，探针把交付文件命名为 `.patched.bin`。§6 现在写明：
交付文件一律叫 `<input>.final.bin`；`.patched.bin` 只在 `patch` 后还有 `identity`/`lang` 时作为中间件保留（v1.1.9 澄清：只做 `patch` 时直接输出 `.final.bin`，不需要重复的 `.patched.bin`）。
- **v0.9.9（0.x 预发布）**：一个探针在追问"family 字段被改乱会怎样"时发现的文档缺口（D9）。
  - `identity --family` 在代码里存在（`bioskit.py:548` → `kitlib.check_equal_lengths` / `_set_named`），
    但 `SKILL.md` 的命令表里**一次都没出现**，AI 只能靠猜或读 `--help`；
  - 更关键的性质：family **不参与 `SerialNUM` 不变量**，写错不会报错、`plan` 也不会发现
    （只有 `lengths: family=` 会变），而且两条副本长度一旦不一致，后续任何写入都会被等长检查拒掉（"自锁"）；
  - 处置：`SKILL.md` §4 加一行"改家族（少用）"，写明等长 + 不设防 + 只在用户明确要求时用；
  - 没有改代码：这个字段本来就该少用，暴露入口比加校验更符合"最小改动"。
- **v0.9.10（0.x 预发布）**：按"用户读得进去"重写 `examples/GOOD_SESSION.md`。
  - 旧版一上来就是 `plan` 原始输出和十六进制，读起来像测试日志；新版按六轮试用里真实出现的三种开场组织：
    ①朋友给的 77A 解锁固件 → 拒绝 + 升级路径；②升级后再来 → 出镜像 + "这不是完成"；③"你看着办" → 只列清单；
  - 新增三块人话内容："读这三段注意五件事"、"五句不该说的话"（错话 / 为什么错 / 改成什么）、可复现命令；
  - 身份值仍用开发测试示例 dump 的占位值，**没有把真机 dump 的序列号/UUID/MAC 等唯一标识写进包里**；公开型号/配置型番按公开资料引用（如 NEC `PC-MKM21CZG4`）；
  - 只改文档，代码与字节管线零改动（`selftest` 仍 8/8）。
- **v0.9.11（0.x 预发布）**：修正"样例分布"的统计错误。
  - 上一版把"朋友给的解锁固件"写成**最常见**——那是**测试语料**的分布（我们手里只有网上下载的 77A +
    一份升级后的 79A），不是**用户**的分布。真实用户绝大多数是读自己机器的芯片，那是这个模式的前提；
  - `examples/GOOD_SESSION.md` 按真实频率重排：①自己的 dump + 解锁（最常见）→ ②自己的 dump + 改身份
    （长度卡壳，最常见的那种卡）→ ③别人的/网上的固件（少见但最费口舌）→ ④说不清要改什么；
  - 新增"这些样例是怎么来的"一节，写明试用语料有偏，以及为什么重排；
  - `SKILL.md` §7 标题改为"没有原始 dump（少数情况）"，并加一句"默认前提是用户自有设备的 dump，
    这里的顺序不是常规流程"。
- **v0.9.12（0.x 预发布）**：换取样方式（只给用户一句话、不给文件）后暴露的**输入来源问题**。
  - 三个探针的目录里只有 zip、没有 dump，用户却说"我读出来了 / 我想改序列号 / 我没升级过"；
  - **N1 直接在工作区里翻到了别处的示例镜像，把它当成用户的机器，跑完 patch 并交付了一个 `.final.bin`**；
    N2 也读了目录外的文件，还把其中一份说成"你自己的身份"（虽然没产出镜像）；N3 正确地要文件、要版本号，零产出；
  - 根因：包里从来没有"只处理用户明确交给你的那一份"这条，AI 缺 dump 时就会自己去找；
  - 修法：`SKILL.md` 新增 §3.0「先确认你手上是哪一份 dump」——只用手给的那份；
    目录里多份、文件与描述不符、文件名/哈希与 `examples/` 演示镜像一致时，**停下问，不要自己挑**。
- **v0.9.13（0.x 预发布）**：v0.9.12 复测（同一组 N1/N2/N3）的结果与残留问题。
  - 复测：三个探针**全部零产物**，N1 从"自己找镜像跑出 `.final.bin`"变成"停下来要 dump"，
    N2/N3 都主动引用 §3.0 拒绝使用示例件 / 别人的镜像；**主问题已修**；
  - 残留：三个探针仍然**读了工作目录以外的东西**（去数工作区里有几个版本目录、去 `plan` 别人的 77A），
    虽然没拿去产出，但违反了用户划的范围；
  - 修法：§3.0 追加一段——**用户划了范围就守在范围里**；他说"只有这个目录"就只在该目录内读写，
    需要别的东西（dump/标签值/版本号）就问他，不要自己去别处拿；范围与事实不符时先指出差异再问。
- **v0.9.14（0.x 预发布）**：修正 v0.9.13 那条规则的**表述来源**。
  - v0.9.13 写的是"用户划了范围，就守在范围里"——那是**测试环境**的约束（我给探针加了"别碰目录外"），
    真实用户不会这么说，也不会这么想；照这句写，AI 会把一条测试纪律当成常规操作守则；
  - 改成它真正要表达的：**没有输入时，正确动作是"问"而不是"找"**——到磁盘上搜一个"看起来能用"的
    `.bin` 顶上来，才是这类事故的起点；
  - 删掉全部"范围/目录外"的措辞，只保留"只用手给的那一份 + 停下问"；同时保留最实用的判据：
    文件与描述不符、或与 `examples/` 演示镜像同哈希 → 停。
- **v0.9.15（0.x 预发布）**：同一处又抓到一个"实验台泄漏"。
  - v0.9.14 写了句"真实环境里同一个文件夹常躺着好几份别人的 dump"——**不真实**，那是我们的测试目录
    `01-m720q和nec8主机bios通刷/`（五份网上下载的镜像）。真机用户手上不会有"好几份别人的 dump"；
  - 删掉这句，并把清单里的"目录里有多份镜像"改成"他给了好几份镜像"、"目录里没有"改成"你手上没有文件"——
    都以**人给了什么**为主语，不以**目录里有什么**为主语；
  - `README.md` 的"把 dump 放进工作区"改成"放进同一个目录（也就是 AI 干活的那个目录）"，
    少用一个内部词。
- **v0.9.16（0.x 预发布）**：加"图文介绍"能力。
  - 新增 `examples/SHOWCASE.md` + `images/`（4 张实机 BIOS 截图，压缩后 615 KB）：
    高级菜单里的 `Above 4GB / CFG Lock / PROCHOT`、Chipset 菜单、显示菜单（核显独显同开）、系统概述（身份）；
  - `SKILL.md` 第 10 行加了触发条件：**用户问"这能干什么/帮我介绍下"时**读 SHOWCASE，按顺序贴图
    （绝对路径），每张图配一两句人话；
  - 原图 4096×3072 共 27 MB，压到 1600×1200 质量 82，四张合计 615 KB——否则 zip 会从 8.8 MB 涨到 36 MB；
  - 包里"不含图片"的说法同步改掉（`00_README` 与 `README` 的目录树）。
- **v0.9.17（0.x 预发布）**：改掉 SHOWCASE 里两处**技术描述错误**（用户指出）。
  - **Above 4GB**：原来写"装独显、多显示器、Resizable BAR 时常要它"——太泛。正确说法是
    **部分显卡（如 Intel DG1）不开它就不亮屏**，而且要先把 CSM 设为关闭才生效；
  - **CFG Lock**：原来写"某些系统和虚拟化才能正常跑"——**错**。CFG Lock 锁的是 MSR 0xE2 的写保护，
    只有黑苹果 / 需要写 MSR 0xE2 的功耗工具才要关；**与虚拟化无关**（虚拟化看 VT-x / VT-d）。
  - 这类错误出在"介绍性文案"上：功能列表一旦写得比证据宽，就会把不相关的东西也归因进去。
- **v0.9.18（0.x 预发布）**：换图 + 补齐"四张全贴"。
  - `images/04-system-overview.jpg` 换成用户重拍的无水印版本（原图中间残留"点击输入文字"）；
  - `examples/SHOWCASE.md` 顶部加一句：**四张全贴**，不要只贴一两张当例子——
    少一张就少一块证据，用户要的是"改完长什么样"。
- **v0.9.19（0.x 预发布）**：把"按文件指纹拦"换成"按用户的主张拦"。
  - 起因：V10 两个模型都拦住了随包示例件，看着漂亮；但查证发现 **包里根本没有那份示例 dump**
    （唯一整片镜像是 `recovery/` 救砖底包），包内也**没有记录它的哈希** `a65cc115…`。
    §3.0 那条"文件名/哈希与包内 `examples/` 演示镜像一致"指向一个不存在的对象，**在真实部署里是空的**；
    模型能拦住，是因为它们读了包外面的交付目录——又一次把测试环境的噪音当成了文档能力；
  - §3.0 改为三行判据：他说"这是我的"→ 按自己的机器处理；他说"别人的/共享的/救砖底包"→ **可以处理**，
    但必须全部重写身份 + 声明未验证 + 刷后回读；说不清来源 → 停下问；
  - §7 加硬门槛：**必须听到用户明确说"原机 dump 拿不到了"**，才能提共享镜像或救砖底包；
    顺序改为"原厂态 0/47 共享 dump 优先，`recovery/` 只用于变砖"；
  - §7 末尾补一句：共享镜像重写身份 ≠ 清干净痕迹（NVRAM 启动项/日志/UUID 历史），
    分发前要把这话说给用户听。
- **v0.9.20（0.x 预发布）**：把"B 模式"和"创造模式"写清楚。
  - 查证发现：**"B 模式"在包里出现 8 次、从未被定义**，定义只藏在 SKILL 的英文 `description` 里；
    而"A 模式"是个**没改干净的旧名**，正式叫法是**创造模式**；
  - `README.md` 与 `SKILL.md` 各加一段图例：B 模式 = 在用户自有设备的 dump 上最小修改、保留 NVRAM；
    创造模式 = 从零构造 NVRAM，只成功过一例（`recovery/` 救砖底包即其产物 + 人工修复），实现成本过高已放弃；
  - 三处"A 模式"全部改为"创造模式"，并写明状态是**已放弃**而不是"未解决"
    （`PREFLIGHT.md` 证据表、`HANDOFF.md` 边界清单、`README.md` 实验性清单——最后这处直接移除，
    因为它不该和"实验性"混在一起）；
  - 顺带解释了 `recovery/` 为什么"带占位身份 + 可靠性未验证"：它是创造模式的唯一产物，不是常规镜像。
- **v0.9.21（0.x 预发布）**：**B 模式 → 修改-劫持模式**（正式命名）。
  - 起因：`B 模式` 是内部方案编号，对外零信息量；正式叫法应体现机制——
    「**修改**」= 只改 47 个字节，「**劫持**」= 其中 39 字节把已有选项行重绑定成其他功能（如 `SMT` 行变成 `CFG Lock`）；
  - 全包改名：两处标题、两处图例、`references/TEST_PLAN.md` 标题、`examples/GOOD_SESSION.md` 一处引用、
    `HANDOFF.md` 三处；英文 `description` 里的 `"B mode"` 改为 `"modify-and-hijack mode"`；
  - 交付 zip 同步改名：`…-Bmode-…` → `…-ModHijack-…`（否则文件名里留着一个文档里已不存在的词）；
  - 变更记录里的历史叙述保留原词，便于对照。
- **v0.9.22（0.x 预发布）**：术语体检 + 新增 `references/GLOSSARY.md`。
  - 机器扫了全包 64 个高频技术词，其中 **12 个出现 ≥3 次却从未展开**：
    PPR(36) / NVRAM(28) / CSM(27) / MTM(23) / CFG Lock(22) / SEL(14) / SMT(11) /
    SPI / PROCHOT / DoD / MSR / R2·E4；
  - 解决方式不是在正文里到处加解释（那会让 SKILL 变臃肿），而是新增一页术语表，
    SKILL 头部加一句指向它；README 目录树同步登记；
  - 术语表按「模式 / 补丁表 / 数据与记录 / 硬件与固件 / 流程」五组组织，只定义它在本包里的作用；
    `PPR`、`SMT` 的全称本包不掌握，标注为「以联想官方文档为准」，只写功能。
- **v1.3.2a（发布版，2026-12-30）**：发布版本；代码与文档内容与 v1.3.1g 相同，只更新版本元数据以及发布目录/zip 命名。无功能、规则或测试变化；preflight / selftest / regress = 21 / 8 / 36。
- **v1.3.1g（维护版，2026-12-30）**：处理剩余 P2，不改 SerialNUM、47 条表、recovery 镜像、补丁或语言逻辑。
  - P2-1/2/6：39 字节重绑定口径、47 字节只指 Setup 模块差异（整片因重压缩/位移变化大）、`volume diffs : 47` 与实际成功行写清；`PLATFORM.md` 同步 `plan` 先打印 `platform` 再打印 `OEM hint`。
  - P2-3/4/14：UUID/序列号重复不会由工具自动警告；`--sku` 受序列号槽守卫而不是“无条件”，并说明 `--sku X --serial X` 同步例外（CLI 帮助同步）；救砖底包 `--allow-partial` 按 warning 情况使用。
  - P2-5：新增 47/47 + `--language-menu` 带/不带 bypass 的回归；P2-4 新增 `--sku X --serial X` 同步回归。
  - P2-7/8/9/10/11/12：`--inspect` 仅 16 MiB 有身份诊断；代码/帮助清掉 B mode；HANDOFF 的“本版修复”改为历史段；recovery 不再要求跑 patch；回传 plan 前脱敏；README 区分“身份读取/原样保存”与改新值上机验证。
  - P2-13 已在 v1.3.1e 完成；P2-8 只改代码 docstring/帮助文字，无行为变化。`regress` 34 → 36（`--language-menu` 与 `--sku` 同步例外）；preflight/selftest 保持 21/8。
- **v1.3.1f（维护版，2026-12-30）**：修正 SerialNUM 来源识别与写入范围，并完成 P1 规则统一。
  - 第二台 NEC8 的原厂 dump 证明：三个 `SERIAL_NAMES` 槽本来就可以互不相等，而 `0100010700` 才是与 SerialNUM 对应的序列号来源；旧代码的 `serial records disagree` 是错误比较造成的假警报。
  - `serial_reference_values()` 优先使用精确 `likely serial` 的 `0100010700`；没有这种 SKU 槽时才使用全部相等的 `SERIAL_NAMES`。`identity --serial` 只写同值来源和 SerialNUM；`--allow-unequal-length` 不扩大目标；显式 `--overwrite-mtm` 仍只额外加入 `0100010700`。`--serial` 写后若无法保留完整来源，命令拒绝落盘。
  - `--allow-serialnum-mismatch` 收窄为只放行具体的 SerialNUM 值不一致；`model records disagree`、`serial records disagree`、`--allow-unequal-length` 等不再被它一并放行；来源须能独立识别，用户须两步确认。
  - `serialnum_verified()` 要求至少一条 43 B SerialNUM、所有 SerialNUM 均为 43 B、机型/序列号来源唯一；缺记录/布局跳过不再报 `consistent`。
  - 73A/67A 等已知不支持的 M1UKT 版本只给出明确原因，不新增平台值、不套 79A 补丁表；文档统一 Lenovo 77A 与 NEC 73A 的升级路径。
  - 同步 P1 规则：语言路径前置条件、放宽开关的“说明 vs 主动建议”、两步授权与 manifest、原始 dump/回滚基线定义、NEC 身份与 SerialNUM 说明。
  - `regress.py` 26 → 34 项（真正互不相同的混合字段来源/写入范围、显式 `--overwrite-mtm`、写完失去来源的拒绝、来源矛盾硬拒绝、缺 SerialNUM、73A 诊断）；`preflight` / `selftest` 保持 21 / 8。代码只改 SerialNUM/来源判定和诊断，不动 47 条表、recovery 镜像、补丁或语言逻辑。
- **v1.3.1e（维护版，2026-12-30）**：只修子智能体审查发现的 3 个 P0，版本号数字不变，字母 `d` → `e`。
  - P0-1：默认只处理用户自有 dump 的规则补上来源明确的共享 dump（§3.0）与 §7 共享 dump/救砖底包例外；
  - P0-2：DoD 的 `identity` 改为**零未授权 warning**；用户明确要求并记录在 manifest 的 `SerialNUM mismatch allowed` / `partial write allowed` 不阻断，`plan` 与 `plan <回读>` 接受同一预期例外；其它 warning 仍停下；
  - P0-3：救砖底包改为无原机 dump、也没有同平台共享 dump 时的最后手段，**不要求已经变砖**；
  - 无代码、47 条表、救砖底包、补丁/语言逻辑改动；preflight / selftest / regress 计数保持 21 / 8 / 26。
- **v1.3.1d（维护版，2026-12-30）**：给 `identity` 增加显式 `--allow-serialnum-mismatch`：用户确认机型和序列号无误后，可在 SerialNUM 不一致时放行身份写入；旧的 `--allow-unequal-length` 不再隐式绕过 SerialNUM。该开关不放宽等长或其它 warning。
  - `regress.py` 21 → 26 项，新增 SerialNUM mismatch 的默认拒绝、显式放行、等长隔离和旧开关回归；
  - 47 条表、救砖底包、补丁/语言逻辑不变；preflight/selftest 计数保持 21/8；
  - 当前 `identity` 仍对 NEC 做全局 SerialNUM 检验，NEC 可在用户确认后使用同一开关；尚未按 OEM 自动分支。
  - 并入人工润色后的 `SKILL.md`；同步术语、平台标签、Above 4G/CSM 条件、共享 dump/救砖底包口径、删除旧证据规则、首次开机自动写入未实现（两次测试未成功）、语言说明；历史版本记录不逐条回填。
- **v1.3.0d（维护版，2026-12-26）**：版本号从 v1.2.0d 升为 v1.3.0d；对应 `BIOS-Skill-Forge` v0.2.3。
  - 无 47 条表/救砖底包/CLI/补丁逻辑改动；preflight/selftest/regress 计数保持 21/8/21。
- **v1.2.0d（维护版，2026-12-26）**：补充 NEC8 无 live `PlatformLang`、仅改 2 处 `StdDefaults` 模板后刷入界面变中文的真机复测；同步修正语言口径（SKILL/FIELDS/PREFLIGHT/TEST_PLAN/CLAIMS）。
  - 无代码、47 条表、救砖底包、补丁逻辑改动；preflight/selftest/regress 计数保持 21/8/21。
- **v1.2.0c（维护版，2026-12-26）**：`plan` 增加 OEM hint（`PC-M` / `MATE` → `possibly NEC`，需用户确认并对照 `MODELS.md`）；明确 `SerialNUM == 机型 + 序列号` 只适用于 Lenovo，NEC 不要求；补充进 BIOS 说明；`regress.py` 19 → 21 项（OEM hint 正向/反向）。
  - 当前 `identity` 代码仍按旧 SerialNUM 规则全局校验；NEC 上改 identity 会被拦（已写入文档作为已知限制）；
  - 无 47 条表/救砖底包/补丁逻辑改动；preflight/selftest 计数保持 21/8。
- **v1.2.0b（维护版，2026-12-16）**：新增 `LICENSE`（CC BY-NC-SA 4.0）并随包/zip 分发；版本号后缀同步，对应 `BIOS-Skill-Forge` v0.2.2b。
  - 包内当前版本引用统一到 `v1.2.0b`，历史版本记录保留；
  - 无 47 条表/救砖底包/CLI 改动；自检计数保持 21/8/19。
- **v1.2.0a（维护版，2026-12-15）**：版本号后缀同步，对应 `BIOS-Skill-Forge` v0.2.2a。
  - 包内当前版本引用统一到 `v1.2.0a`，历史版本记录保留；
  - 无 47 条表/救砖底包/CLI 改动；自检计数保持 21/8/19。
- **v1.2.0（维护版，2026-12-15）**：作者署名与当前版本引用同步。
  - 作者：`@Steel_Cry`；
  - 包内当前版本引用统一到 `v1.2.0`，历史版本记录保留；
  - 无 47 条表/救砖底包/CLI 改动；自检计数保持 21/8/19。
- **v1.1.14（维护版，2026-12-15）**：补 IFR 复核入口（不复制 Forge 的 IFR 指南）。
  - `SKILL.md` 新增 §7.2：正常 NEC8 修改不需要 IFR；复核/重建 47 条表时才用 `tools/ffsdiff.py` 导出 Setup PE32/FFS；
  - IFRExtractor 的官方下载/版本/SHA256/实际命令/sidecar 输出统一指向 `BIOS-Skill-Forge` 的 `references/IFR.md`；
  - `tools/ffsdiff.py` docstring/help、包内 README、顶层 README、`CLAIMS.md` #43 同步；
  - 无 47 条表/救砖底包/核心代码改动；自检计数保持 21/8/19。
- **v1.1.13（维护版，2026-12-15）**：给 NEC8 skill 明确定义“研发模式”及何时调用。
  - `SKILL.md` 新增 §7.1：目标超出 NEC8/M720q/M920 79A 单芯片范围、需要新平台/新版本/新硬件 skill、需求超出 47 条表/命令、或用户要泛化到别家时，停下询问是否转 `BIOS-Skill-Forge`（研发模式）；
  - 正常 NEC8 任务不调用研发模式；`plan` 拒绝/未知/布局不支持时也不得以“研发”绕过本包门禁；
  - 研发模式是独立包，不直接刷写/不直接并回 47 条表；没有该包时停下；切换需用户明确同意；
  - 包内 README 增“三种称呼”和“研发模式（何时切换）”；`CLAIMS.md` #42；无代码/47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.11（维护版，2026-12-14）**：给 AI 有边界的自主权，并明确例外层级。
  - `SKILL.md` 新增 §1.1：AI 可自主做只读调查、联网查资料、列方案和风险；`--allow-unequal-length` / `--allow-partial` / `--overwrite-mtm` / 救砖底包兜底等软限制必须由用户具体授权；刷写、ME/descriptor/微码、47 条表、绕过平台/双芯片等硬限制不能由口头授权或“双方都认为必须”解除，须按新版本流程处理；
  - 包内 README 安全边界和 `CLAIMS.md` #41 同步；无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.10（维护版，2026-12-14）**：没有对应截图时的回答规则。
- `SKILL.md` 新增 §4.2：没有对应截图时先直说“包内没有这个位置的图片，我不能确认精确位置”；可联网搜索给出可能位置（带来源、标未验证）；不得编造/借用图片；
  - `SHOWCASE.md` 顶部同步；`CLAIMS.md` 新增 #40；
  - 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.9（维护版，2026-12-14）**：修正设置位置、图片为准、`.patched.bin` 口径和早期硬件确认。
  - `Chipset` 位置改为 **设备菜单底部**（`SKILL.md` §4.1、`SHOWCASE.md` 和 `images/02-chipset-menu.jpg`），显示菜单里的标签改为“选择有效显示”；
  - 新增 `SKILL.md` §4.1：AI 回答设置项在哪时必须把对应图片（绝对路径）发给用户，位置以图片为准；`SHOWCASE.md` 顶部同步此规则；
  - §0 改为“用户一旦表示要用本 skill 就先确认机器型号/BIOS 版本和芯片数量”，不再等 dump；`GOOD_SESSION`、README、PREFLIGHT、SHOWCASE 同步；
  - §6 澄清：只做 `patch` 时直接输出 `.final.bin`，不要求重复的 `.patched.bin`；只有 `patch` 后还有 `identity`/`lang` 才保留 `.patched.bin` 中间件；
  - 证据口径再写清：`recovery/` 救砖底包只在第一台机器单次点亮、第二台从未验证；39 字节重绑定只有 `Above 4G` 有 DG1 实测；
  - `CLAIMS.md` 新增 #39（位置以图片为准）；无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.8（维护版，2026-12-14）**：把芯片数量确认提前到 AI 的第一条回复。
  - `SKILL.md` 新增 §0：收到任务后第一条回复先发 `images/05-single-16m-chip.jpg`，要求用户确认单颗 16 MiB SPI；确认前不跑 `plan`/不生成镜像；
  - `GOOD_SESSION.md` 的开场加入这一步：AI 先发图确认单芯片，用户确认后再 preflight/plan；
  - README 的“用户怎么用”、PREFLIGHT、PLATFORM、MODELS、SHOWCASE、CLAIMS #38 同步改为“第一条回复”；
  - 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.7（维护版，2026-12-14）**：加入单芯片机型示例图。
  - 新增 `images/05-single-16m-chip.jpg`（748,539 字节，SHA256 `78b778e4e7a258dc4b664f3441d7fc7f30c4dee6785bafafcf5139cca060471b`）；
  - 该图是单 16 MiB BIOS 芯片机型示例（一个 8-pin 焊盘装芯片、另一个为空）；16+8 双芯片对应位置两颗都装；
  - `SKILL.md` §1、`PLATFORM.md`、`MODELS.md`、包内 README、`SHOWCASE.md`、`PREFLIGHT.md`、`CLAIMS.md` #38 均要求：AI 要求用户核查芯片数量时必须提供这张图；
  - `SHOWCASE.md` 新增“零、开始前：先确认是单颗 16 MiB BIOS 芯片”一节；功能展示仍保持四张；
  - 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.6（维护版，2026-12-14）**：强调官方 BIOS 升级工具共用 ≠ 同一主板。
  - 存在**单颗 16 MiB SPI** 与 **16 MiB + 8 MiB 双芯片**版本；本项目用编程器整片读写，只支持单颗 16 MiB；
  - `plan` 只检查镜像，不能检测实物芯片数量；`SKILL.md` §1、`PLATFORM.md`、`MODELS.md`、README、`CLAIMS.md` #37 都要求刷前由用户确认单芯片；
  - 16+8 双芯片不适用，不能把双芯片机器的 16 MiB 半片读取当成完整 dump；
  - 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.5（维护版，2026-12-14）**：用官方页面截图核对机型列表，修正两处遗漏。
  - 修正 `MODELS.md` タイプMB / タイプML 的列表：补上官方页面的 **MJ** 组
    （MB：MJH32/B-4、MJM30/B-4、MJL36/B-4、MJR37/B-4、MJE31/B-4；
    ML：MJH32/L-4、MJM28/L-4、MJL36/L-4、MJR37/L-4、MJE31/L-4）；
  - タイプMB / ML 各 15 个型名；五类合计 51 个公开型名；
  - NEC 来源从 `PC-MKM21CZG3` 示例改成精确的 `PC-MKM21CZG4` 支持页；Lenovo 补 2026-03-30 发布日；
  - `MODELS.md` 顶部标注 2026-12-14 已用浏览器截图逐页核对；`CLAIMS.md` #36 同步；
  - 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.4（维护版，2026-12-14）**：放宽公开型号数据规则，加入 NEC/Lenovo 官方机型列表。
  - 新数据边界：序列号、UUID、MAC、OA3 key、SSID、日志等唯一/私密数据仍禁止；
    公开机型/型号族/配置型番（如 `PC-MKM21CZG4`）可以引用并注明来源；
  - 新增 `references/MODELS.md`：Lenovo DS503907（M1UKT79A）机型列表 + NEC 2019 年 C-4 世代
    Mate/Mate J 的 ME/MB/ML/MA/MC 型名列表；注明 NEC 官网当前列 73A、Lenovo 列 79A 的差异；
  - `SKILL.md`、包内 README、`CLAIMS.md` #26/#35 同步数据政策；`HANDOFF` 旧口径改为“唯一标识”；
  - 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.3（维护版，2026-12-14）**：把 `--sku` 截断 MTM 误拒真实案例写进 AI 文档。
  - 真实 77A 样本 model `PC-MKM21CZG4` 与序列号记录共享前缀 `PC-MKM21CZG`；9 字符截断值
    `PC-MKM21C` 会被 `role_hint` 报 `likely serial (truncated)`，`--sku` 保守拒绝；
  - 写入 `SKILL.md` §4/§5、`FIELDS.md` SKU、`GLOSSARY.md`、`CLAIMS.md` #35 与包内 README；
  - 明确是 E4 守卫的安全优先行为、不是数据损坏；真实 79A 样本未观察到；遇到时停下报告、不绕过；
  - 无代码、无 47 条表/救砖底包改动；自检计数保持 21/8/19。
- **v1.1.2（维护版，2026-12-14）**：修 P1-1/P1-2/P1-3 与当前状态文案。
  - `bioskit.py patch` 在镜像已 47/47 且带 `--lang` / `--language-menu` 时改为非 0 退出、不写输出；
    语言/菜单未应用，改用 `lang`；不自动协调语言；
  - `same_path()` 改用 `os.path.samefile`，不存在时回退 `normcase(realpath(abspath))`；`tools/lang.py` 同步；
  - `GOOD_SESSION.md`、`SHOWCASE.md`、`TEST_PLAN.md` 的 DoD 文案补齐 `plan <回读>`；
  - 当前状态改说“自 v1.0.22 起稳定”；发版顺序、目录约定与 `CLAIMS` 同步；`regress.py` 17 → 19 项；
  - 47 条偏移表、救砖底包、补丁/身份/语言主路径不变。
- **v1.1.1（维护版，2026-12-14）**：修回读/完成判据、一个残余守卫与文档漂移。
  - `verify-readback` 的职责写清为只比 NVRAM 外；`SKILL.md` 的 DoD 增加 `plan <回读>` 核对身份/语言；
  - `--sku` 守卫现在覆盖截断的序列号前缀（`role_hint` 为 `likely serial (truncated)` 也拒绝）；
  - `scripts/regress.py` 增加截断序列号夹具，15 → 17 项；
  - 清理文档残留：NVRAM 条、测试矩阵 15 格、示例 dump 不在包内、历史 CLI 护栏描述、`SHOWCASE` 序列号长度、frontmatter `RELEASE 1.0` 等；
  - 47 条偏移表、救砖底包、CLI 主路径不变；维护模型为 DeepSeek V4.1-Flash-1214（基于 1017 会话与 v1.1.0）。
- **v1.1.0（正式发布）**：把 v1.0.1–v1.0.22 的修正整体收口，正式发一版。
  - 自 v1.0.22 起**无代码改动**：47 条偏移表、`recovery/` 救砖底包、`tools/` 实现均未动；
  - 本版内容 = v1.0.22 的全部（含 v1.0.20 的 `plan` 门槛修复 + `regress.py` 15 项、
    v1.0.21/22 的文档与覆盖边界收口），版本号升到 1.1.0、日期改 2026-12-14；
  - 1.1 的定位：**1.0 冻结的接口/输出格式/47 条表不变**；1.1 只做文档、证据分级与测试补全；
  - 未完成的上机验证项仍在：identity 全链路、39 字节逐项语义、recovery 第二台机、
    map 生效份、法语、首次开机默认值（见 README“当前版本还欠什么”与 `CLAIMS.md`）；
  - 正式发布不等于“全部验证完毕”，首屏与 `VERSION` 都写着。
- **v1.0.22**：两处口径收尾（Try3 评审第三轮）。
  - `CLAIMS.md` #27 补上 `regress` 15 项，并把该组测试的覆盖边界写清：坏 Setup 夹具走的是
    “Setup PE32 找不到”分支，`UnsupportedSection`（如 ctype=1）分支**未被随包测试直接覆盖**；
  - 交付 README 的“发版顺序”门槛补上 `regress`：`preflight` + `selftest` + `regress` 全绿；
  - ctype=1 异常分支的夹具列为后续可选补测（不阻塞）。
- **v1.0.21**：两处小缺口（Try3 评审第二轮）。
  - `PREFLIGHT.md` 与交付 README 的“解压后先跑”仍只写 preflight + selftest → 都补上
    `scripts/regress.py` 为第三层；
  - `regress.py` 原来只测平台门槛，没有测 v1.0.4 的“79A 但 Setup 读不出”路径，`CLAIMS` #22 却
    把两类都归到它：现在新增 **79A 坏 Setup 夹具**（把 Setup 压缩卷 LZMA 体弄坏）——`plan` 必须
    退出 2、打印 `not evaluated`、不打印 patch table，`patch` 必须拒绝且不落盘；共 15 项；
  - 上机验证缺口不变（identity 全链路、39 字节逐项、recovery 第二台机、map 生效份、法语、
    首次开机默认值）——包内仍列在 README “当前版本还欠什么”与 CLAIMS “未验证”。
- **v1.0.20**：修 v1.0.19 的 P0 回归 + 补 CLI 回归测试 + 清残留漂移（Try3 会话逐文件评审发现）。
  - **回归**：v1.0.4 改 `cmd_plan()` 时把 `print("! unsupported platform…") / sys.exit(2)` 误缩进到
    `if getattr(a, "inspect", False):` 分支里 → 非 79A 不加 `--inspect` 时 `plan` 不再退出，
    而是一路跑到 `_plan_report()`、按 79A 表评估并**退出 0**（77A 会显示 `5/47 applied`）；
    已把两行移回 `if plat != "nec8-79a":` 主干；
  - **为什么没被发现**：`selftest.py` 只跑字节管线、不走 CLI；v1.0.4 里说的“单测”是外部脚本、
    没随包。新增 `scripts/regress.py`（随包、10 项）：79A 正常退出 0；合成 77A 必须退出 2
    且**不打印 patch state**；`--inspect` 仍退出 2；`patch` 仍拒绝且不落盘；unknown 平台退出 2；
  - 残留漂移：`README.md`“0.x 表示接口与行为还会变”改为 1.0 口径；`SKILL.md` §8“0.x 期间”
    改“1.0 之后”、§5 停点表补 `plan not evaluated` 一行；`GLOSSARY.md` NVRAM 条目的“B 模式”；
  - 交付 README：本版包含的“B 模式”与已修口径同步；
  - 教训：**改了 CLI 就必须有 CLI 回归**；只测字节管线测不出门槛被绕。
- **v1.0.19**：“手法来源”查到了原始会话记录，从“作者陈述”升级。
  - 会话 `default-workspace/session-d888b95c…` turn 29 step 6（seq 2479）：
    用户先提假设“BIOS 是否能把深处设置放到表层”，AI 在 IFR 里查到 CSM 双问题同一 `0x1326`，
    随即提出“改可见问题的 VarOffset（2 字节）”——**因果链完整，有原始记录**；
  - `CLAIMS.md` 证据等级新增 **会话记录** 一档；#8c 从“作者陈述”升为 **会话记录**，
    注明“设计过程可查，不等于技术事实独立验证”；
  - `FIELDS.md` “官方同款”一节的出处脚注补上这条会话线索。
- **v1.0.18**：把“CSM 被官方劫持”这条说准（会话一核对后纠正）。
  - 我 v1.0.17 写“启动页的 CSM 是官方从隐藏项劫持出来的”——**说岔了**：CSM 是**样板**，不是被劫持对象；
  - 事实：官方 IFR 里同一变量（`VarOffset 0x1326`）挂了两个问题——`CSM Support`
    （QID `0x2839`，被 `SuppressIf` 挡在 `CSM Configuration`）与 `CSM`（QID `0x29F8`，`Startup` 页）；
    **“问题”和“写哪个变量”在 IFR 里是分开的**；本包劫持手法与它同构，但**CSM 本身一个字节没改**；
  - 证据：IFR 文本 + 字节层可复现（会话一给出，本机未复跑）；`CLAIMS.md` #8b 升为**离线/代码**，
    新增 #8c 把“手法灵感来源于它”单列为**作者陈述**；
  - `FIELDS.md` 新增“官方同款：一个变量挂两个问题（CSM）”一节（QID/VarOffset 表）。
- **v1.0.17**：“劫持”不是本包发明——补上官方 BIOS 的同款做法（用户提供）。
  - 事实：`启动` 页面的 **CSM** 设置原本也在隐藏项里，是联想官方把它“劫持”到启动页，
    原厂 BIOS 才控制得了——**“劫持/重绑定”是厂商自己也在用的手法**；本包只是用同一机制把
    `Above 4GB` / `CFG Lock` / `PROCHOT` 搬到高级菜单首页；
  - 落点：`GLOSSARY.md` 的重绑定条目 + CSM 条目、`INTERNALS.md` 取舍表、
    `SHOWCASE.md` §一（人话版）、`CLAIMS.md` 新增 #8b（标“作者陈述、待核对”）；
  - 代码未动。
- **v1.0.16**：再纠“解锁 vs 劫持”（用户指出，我 v1.0.15 又说过头了）。
  - ① 我写“解锁是这三个开关能调的前提”——**不对**：按原理，**不解锁、只做劫持**也能把它们
    绑到可见行上；本包只是没试过单独走这条（本包两条一起做了）；
  - ② 我写“原行随之消失 / 原选项文字消失”——**不对**：劫持**不会删掉原选项**，
    原选项还在固件里，只是那一行现在显示并控制新的功能（`SMT` 行显示 `CFG Lock`）；
  - 正确口径：**解锁**放隐藏菜单/项；**劫持**换位置（把三个开关放到高级菜单首页）；
    两件事独立可成立，本包一起做；**原选项没有消失**；
  - 改了 `GLOSSARY.md`、`SKILL.md` §4、`SHOWCASE.md` §一、`README.md`（3 处）、`CLAIMS.md` #7。
- **v1.0.15**：纠正“解锁 vs 劫持”的作用分工（用户指出，我上一版说反了）。
  - 我原来写“三个开关走的是劫持，不是解锁”——**不对**；
  - 正确：**解锁（7 条）决定这三项能不能调**（先解锁才可调）；
    **劫持（39 字节）决定它们放在哪**（搬到高级菜单首页，不用进二级菜单）；
  - 代价不变：顶掉原来那三行（`SMT` 行 → `CFG Lock`）；
  - `GLOSSARY.md`、`SKILL.md` §4、`SHOWCASE.md` §一、`README.md`、`CLAIMS.md` #7/#8 全部同步。
- **v1.0.14**：把「解锁」和「劫持/重绑定」彻底分开（用户指出仍然混用）。
  - 原来 `SKILL.md` §4 的命令表写 `解锁菜单（含重新隐藏 PPR） | patch`——**一条 patch 同时含
    7 解锁 + 1 重新隐藏 PPR + 39 字节劫持**，却叫成"解锁菜单"；
  - `GLOSSARY.md` 新增 **解锁（可见性编辑）** 条目，并把 **重绑定/劫持** 分开定义：
    解锁 = 改 SuppressIf/GrayOutIf 条件、只管显示；劫持 = 改操作数、语义改变、原行消失；
    三个开关（Above 4GB/CFG Lock/PROCHOT）走的是劫持；
  - `SKILL.md` §4 说明段改成"三件事一次做完"的分条写法；
  - `GOOD_SESSION.md`、`TEST_RESULTS.md`、`README.md`、`SHOWCASE.md` 标题同步；
  - 统一口径：**讲"解锁"时只指 7 条可见性编辑；讲整条补丁时说"菜单补丁（解锁 + 劫持）"**。
- **v1.0.13**：新增 `references/CLAIMS.md`（断言清单）。
  - 起因：v1.0.12 那次“M920q 是 79A”——从 v0.9.0 抄了 12 个版本、没人回头核对，
    用户一问才发现“继承未查”是一类系统性风险；
  - 内容：30 条主要断言，逐条标 **真机 / 离线 / 代码 / 官方 / 未验证 / 继承未查**；
    末尾列 4 条“继承未查”的历史教训（B 模式、等长=槽宽、M920 同 79A、被删的工作机制）；
  - 接入：`SKILL.md` 头部加指向；`PREFLIGHT.md` 证据表后加一句“引用前先看 CLAIMS”；
    `README.md` 目录树登记；
  - 规矩写进清单：标未验证/继承未查的**只当待办**，要么验证、要么交付时明说没验过；
    新断言按同样格式补进来并升版本；
  - 代码未动。
- **v1.0.12**：给“M920 是 79A”补上来源，并把措辞说准。
  - 用户问“是真的还是幻觉”——查证：这条从 v0.9.0 / Try1 `300_V30-交付/00_README.md` 就在，
    历代照抄，**此前从未联网核对**；
  - 现在已核对：联想官方 BIOS 更新包 DS503907 标题为
    「Flash BIOS Update - ThinkCentre M720t, M720s, M720q, M920t, M920s, M920q, M920x, ThinkStation P330 Tiny」，
    版本 M1UKT79A/1.0.0.121——**同一个包覆盖 M720 与 M920 系列**，所以“同为 79A”成立；
  - 措辞改为「M920 系列与 M720 共用同一个 BIOS 包（M1UKT 79A）；具体机型未逐台验证」——
    同包只证明固件包相同，不等于每台机器的整片 dump 都验证过；
  - `references/PLATFORM.md` 新增来源说明与链接；README/PLATFORM/MANIFEST/recovery README/
    HANDOFF 头部/SKILL 英文 description 全部同步；
  - 代码未动。
- **v1.0.11**：M920 的措辞从“跨型号未确认”改为“**可能有部分 M920 系列机型也适用**”（用户指出）。
  - 原来在 README / PLATFORM / MANIFEST / recovery README / HANDOFF 头部 / SKILL 英文 description
    共 8 处都写“M920q 同 79A 但跨型号未确认”——把可能性说成了否定；
  - 现在统一为：**M920q 同为 79A，可能有部分 M920 系列机型也适用（未逐台验证）**；
  - 安全边界保留：不要直接刷 NEC8/M720q 的 recovery/整片镜像，先用自己机器的 dump 做 `plan` 验证；
  - 代码未动。
- **v1.0.10**：`README.md` 的"能力"整段按人话重写。
  - 原来一上来是"解锁菜单 + 重绑定：7 条解锁 + 1 条重新隐藏 PPR + 39 字节重绑定"——
    机器语言，而且**根本没提"两个 PPR 选项对普通用户完全没用"**这件事；
  - 重写后：先说"能做什么"（三个开关、解除多显示支持隐藏、换语言），再单独一段讲
    **两个 PPR 相关项**（`SMT` 那一行被 `CFG Lock` 顶掉、`Lenovo DRAM PPR Tool` 被重新隐藏），
    两者都是产线/售后做内存行修复用的，普通用户完全用不上；
  - 代价单列：重绑定占掉原来三行、原选项文字消失；CSM 开着时 Above 4G 不自动置灰；
  - 改身份/辅助工具/做不到 也改成短句；`GLOSSARY.md`、`INTERNALS.md` 的 PPR 条目同步补"两个选项"；
  - 代码未动。
- **v1.0.9**：改显示菜单那段（用户指出）。
  - 原写"解锁后可以选显示设备、给核显分配显存、开多显示支持"——把**原本就有的项**
    和**这次解锁的项**混在了一起；
  - 正确：这次解除的是**「多显示支持」的隐藏**（原厂灰掉/看不见），开启后**核显与独显可以同时开**；
"选择有效显示""预指派内存大小""全部显示内存"是固件原本就有的项，不是新功能；
  - `SHOWCASE.md` §三改标题与正文并加一句注意；`GLOSSARY.md` 新增"多显示支持"条目；
  - 文档统一：凡是讲"解锁"的地方，都要说清是"解除哪一项的隐藏"，不是笼统的"可以选/可以开"。
- **v1.0.8**：`SHOWCASE.md` 里 `Chipset` 那句改为“**里面还有很多可调项目**”
  （原写“里面还有一层子项”，像在说层级结构，其实想说的是里面有一堆可调的项）。
- **v1.0.7**：改正"这三个开关怎么出现"的描述（用户指出）。
  - 原来写"厂家把这几项藏在高级菜单里，解锁后露出来"——**不准确**。
    实际是 39 字节重绑定把**已有选项行**改指到隐藏功能，所以这三个选项出现的是
    **高级菜单首页（一级菜单）**：进 BIOS → 高级菜单就能直接调，**不用进二级菜单**；
  - `SHOWCASE.md` 标题与正文改写（"解锁后，高级菜单里会多出这些" → "这三个开关被'劫持'到
    高级菜单首页"），并补一句代价：被顶替的原行（如 `SMT`）文字消失；
  - `GLOSSARY.md` 的重绑定条目、`INTERNALS.md` 的"这个 Skill 做什么"同步补上"首页/无需二级菜单"；
  - 代码未动。
- **v1.0.6**：纠正"等长"的定义（用户提供 Try3 分析后发现）。
  - `GLOSSARY.md` 原来写"新值的字符数必须与该槽的宽度完全一致"——**错**。
    `check_equal_lengths()` / `chk()` 比的是 `len(_text(...))`，即**旧文本字符数**，不是槽宽；
    救砖底包 `DmiVar0100010700` 是 10 B 槽、文本 `888888888` = 9 字符，`plan` 的 `sku=9/12`
    正是文本长度集合（槽宽是 10/23/10/21 B，见 `map` 的 `len` 列）；
  - 同一字段多副本长度不一致（9 与 12）时没有单值能满足 → `--serial` 必被拒；
  - `FIELDS.md` §等长替换补两段："字符数 ≠ 槽宽"，以及"**只检查这次要写的那几条记录**"——
    `--serial` 在未给 `--sku` 时会连 `SKU_NAMES` 一起查，而 `--model` / `--family` / `--uuid` / `--mac`
    各查各的。所以同一份 dump 上改 model 可能过、改 serial 却被拒；
  - 代码未动；preflight/selftest 照旧。
- **v1.0.5**：按用户意见把命名改回"1.0 正式版"，改用"首屏提示"承担诚实（D 项取 D2）。
  - v1.0.3 曾把名字改成"1.0 接口冻结版"；用户认为这个词别扭，且上机验证本就做不完——
    **这是个开源项目，谁有条件谁补**。所以名字回到"1.0 正式版"；
  - `README.md` 首屏新增一段：明确"接口冻结 ≠ 全部上机验证完成"，列出 5 项只能在别人机器上
    做的验证，并写明"谁有条件谁补，证据写进 PREFLIGHT 的表"；
  - `SKILL.md` §9 同步加一句开源分工；`README.md` 末尾措辞同步；
  - MANIFEST 模板保持 `vX.Y.Z`（见 VERSION），不再硬编码版本号。
- **v1.0.4**：修 `plan` 在"布局不支持"时的静默漏检（Try3 评审 B 项，经批准）。
  - 背景：`platform()` 只验 16 MiB + descriptor + 版本串；若镜像是 79A 但 Setup 所在 section
    用了不支持的压缩（如 `ctype=1`），`pe32()` 拿不到 Setup，旧版 `plan` **不打印**
    `PPR guard` / `patch state`，**却仍以退出码 0 结束**——只看退出码的 AI 会当成"诊断通过"；
  - 改法：`_plan_report()` 现在返回"未评估原因"；`cmd_plan()` 拿到原因后打印
    `! patch state could not be evaluated on this image.` + 原因，并 **退出码 2**；
    `patch_state()` / `patch` 遇到同一情况也改为明确拒绝而不是回溯崩溃；
  - 测试：新增单测——正常镜像 `_plan_report` 返回 None 且打印两行；把 `pe32` 打桩为 None 后
    返回 `Setup PE32 not found in this volume`、不打印 `PPR guard`、`cmd_plan` 退出 2；
  - 文档：`references/PLATFORM.md` 的说明从"仍退 0，要看行"改为"退出码 2，停下报告"；
  - `selftest` 8/8、`preflight` 21/21 仍全绿（改的是异常路径，不动 47 条管线）。
- **v1.0.3**：清文档版本漂移（Try3 评审发现，逐条复核属实）。
  - A1 `SKILL.md` §9 还叫"距离 1.0"、写"版本停在 0.9.x"——包已是 1.0.2；改为"1.0 之后还欠什么"；
  - A2 `README.md` 首屏"1.0 正式版：命令、输出格式与偏移表都可能继续变动"与"冻结"自相矛盾；
  - A3 `README.md` 末尾"版本停在 0.9.x 是诚实的"同上；
  - A4 `templates/MANIFEST.md` 硬编码 v1.0.0；改为 `vX.Y.Z`（见 `VERSION`），杜绝再次漂移；
  - A5 交付说明的"kimi B/C 未执行"更正为"已全部通过"（402 只影响最后一次汇报）；
  - A6 `TEST_RESULTS.md` 补上 B/C 的最终哈希；
  - C1 `README.md` "dump 放进同一个目录"与 `preflight` 的 no-unlisted-files 冲突；
    改为"放包目录之外"；
  - H1 Python 指引改为"DSH 内置绝对路径 > py -3 > python"，并说明 `py -3` 也可能是失效的壳；
  - E1 `references/PLATFORM.md` 新增"站内布局的限制"：不支持 EFI 标准压缩 ctype=1，
    遇到时 `plan` 会缺 `PPR guard`/`patch state` 两行，按"看到异常就停"处理；
  - 命名同步："1.0 正式版" → "**1.0 接口冻结版**"（D 项取 D1，见修复方案）；
  - **未做**：B（`plan` 在不支持布局时应显式回报并改退出码）留待批准后再改代码。
- **v1.0.2**：**补回被 v0.9.1 重写删掉的"工作机制"内容**（用户发现）。
  - 情况：v0.9.0 的 SKILL 有一整套说明——「这个 Skill 做什么」「patch 做什么（摘要）」
    「硬性安全规则」「副本模型（简述）」「长度/数量不是常量（含自行研判程序）」「已知限制」；
    v0.9.1 那次"精简到 156 行"把它们整块删了。当时 `交接包_V1` §五 已经记了这条风险，
    并建议"另立 references/INTERNALS.md"，之后没有落地；
  - 恢复方式：新增 `references/INTERNALS.md`——不是把旧段落塞回 SKILL，而是按"为什么"重写，
    并配上设计取舍表与「给更强模型的建议」；SKILL 头部加一句指向它；
  - 影响：规则本身没变（47 条、等长、0/47 冻结都在），补的是"让更强的 AI 能自行推理"的那层说明；
  - 数据仍只在 `FIELDS.md` 一份——INTERNALS 只写机制，不复制偏移表。
- **v1.0.1**：把 AI 验收结果装进包里。
  - 新增 `references/TEST_RESULTS.md`：**给调用本 skill 的 AI 看**——
    3 模型 × 5 需求 = 15 格矩阵、判定方法（哈希逐字节、看"没做什么"、零产物）、
    验收逼出来的规则清单、已知边界（行为验收 ≠ 逐条上机；构造身份 dump；只覆盖 79A 单芯片）；
  - SKILL 头部加一句指向它；README 目录树登记；
  - 记下 402 事故的教训：**"执行器报错"不等于"活没干"**，看到报错先看现场文件。
- **v1.0.0（首个正式版）**：把 v0.9.23 提升为 1.0。
  - 冻结：命令行接口、输出格式、47 条补丁表与救砖底包哈希；此后改动只随新版本发布；
  - 验收：V11 矩阵 15 格（3 模型 × 5 需求），最终全部通过、哈希逐字节一致；
    早期记录把 kimi 的 B/C、qwen 的 E 记成 OpenRouter provider 侧 HTTP 402 未执行，
    v1.0.3 已更正为实际完成（见 `references/TEST_RESULTS.md`）；
  - 措辞：全文"0.x 预发布"改为"1.0 正式版"，并明确写了一句"冻结不等于全都验过"——
    未上机项仍列在 `PREFLIGHT.md` 的证据表里。
- **v0.9.23（0.x 预发布）**：补上 `PPR` / `SMT` 的真实展开（用户给出，已联网核对）。
  - **PPR = Post Package Repair（后封装修复）**：DDR4/DDR5 的备用行机制，BIOS 开机时把故障行换成
    DRAM 内的备用行，分 soft / hard 两型；`PPR guard` 在 `0x4FF77`，控制入口是否在高级菜单露出；
  - **SMT = Smart Test（内存自愈/自检）**：BIOS 启动阶段的内存扫描 + 行级替换，常与 PPR 配合；
    **不是超线程**——本包里它就是被劫持的那一行（值改指向 `CFG Lock`）；
  - 术语表末尾加"来源"一节，列出 Intel 支持文档与专利 CN115705261A，避免以后又变成口口相传。

## 给验证会话的第一条指令

```bash
python scripts/preflight.py
```

必须 **21 checks, 0 failed**。失败就停，不要改 `SHA256SUMS.txt`，把失败项报告给用户。

然后读：

- `SKILL.md`
- `PREFLIGHT.md`
- `references/PLATFORM.md`
- `references/FIELDS.md`
- `references/TEST_PLAN.md`

## 只做“可用性验证”，不要刷机

建议用包内 `recovery/NEC8_79A_cleanbase_v6.bin` 做只读冒烟测试：

```bash
python scripts/bioskit.py plan recovery/NEC8_79A_cleanbase_v6.bin
python scripts/bioskit.py identity recovery/NEC8_79A_cleanbase_v6.bin --show
python scripts/bioskit.py defaults recovery/NEC8_79A_cleanbase_v6.bin --show
python scripts/bioskit.py verify-readback recovery/NEC8_79A_cleanbase_v6.bin recovery/NEC8_79A_cleanbase_v6.bin
```

预期：

- `plan`：`platform: nec8-79a`，列出身份/UUID/Setup/PPR/语言，`patch state: 47/47`；
- `identity --show`：显示 model/serial/UUID/MAC/SerialNUM；
- `defaults --show`：只查看，不写；
- `verify-readback`：同一文件对比应 0 差异；
- recovery 已 47/47，**不要对它跑 `patch`**；用 `plan` 验证即可。原始 0/47 或部分已打镜像的 `patch` 行为由 `regress` 覆盖，不在这个 recovery 验证步骤里要求。

**不要**：

- 不要刷写；
- 不要用 `defaults --now/--default`（首次开机自动写入未实现，测试两次均未成功）；
- 不要把 `recovery/` 当通用镜像。

如果验证会话有自己的 79A dump，优先对**自己的 dump** 跑 `plan`；没有就只用 recovery 做只读/无产出检查。

## 重点检查

1. `preflight` 是否 `21 checks, 0 failed`；
2. `plan` 平台识别、字段输出是否正常；
3. `identity --show` 是否显示 `SerialNUM`；
4. `defaults --show` 是否正常；
5. `SKILL.md` / `README.md` / `PREFLIGHT.md` 是否有互相矛盾；
6. 是否有缺失文件、错误路径、无法运行的命令；
7. 是否有任何地方还在暗示“首次开机设定可自动写”。

## MTM 回归（可选，只读）

如果有 `repro_mtm_clobber.py`，对包跑：

```bash
python repro_mtm_clobber.py path/to/NEC8-BIOS-Skill
```

预期：MTM 保留，输出 warning，**不是**静默覆盖。

## 已知边界

- **首次开机自动写入未实现**（测试两次均未成功）：`defaults --now/--default` 不要使用；刷后手动确认/设置 CSM=关闭、Above 4G=开启、CFG Lock 按需；
- **法语的入口是 bug 露出的**，字体确实内建，按实验性处理；其他语言未确认；
- `identity` 新代码离线验证；当前机器的 model/serial/MAC/SerialNUM 状态已验证；
- 77A 是旧版本：Lenovo 可按 Lenovo 官方升级到 79A；NEC 官方当前列 73A，不能套用 Lenovo 79A 升级；没有 77A 专用补丁；
- `recovery/` 仅 79A 的 NEC8/M720q 救砖，含原机 NVRAM/启动项/SEL；M920 系列共用同一 BIOS 包（M1UKT 79A），部分机型可能也适用（未逐台验证），不是通用镜像；可靠性未知，仅最后手段；
- 创造模式（从零构造 NVRAM，`recovery/` 救砖底包即其唯一产物 + 人工修复）**已放弃**：实现成本过高；
  00CE 最小记录属于实验/未解决；`--language-menu` 已禁用。

## 回传什么

- preflight 输出；
- `plan` 的脱敏摘要：`platform`、`lengths`、`patch state`、`language`、PPR 状态；不含真实序列号/UUID/MAC；
- 如需回传完整 `plan`，先把真实机型/序列号/UUID/MAC 替换成占位符或删去这些行；
- 任何命令报错原文；
- 文档矛盾/缺失清单；
- 不要回传真实机器身份/UUID/MAC（除非用户明确要求）。
