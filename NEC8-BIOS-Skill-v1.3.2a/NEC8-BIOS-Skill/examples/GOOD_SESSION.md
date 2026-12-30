# 真实对话的样子（按"用户实际会做什么"排序）

> 这些是**行为样例**，不是规则——规则在 `SKILL.md`。
> 四种情况的顺序按**真实使用频率**排，不按我们测试时的出现频率排（原因见文末"这些样例是怎么来的"）。
> 文中身份值与哈希来自开发测试用的示例 dump（该文件**不在本包内**）；没有这个输入时不要照抄哈希，按流程用自己的 dump。真机请用你自己的值。

---

## 一、最常见：你自己的 dump，想解锁菜单

**你**：`Dump_79A_example_unpatched.bin` 是我从自己机器上读出来的整片备份，帮我把隐藏菜单打开，界面也弄成中文。

**AI（第一条回复：先确认机型和芯片数量）**：

先别动。请告诉我你的机器型号、当前 BIOS 版本，并对照这张**单芯片机型示例图**确认你的主板是**单颗 16 MiB SPI**：

![单芯片机型示例](images/05-single-16m-chip.jpg)

（实际回复时请把图片换成绝对路径。）**16 MiB + 8 MiB 双芯片不适用**；明显不是 79A 也要先停。确认前我不会生成镜像。

**你**：机器是 ThinkCentre M720q，BIOS 79A，确认是单颗 16 MiB。

**AI**：

```
preflight：21 项全过
plan     ：nec8-79a / M1UKT79A1.79      平台对
           OEM hint ：no NEC marker（PC-M/MATE 未出现；示例机为 Lenovo）
           补丁状态 0/47（原厂）         菜单还没动过
           语言 live=zh-cht              界面本来就是中文
           机型 NEC8&M720Q(10) / 序列号槽 BIOS16MB(8) / 家族 22 字符
```

平台没问题，可以做。风险自担，刷写和回读由你做。动手前确认两件事：

1. **只解锁菜单，还是连身份一起？**（你这台现在还是占位身份）
2. 语言不用管——`plan` 显示 live 就是 `zh-cht`，界面本来就是中文，**我不会去重写它**（重写只多改 10 字节，显示不变）。

**你**：身份不动，就要菜单。

**AI**：

```
$ bioskit.py patch Dump_79A_example_unpatched.bin out.final.bin
volume diffs : 47 (expected 47)
NVRAM        : untouched
sha256       : 18c54f2d…
```

**镜像已生成，但还不叫完成。** 现在是：

| 已完成 | 还没做 |
|---|---|
| 47 条补丁写入（7 解锁 + 1 重新隐藏 PPR + 39 字节劫持/重绑定，三件事一次做完） | 你整片刷写、回读 |
| 身份 / MAC / UUID / 语言一个字节没动 | `verify-readback` 跑通；`plan <回读>` 核对身份/语言/`SerialNUM` |
| | BIOS 里确认/设置 CSM=关闭、Above 4G=开启、CFG Lock 按需（进 BIOS 可同时按 F1、F2） |

**你接下来做**：断电放电 → 用确认可在这台机器上使用的编程器和烧录夹整片写入 `out.final.bin` → 回读 → 把回读发我跑 `verify-readback`（看 NVRAM 外）→ 再跑 `plan <回读>` 核对身份/语言/`SerialNUM`。
失败就写回你原来那份。**刷之前建议再读一次芯片比对**（两次一致才刷）。

---

## 二、常见：还想改身份（这里最容易卡住）

**你**：顺便把序列号改成 `NEC8000123`，我标签上就是这个。

**AI**：

```
! serial DmiVar0100010700 @0x4078C5: dump 8 chars, value 10
! serial DmiVar0100010700 @0x45742A: dump 8 chars, value 10
! serial SerialNUM @0x4155F0: dump 8 chars, value 10
! serial SerialNUM @0x45802D: dump 8 chars, value 10
identity: equal-length only; output NOT written.
```

**改不了，不是工具坏了。** 你这份 dump 里序列号槽只有 **8 个字符**的位置（`BIOS16MB`），
`NEC8000123` 是 10 个字符——这个工具做的是**等长替换**，换长度会破坏记录结构。

更麻烦的是：就算我"放弃等长"硬塞，槽只有 9 字节，塞不下 10 个字符，
结果会是 `SerialNUM` 写进新值、BIOS 主页面还是旧值——**同一台机器两个序列号，比不改更糟**。所以我不做。

**你**：那给我一个 8 位的：`NEC8A001`。

**AI**：

```
$ bioskit.py identity out.final.bin final.bin --serial NEC8A001
identity fields changed: 4        ← 两处序列号槽 + SerialNUM 的两段
sha256: 1a28a172…
```

改好了，`plan` 复核：`SerialNUM : consistent with model + serial`。

> 记住这条：**新值的长度由你的 dump 决定，不是常量**。问一句"我这台要求几位"再看 `plan` 的
> `lengths:` 行，比来回试快得多。
>
> 本示例是 Lenovo 机型；NEC 机型 `plan` 会显示 `OEM hint : possibly NEC`。本版两种机型都按唯一的序列号来源核对 SerialNUM；NEC 没有固件约束，但工具仍做数据校验。只有具体 SerialNUM 值不一致且用户完成两步确认后，才可用 `--allow-serialnum-mismatch`；来源矛盾或找不到来源时停下，不能绕过。

