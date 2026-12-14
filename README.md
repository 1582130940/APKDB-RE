# APKDB v2.1.6 重制版

APKDB（安卓逆手）是面向 Windows 的 Android 逆向工具包。安装后通过资源管理器右键菜单调用 Apktool、jadx、smali/baksmali 等工具，完成 APK / DEX / ODEX / JAR 的反编译、回编译、签名、优化与安装。

基于 APKDB v2.1.4（2021-07-02）整理，保持原有目录结构、右键菜单与批处理入口不变，升级内置工具并修复脚本问题。

## 组件

| 组件 | 版本 | 上游 |
|---|---|---|
| Apktool | 3.0.3 | [iBotPeaches/Apktool](https://github.com/iBotPeaches/Apktool/releases/tag/v3.0.3) |
| smali / baksmali | 3.0.10 | [google/smali](https://github.com/google/smali/tree/3.0.10)（源码构建，依赖取自 [Google Maven](https://maven.google.com/web/index.html)） |
| jadx | 1.5.7 | [skylot/jadx](https://github.com/skylot/jadx/releases/tag/v1.5.7) |
| platform-tools（adb / fastboot） | 37.0.3 | [platform-tools_r37.0.3-win.zip](https://dl.google.com/android/repository/platform-tools_r37.0.3-win.zip) |
| build-tools（aapt2 / zipalign / apksigner） | 37.0.0 | [build-tools_r37_windows.zip](https://dl.google.com/android/repository/build-tools_r37_windows.zip) |
| 7-Zip | 26.06 | [7-zip.org](https://www.7-zip.org/download.html) |
| 安装外壳 `7zSD.sfx` | 26.06 | [LZMA SDK 26.06](https://github.com/ip7z/7zip/releases/download/26.06/lzma2606.7z) |
| OptiPNG | 0.7.8 | [optipng-0.7.8-win32.zip](https://sourceforge.net/projects/optipng/files/OptiPNG/optipng-0.7.8/) |
| ApkShellext2-Plus | 2.1.5 | [MaterDawn/ApkShellext2-Plus](https://github.com/MaterDawn/ApkShellext2-Plus)（源码重编译，强名称签名） |
| ffmpeg | 9.1 essentials | [ffmpeg-9.1-essentials_build.zip](https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-9.1-essentials_build.zip) |
| bootimg | 2015 | APKDB 原包自带 |

## 环境要求

- 64 位 Windows
- Java 8 及以上（Apktool 3 要求）；64 位 Java 11 及以上（jadx 1.5.7 要求）
- .NET Framework 4.8（仅“显示 APK 自身图标”功能需要）

## 安装

运行 `APKDB_v2.1.6_20261215.exe`，选择安装目录，解压后自动进入安装向导。写入注册表和注册 Shell 扩展需要管理员权限，向导会自动请求提权。

- 图标功能为可选项，安装结果记录在 `install.log`
- 覆盖安装会自动清理旧版本，无需手动卸载
- 卸载：运行安装目录下的 `Uninstall.exe`

## 其他

- 脚本审查与修复记录：[SCRIPT-AUDIT.md](SCRIPT-AUDIT.md)
- 重新打包脚本与说明：[build/README.md](build/README.md)
