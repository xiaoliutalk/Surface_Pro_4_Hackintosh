# Surface Pro 4 Hackintosh — macOS 15 (Sequoia) OpenCore EFI

面向 **Surface Pro 4 / Surface Book (gen1)** 的 macOS 15 (Sequoia) OpenCore 引导 EFI：
已整合 **Marvell AVASTAR 88W8897 原生 Wi-Fi 驱动（AirportMarvell）**，并配置好 **Windows + macOS 双启动**。

> 直接使用：把仓库里的 `EFI` 文件夹复制到 SSD 的 EFI 分区（FAT32）根目录即可。
> 详细说明见 [`EFI/README.txt`](EFI/README.txt)。

## 特性

- **引导**：OpenCore 1.0.8（2026-09-27），基于 [balopez83/Surface_Pro_4_Hackintosh](https://github.com/balopez83/Surface_Pro_4_Hackintosh) 发行版 11.4.0（原 OpenCore 1.0.5），已升级全部官方组件与驱动
- **Wi-Fi**：AirportMarvell V1.1.0（macOS 15.2+ Sequoia 构建，Marvell 88W8897，PCIe `11ab:2b38`，原生 Wi-Fi 菜单，支持 WPA2-Personal / WPA2-Enterprise）
- **双启动**：OpenCore 图形菜单自动识别 Windows（`\EFI\Microsoft\Boot\bootmgfw.efi`）；`LauncherOption = Short` + `RequestBootVarRouting = true` 使 OpenCore 保持在 UEFI 启动顺序首位
- **已修复 AirportMarvell issue #1**：官方发布版 kext 含 6216 个 STAB 调试符号，部分 OpenCore 版本注入时报 `Prelinked injection AirportMarvell.kext - Invalid Parameter`；本仓库已剥离全部 STAB 符号并同步修正符号表、重定位与间接符号表
- **组件均为最新稳定版**：Lilu 1.7.2、VirtualSMC 1.3.8（含 SMCProcessor / SMCSuperIO / SMCLightSensor）、WhateverGreen 1.7.1、AppleALC 1.9.8、BlueToolFixup 2.7.2、BigSurface 1.1.0、TypeCover3 2.2.0、AMFIPass 1.4.1、CpuTscSync 1.1.2、RestrictEvents 1.1.6、FeatureUnlock 1.1.8、NVMeFix 1.1.3、HibernationFixup 1.5.4、VoodooInput 1.1.6、HoRNDIS 9.2、NullEthernet 1.0.6、ACPIKeyboard 1.0.2、ACPIBatteryManager 1.90.1、RtWlanU / RtWlanU1827

## 目录结构

```text
EFI/
├── BOOT/                          OpenCore 启动器（BOOTX64.EFI 为 Secure Boot shim，grubx64_real.efi 为 OpenCore）
├── OC/
│   ├── ACPI/                      SSDT 补丁
│   ├── Drivers/                   驱动（OpenRuntime、OpenCanopy、OpenNtfsDxe、Ext4Dxe 等）
│   ├── Kexts/                     内核扩展（含 AirportMarvell.kext）
│   ├── Resources/                 OpenCanopy 主题与音频
│   ├── Tools/                     工具（OpenShell、CleanNvram、MokManager 等）
│   ├── config.plist               默认配置 = Surface Pro 4 i3 / i5
│   ├── config-SurfacePro4-i3&i5.plist
│   ├── config-SurfacePro4-i7.plist
│   ├── config-SurfaceBook.plist
│   └── OpenCore.efi
├── OpenCore-Certificate.cer       Secure Boot 证书
├── brunch-certificate.der
└── README.txt                     完整中文使用说明
```

## 快速开始

1. 备份原 EFI 分区。
2. 将 `EFI` 文件夹复制到 SSD 的 EFI 分区（FAT32）根目录，覆盖原 `EFI`。
3. **选择正确的 config.plist**：
   - Surface Pro 4 i3 / i5（Intel HD 520）：默认 `config.plist` 即可
   - Surface Pro 4 i7（Iris 540）：把 `config-SurfacePro4-i7.plist` 复制为 `config.plist`
   - Surface Book 一代：把 `config-SurfaceBook.plist` 复制为 `config.plist`
4. macOS 版本需 **15.2 或更高**（15.x），低于 15.2 时 AirportMarvell 不会加载。
5. 开机进入 OpenCore 菜单，选择 Windows 或 macOS。

## 发布 Release

仓库自带 GitHub Actions 工作流 [`.github/workflows/release.yml`](.github/workflows/release.yml)，按版本号自动打包 `EFI` 并发布 Release。

**版本号来源**：仓库根目录的 [`VERSION`](VERSION) 文件（当前 `1.0.0`）。

### 触发方式

1. **推送 tag**（推荐，版本号取自 tag）：
   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```
2. **手动触发**：在 GitHub 仓库页面 `Actions → Release EFI → Run workflow`，可填写 `version`（留空则使用 `VERSION` 文件）。

### 工作流做了什么

1. 解析版本号并校验格式（`x.y.z` 或带后缀）
2. 运行 [`.github/scripts/check_efi.py`](.github/scripts/check_efi.py)：校验 4 个 config 引用的 kext / ACPI / 驱动 / 工具均存在、AirportMarvell 条目已启用且 Kernel 范围为 `24.2.0–24.99.99`、kext 二进制不含 STAB 调试符号
3. 下载对应版本的 OpenCore 并运行官方 `ocvalidate` 校验全部 config
4. 将 `EFI` 打包为 `EFI-v<版本>.zip`，生成 `EFI-v<版本>.zip.sha256`
5. 创建/更新 GitHub Release（tag 为 `v<版本>`，自动生成 release notes，附带上两个文件）

> 发布新版本时：更新 `VERSION` 文件（及 `README.md` 变更记录）→ 提交 → 打 tag 推送，或直接手动运行工作流并填写新版本号。

## 已知限制

- **内置蓝牙不支持**：Marvell AVASTAR 蓝牙（USB `1286:204c`）无可用开源 macOS 驱动（`Avastar.kext` / `AvastarFwLoader.kext` 保持禁用）。可插 Broadcom USB 蓝牙适配器（EFI 内已启用 `BlueToolFixup`）。
- Wi-Fi 仅支持 WPA2-Personal / WPA2-Enterprise（CCMP），不支持 WPA3-SAE、强制 PMF、TKIP 组密钥；AirDrop / Handoff / AWDL 不可用。
- AirportMarvell 上游仅在 macOS 12 实机验证过，macOS 15.2 构建通过离线检查；请保留备份 EFI。
- `config.plist` 中的序列号 / MLB / UUID 为占位值，可正常开机；iCloud / iMessage 需自行用 `macserial` 生成 MacBookPro13,1 的序列号并填写。
- Windows 端建议关闭"快速启动"；开启 BitLocker 时请先暂停保护或备份恢复密钥。

## 变更记录

- 2026-12-29：首个版本
  - 基于 balopez83/Surface_Pro_4_Hackintosh 11.4.0 升级 OpenCore 1.0.8 及全部官方 kext / 驱动 / 工具
  - 整合 AirportMarvell V1.1.0（macOS 15.2+ Sequoia 构建）
  - 剥离 AirportMarvell kext 的 STAB 调试符号（修复 issue #1）
  - 配置 Windows / macOS 双启动

## 致谢与许可

- 基础 EFI：[balopez83/Surface_Pro_4_Hackintosh](https://github.com/balopez83/Surface_Pro_4_Hackintosh)
- Wi-Fi 驱动：[Xiufeng-dev/AirportMarvell](https://github.com/Xiufeng-dev/AirportMarvell)（GPL-2.0-only）
- [OpenCorePkg](https://github.com/acidanthera/OpenCorePkg) 及 Acidanthera 各 kext（Lilu、VirtualSMC、WhateverGreen、AppleALC、BrcmPatchRAM 等）
- [BigSurface](https://github.com/Xiashangning/BigSurface)、TypeCover3 等 Surface 专用驱动

本仓库的文档与配置以 MIT 许可发布；`EFI` 目录中打包的第三方二进制（OpenCore、各 kext 等）保留各自原有许可（如 AirportMarvell 为 GPL-2.0-only，详见其上游仓库）。
