APKDB v2.1.6 使用说明
====================================================================

一、简介
  APKDB（安卓逆手）是面向 Windows 的 Android 应用包逆向工具整合包。
  安装后在资源管理器中通过右键菜单调用 Apktool、jadx、smali/baksmali 等
  工具，可完成 APK / DEX / ODEX / JAR 的反编译、回编译、签名、优化与安装。
  本版基于 APKDB v2.1.4（2021-07-02）整理，将内置工具链升级至当前上游
  稳定版本，并修复了原有批处理脚本中的多处缺陷。

二、环境要求
  1. Windows 7 及以上（64 位）
  2. Java 8 及以上（Apktool 3 的最低要求）
  3. Java 11 及以上 64 位（jadx 1.5.7 的要求；如同时安装多个 JDK，
     请将 JAVA_HOME 指向 Java 11+）
  4. .NET Framework 4.8（仅“显示 APK 自身图标”功能需要，缺失不影响其它功能）

三、安装与卸载
  1. 运行 APKDB_v2.1.6_20261215.exe，选择安装路径并解压。
  2. 解压完成后自动进入安装向导。写入注册表和注册 Shell 扩展需要管理员权限。
  3. 安装向导中可设置默认 APK 安装器，并选择是否启用“显示 APK 自身图标”。
  4. 卸载：运行安装目录下的 Uninstall.exe。覆盖安装前会自动清理旧版残留。

四、主要功能（资源管理器右键菜单）
  1. .apk 文件：反编译、回编译、签名、zipalign 优化、极限压缩、
     查看或安装、查看签名信息。
  2. 文件夹：批量反编译、批量回编译、安装或删除 Apktool 框架文件。
  3. .dex / .odex：Smali 反编译与回编译，ODEZ 合并到 APK/JAR。
  4. .jar 文件：查看源码、反编译。
  5. .flv / .mp4 / .mkv / .avi / .MOV / .wmv：转换为 MP4、提取 MP3、
     按高度压缩为 H.264 MP4（内置 ffmpeg 9.1）。
  6. 高级菜单：Java 环境变量配置、ADB / Fastboot 工具、
     boot.img 解包与打包（bootimg 工具）。

五、内置组件
  Apktool 3.0.3            smali / baksmali 3.0.10        jadx 1.5.7
  Android platform-tools 37.0.3（adb、fastboot）
  Android build-tools 37.0.0（aapt2、zipalign、apksigner）
  7-Zip 26.06              OptiPNG 0.7.8
  ApkShellext2-Plus 2.1.5（APK 图标扩展，强名称签名）
  ffmpeg 9.1（视频转换）

六、注意事项
  1. Apktool 3 仅支持 64 位系统，且只使用 aapt2，不再支持 aapt1。
  2. 批处理脚本使用 GBK 编码。若系统启用“Beta: 使用 UTF-8 提供全球语言支持”，
     请先关闭该选项，或将非 Unicode 程序的语言设为中文，否则提示文字会显示为乱码。
  3. 工作目录及文件名建议不要包含特殊符号、空格或中文（与原版要求一致）。
  4. 本整合包不包含 JRE，请自行安装。
  5. 本版不提供在线更新。原更新服务器已停止服务。

七、项目地址
  https://github.com/1582130940/APKDB-RE

  本整合包仅做工具打包与脚本修复，各工具版权归其原作者所有。