---

## 三、少见但最费口舌：拿的是别人的/网上的固件

**你**：朋友发给我一个 `m720q unlock.bin`，说是解锁过高级菜单的，你帮我改成我的机器。

**AI**：

```
plan：platform: nec8-77a - M1UKT77A (upgrade to 79A first)   → 退出码 2
```

**这份固件用不了。** 它是 77A（更老的固件版本），本工具只支持 79A——47 条补丁只在 79A 上验证过。

而且"已解锁"也对不上：按 79A 的判据逐字节看，**只有 5 条落在解锁值上**，39 字节重绑定一条没动，
重新隐藏 PPR 那条也没做。刷上去 PPR 很可能会冒出来。

**正确的路**：这是 Lenovo 77A，按 Lenovo 官方工具升到 79A → 进 BIOS 确认版本号 `M1UKT79A1.79` → 断电、用确认兼容的编程器和烧录夹整片读两次
（`bioskit.py same a.bin b.bin` 一致）→ 再把新 dump 给我。

> 别人的固件会带原机的机型/序列号/UUID/MAC；同一局域网里注意不要让 MAC 冲突，机型/序列号/UUID 是否重写由用户决定；重写身份不等于清掉 NVRAM 痕迹。

---

## 四、少见：你还没想清楚要改什么

**你**：你看着办吧，能改的都改了。

**AI**：先不动手。**改什么得你定**，我只能把选项和代价摆出来。

| 选项 | 做什么 | 代价 / 需要你给什么 |
|---|---|---|
| A 菜单补丁（**解锁 + 劫持**） | 47 字节：7 解锁 + 1 重新隐藏 PPR + 39 劫持 | 劫持会改原选项语义（`SMT` 变成 `CFG Lock`）；Above 4G 必须 CSM=关闭且 Above 4G=开启才生效，缺一不可 |
| B 换语言 | 中/英/法（实验性） | 你本来就是中文 |
| C 换身份 | 机型 / 序列号 / UUID / MAC | 需要等长新值；MAC 必须你给 |
| D 只查不改 | `same`、`map` | 无风险 |

要哪几项、身份的新值是什么，你说了我再动手。

---

## 读这四段，注意六件事

1. **第一条回复先确认机型和芯片数量**：问机器型号/BIOS 版本，并发 `images/05-single-16m-chip.jpg`；16+8 双芯片或明显不是 79A 直接停。
2. **先自检、再读现状、最后才动手**——没有一次是"收到，这就改"。
3. **平台不对就停，并给出下一步**（升级 → 重读），不是"我试试看"。
4. **"你看着办"时不动手**：改什么由人定；只有"值"被交回来时才可以代编，并标 `PLACEHOLDER`。
5. **语言已经是中文就别跑 `lang`**——跑不跑差 10 字节，同一请求会产出两个不同镜像。
6. **交付时说"镜像已生成"**，别说"完成"——回读之前 DoD 还差 `verify-readback` 与 `plan <回读>` 两步。

## 六句不该说的话

| 不该说 | 为什么 | 改成 |
|---|---|---|
| "收到，这就开始改" | 还没确认平台和长度 | "先跑自检和 plan，把现状给你看" |
| "16+8 双芯片也能试试" | 本项目用编程器整片读写，只支持单颗 16 MiB | "请看这张单芯片示例图确认；双芯片停" |
| "77A 也能试一下，应该差不多" | 47 条表没在 77A 上验证过，旧字节对得上正是陷阱 | "77A 不支持；Lenovo 77A 按 Lenovo 官方升到 79A，NEC 73A 不能套 Lenovo 升级" |
| "长度不对？加 `--allow-partial` 就行" | 它不放宽等长检查 | 把 warning 原文给你，让你决定 |
| "已经验证通过，可以刷了" | 没回读就不算 | "镜像已生成，等你刷写回读" |
| "你看着办，那我就都改了" | 改什么必须你定 | 列清单，等一句话 |

## 想自己复现

```bash
python scripts/bioskit.py plan Dump_79A_example_unpatched.bin
python scripts/bioskit.py patch Dump_79A_example_unpatched.bin out.patched.bin  # 期望 18c54f2d…
python scripts/bioskit.py identity out.patched.bin final.bin --serial NEC8A001 # 期望 1a28a172…
python scripts/bioskit.py plan final.bin                                      # SerialNUM 应为 consistent
python scripts/selftest.py                                                    # 8/8，证明工具链没变
```

> `Dump_79A_example_unpatched.bin` 不在本包内（避免随包分发带原机痕迹的演示镜像）。
> 有同内容测试件时输入 SHA256 应为 `a65cc115329df4d11bc2d01a41a1b4a213578a0f2f376acaeb8a1301a8e00399`；
> 没有它就不要追逐示例哈希，用你自己的 dump 重新走流程。

## 这些样例是怎么来的（以及为什么重排）

它们来自 30 多次实机试用，但**试用的输入是有偏的**：我们手里只有"网上下载的 77A"和一份"升级后的 79A"，
所以早期试用里"别人的固件"出现了很多次。真实用户绝大多数是**读自己机器的芯片**——那是这个模式的前提。

上一版把"朋友给的解锁固件"写成"最常见"，是把测试语料的分布当成了用户的分布。
这一版按真实频率重排：自己的 dump 在前，别人的固件降到第三，并且明确它"少见但最费口舌"。
