# NEC8-BIOS-MODer-Skill

> **刷机有风险，操作需谨慎。**

> **BIOS flashing carries risk; proceed with caution.**

NEC8/m720q及其姊妹机型专用的BIOS修改技能包，可以更改语言、解锁BIOS隐藏项目，也可以将一些设置项目转移到一级菜单。

A BIOS modification skill pack made for the NEC8/m720q and its sibling models. It can change the BIOS language, unlock hidden BIOS items, and move some settings to the top-level menu.

还附赠一个增强泛化能力的辅助技能包，建议非必要情况不要交给AI，留着备用就好。

It also comes with a companion skill pack for improving generalization; unless necessary, we recommend not handing it to the AI and just keeping it in reserve.

---

本技能包是纯纯的AI大粪，制造过程中人类只负责:

This skill pack is pure AI slop. During its creation, the human was only responsible for:

1. 提供所需文件

   Providing the required files.

2. 描述任务目标

   Describing the task goals.

3. 手动操作编程器，拍照/口述回传实机运行效果。

   Manually operating the programmer, and taking photos / relaying verbally how it actually behaves on the real machine.

4. 撰写这个文档（ReadMe_For_Human.md）的中文部分。

   Writing the Chinese part of this document (ReadMe_For_Human.md).

剩下都是Deep Seek V4.1 Flash 1017 / 1214 产出。

Everything else was produced by Deep Seek V4.1 Flash 1017 / 1214.

无论如何都只建议把这个技能包交给Deep Seek Harness或类似的AI工具，不建议使用人脑解析。

In any case, we only recommend handing this skill pack to Deep Seek Harness or a similar AI tool; we do not recommend trying to parse it with the human brain.

具体效果图如下：

Screenshots of the results are below:

![BIOS System Overview showing the machine and identity fields (host model NEC8&M720Q, UUID, MAC) that can be edited](images/system-overview-editable-identity.jpg)

![Device menu with the hidden Chipset entry unlocked](images/chipset-menu-unlocked.jpg)

![Display menu with Multi-Display Support unlocked so the iGPU and discrete GPU can output at the same time](images/display-menu-multi-display.jpg)

![Advanced menu showing the hijacked entries (Above 4GB MMIO, CFG Lock, Bi-directional PROCHOT#) and unlocked hidden items](images/advanced-menu-hijacked-entries.jpg)

顺便宣传下我的Tiny5 3D打印顶盖项目

On a side note, a plug for my Tiny5 3D-printed top-cover project:

Makerworld中国站：https://makerworld.com.cn/zh/models/3322947-lian-xiang-tiny5ji-xing-san-re-ding-gai-gao-huan-y#profileId-4025648

MakerWorld (International): https://makerworld.com/zh/models/3756879-lenovo-tiny5-model-cooling-top-cover-high-fidelity#profileId-4324085

提供3mf文件、STEP文件以及Solidworks 2024 制作的.sldprt源文件。

It provides 3MF files, STEP files, and a .sldprt source file made in Solidworks 2024.

![Tiny5 with a fully transparent top cover installed, showing the internal fan and heatsink through it](images/tiny5-transparent-top-cover.jpg)

![White 3D-printed Tiny5 top cover installed, with honeycomb ventilation openings](images/tiny5-3d-printed-top-cover.jpg)

## 进 BIOS / Entering BIOS

联想和 NEC 机型的进 BIOS 方式不同；开机时同时按 F1、F2，确保正常进入 BIOS。

Lenovo and NEC machines use different keys to enter the BIOS; press F1 and F2 together at boot to reliably enter the BIOS.

## 许可 / License

除另有说明外，本仓库的原创文档、图片和脚本采用 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 许可。第三方内容（例如 NEC/Lenovo 官方 BIOS/固件、包内 `recovery/` 底包所含的厂商固件、MakerWorld 项目文件）不在本许可范围内，遵循其各自的条款。使用前请同时遵守包内文档的风险与安全说明。

Unless otherwise noted, the original documentation, images, and scripts in this repository are licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Third-party materials (for example NEC/Lenovo official BIOS/firmware, vendor firmware contained in the bundled `recovery/` image, and the MakerWorld project files) are not covered by this license and remain under their own terms. Follow the risk and safety notes in the package documentation before use.
