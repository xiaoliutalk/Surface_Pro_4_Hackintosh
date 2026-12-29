Surface Pro 4 / Surface Book (gen1) — macOS 15 (Sequoia) OpenCore EFI
=====================================================================
Wi-Fi 已整合（AirportMarvell） + Windows / macOS 双启动已配置

一、来源
--------
- 基础 EFI：balopez83/Surface_Pro_4_Hackintosh 发行版 11.4.0（EFI_OC105_r11.4.0.7z）
  原版 OpenCore 1.0.5，支持 macOS 10.15 – 15.x
- 无线网卡驱动：Xiufeng-dev/AirportMarvell V1.1.0
  macOS 15.2+ Sequoia 构建（Darwin 24.2.0 – 24.99.99，x86_64）

二、相对原版的改动
------------------
1. 新增 EFI/OC/Kexts/AirportMarvell.kext
   （Marvell AVASTAR 88W8897，PCIe 11ab:2b38，原生 Wi-Fi 菜单）
2. 在 config.plist、config-SurfacePro4-i7.plist、config-SurfaceBook.plist
   的 Kernel -> Add 中各新增一项（其余 kext 顺序不变）：
     BundlePath     : AirportMarvell.kext
     ExecutablePath : Contents/MacOS/AirportMarvell
     PlistPath      : Contents/Info.plist
     MinKernel      : 24.2.0
     MaxKernel      : 24.99.99
     Enabled        : true
   原版自带的 Avastar.kext / AvastarFwLoader.kext 保持禁用（Enabled=false），不冲突。
3. 已将落后的官方组件升级到最新稳定版（2026-12）：
     OpenCore       1.0.5 -> 1.0.8（OpenCore.efi、BOOT 启动器 grubx64_real.efi、
                     全部 Drivers / Tools 同步更新）
     Lilu           1.7.1 -> 1.7.2
     VirtualSMC     1.3.7 -> 1.3.8（含 SMCProcessor / SMCSuperIO / SMCLightSensor）
     WhateverGreen  1.7.0 -> 1.7.1
     AppleALC       1.9.5 -> 1.9.8
     BlueToolFixup  2.7.1 -> 2.7.2
   OpenCore 1.0.8 配套改动：UEFI -> Drivers 每项补 HideVerbose=false；
   ext4 驱动由 ext4_x64.efi 更名为 Ext4Dxe.efi 并同步修改配置。
   全部配置已用 OpenCore 1.0.8 官方 ocvalidate 校验通过。
   其余组件（AirportMarvell 1.1.0、BigSurface 1.1.0、TypeCover3 2.2.0、
   AMFIPass 1.4.1、CpuTscSync 1.1.2、RestrictEvents 1.1.6、FeatureUnlock 1.1.8、
   NVMeFix 1.1.3、HibernationFixup 1.5.4、VoodooInput 1.1.6、HoRNDIS 9.2、
   NullEthernet 1.0.6、ACPIKeyboard 1.0.2、ACPIBatteryManager 1.90.1）
   均为当前最新版本，未改动。
4. 修复 AirportMarvell issue #1：官方发布的 Sequoia 构建 kext 二进制带有 6216 个
   STAB 调试符号（总 8823 个符号，其中第一个 _kmod_info 是值为 0 的调试符号），
   导致部分 OpenCore 版本注入时报告
   "Prelinked injection AirportMarvell.kext - Invalid Parameter" 而无法加载。
   已从 Contents/MacOS/AirportMarvell 中剥离全部 STAB 符号并同步修正
   LC_SYMTAB / LC_DYSYMTAB 符号计数、5166 条外部重定位与 37 项间接符号表
   的符号编号（剩余 2607 个符号，与自编译无调试版结构一致）；
   代码段、数据段、Info.plist 均未改动，文件大小不变。
   （注：OpenCore 1.0.8 自 0.6.2 起 KextFindKmodAddress 会跳过 STAB 符号，
   原版 kext 在 1.0.8 下大概率也能注入；剥离后结构等同常规发布版，更稳妥。）

三、选择正确的 config.plist（很重要）
--------------------------------------
- config.plist（默认）= Surface Pro 4 i3 / i5（Intel HD 520）
- Surface Pro 4 i7（Iris 540）：把 config-SurfacePro4-i7.plist 复制为 config.plist
- Surface Book 一代：把 config-SurfaceBook.plist 复制为 config.plist
用错配置会导致核显/睡眠异常，甚至开机重启。

四、安装步骤
------------
1. 备份原 EFI 分区（ESP）。
2. 把整个 EFI 文件夹复制到 SSD 的 EFI 分区（FAT32）根目录，覆盖原 EFI。
3. macOS 必须为 15.2 或更高（15.x）。低于 15.2 时 AirportMarvell 不会加载。
4. 原版支持 Secure Boot 开启（需按仓库 Chapter 7 在 MokManager 中登记
   EFI/OpenCore-Certificate.cer），关闭 Secure Boot 也可正常启动。

五、Windows + macOS 双启动（已配置好，无需改动）
------------------------------------------------
- Misc -> Security -> ScanPolicy = 0：扫描所有文件系统（含 NTFS）
- UEFI -> Drivers 含 OpenNtfsDxe.efi：可读取 Windows 的 NTFS 分区
- Misc -> Boot -> ShowPicker = true，Timeout = 7，OpenCanopy 图形菜单
- Misc -> Boot -> LauncherOption = Short：OpenCore 自动注册并保持在 UEFI 启动顺序首位
- UEFI -> Quirks -> RequestBootVarRouting = true：防止 Windows 改写启动顺序
- Misc -> Security -> AllowSetDefault = true：菜单中 Ctrl+Enter 可设默认启动项
启动流程：开机 -> OpenCore 菜单 -> 选 “Windows”（自动识别
\EFI\Microsoft\Boot\bootmgfw.efi）或 “macOS”。
若 UEFI 启动菜单里没有 OpenCore：开机按住 音量+ + 电源 进入 UEFI，
在 Boot configuration 中把 OpenCore 调到第一位；或进入 UEFI Shell（FN+F1）
执行：bcfg boot add 0 FS0:\EFI\OC\OpenCore.efi "OpenCore"
Windows 端注意：
- 关闭“快速启动”（Fast Startup）
- 开启 BitLocker 时请先暂停保护或备份恢复密钥，否则更新 OpenCore 后可能要求恢复密钥

六、Wi-Fi 说明
--------------
- 仅匹配 Surface Pro 4 的 Marvell AVASTAR 88W8897（11ab:2b38）
- 支持 WPA2-Personal / WPA2-Enterprise（CCMP）
- 不支持 WPA3-SAE、强制 PMF、TKIP 组密钥；AirDrop / Handoff / AWDL 不可用
- 上游仅在 macOS 12 Monterey 实机验证过 V1.0.0；macOS 15.2 构建只通过离线
  构建/布局/符号检查，未实机验证。若无法加载，请用备份 EFI 恢复。
- 原版 RtWlanU.kext / RtWlanU1827.kext（USB 无线网卡）与 AirportMarvell 不冲突

七、SMBIOS（重要）
------------------
config.plist 中序列号/MLB/UUID 为占位值（W00000000001 等），可以正常开机，
但 iCloud / iMessage 等服务需要唯一序列号：
用 OpenCore 的 macserial 生成 MacBookPro13,1 的 Serial + MLB，并自行填写
ROM（网卡 MAC）和 SystemUUID（可用 uuidgen）。
