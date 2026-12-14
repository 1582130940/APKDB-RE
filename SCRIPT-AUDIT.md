# APKDB 批处理脚本审查与修复记录

适用版本：v2.1.6（2026-12-15）
审查对象：安装包 `APKDB_X` 目录下的全部 `.bat` / `.cmd` 脚本
审查方式：静态规则扫描（标签、跳转、变量、引号、括号、编码、行尾）结合工具实际命令行行为核对

---

## 一、总体情况

| 项目 | 数量 |
|---|---|
| 脚本总数 | 33 |
| 存在缺陷并已修复的脚本 | 12 |
| 仅需规范化编码/行尾的脚本 | 7 |
| 第三方官方脚本（AOSP / jadx，未改动逻辑） | 4 |
| 第三方封装工具脚本（APKDB 自带的外部组件） | 5 |

修复后，主流程脚本不存在重复标签、未定义跳转、自循环及括号失配。

---

## 二、v2.1.6 修复项

### 1. `D.bat` 残留 `chcp 65001`

`D.bat` 首行保留 `chcp 65001 >nul`，但同批执行的脚本均为 GBK 编码。在中文系统
默认代码页 936 下切换至 65001 会导致后续脚本输出乱码。已移除该行，恢复一致的代码页环境。

### 2. `apkdb.cmd` / `apkdb_d.cmd` 残留失效版本

- 版本选择菜单仍显示 `v2.5.0 / v2.0.3 / v2.0.0`，对应的 `apktool200.jar`、
  `apktool203.jar` 已在 v2.1.5 中删除，选中后必然报错。
- 已移除这些菜单项及对应处理分支，`[1]` 与 `[2]` 均指向 Apktool 3.0.3
  （`apktool250.jar` 与 `apktoolsk.jar`）。
- 已移除 `%rem%...`:a203`、`:a200`、`:sa203`、`:sa200` 死代码段。
- `apkdb_d.cmd` 中隐藏的 `id==33` 分支同样被移除。

### 3. 批量安装框架参数错误

`apkdb.cmd` 第 896 行调用：

```
java -jar "apktool\%apktoolx%" if /i %%q
```

`/i` 是 ShakaApktool 的扩展参数。Apktool 3.0.3 会报 `Invalid arguments`。
已改为标准写法 `if %%q`。

### 4. 框架安装回退链引用已删除的 jar

`apkdb_d.cmd` 的 `:infwk` 失败后依次尝试 `apktoolsk.jar`、`apktool200.jar`、
`apktool203.jar`。后两者已不存在，错误处理被拖长为三次失败。已精简为
`apktool250.jar` → `apktoolsk.jar` → 错误提示。

### 5. 语言包版本号与安装界面不一致

`Language.bat` 中 `Setup018` / `Setup019` 仍为 `V2.1.3`，与 `Language.bat.ini` 的
`V2.1.5` 不一致；多个语言包中 `apkd011` 仍为旧版“访问官网”链接。已统一更新为
v2.1.6，并将官网入口改为项目说明文件。

### 6. 签名失败重试分支引用已移除的 `signapk2`

v2.1.5 已用 `apksigner-shim.bat` 取代 `signapk.jar` / `signapk2.jar`，但脚本中
`%IFF%IF %ERRORLEVEL% == 1 ... set "signapk=signapk2"` 的重试逻辑仍在。已删除
这些分支以及 `set "signapk=signapk2"` 赋值。

### 7. Java 环境检测过于严格

`apkdb_d.cmd` 的 `:apktool` 入口只检查 `%JAVA_HOME%\bin`，当 `JAVA_HOME`
未设置或失效、但 `java` 已在 `PATH` 中时仍会判定未安装 Java。已改为先检查
`%JAVA_HOME%\bin\java.exe`，再回退到 `PATH` 中的 `java`。

### 8. 解码选项默认值未初始化

`apkdb_d.cmd` 中 `nosources`、`noresources`、`aapt2`、`BL` 等变量在首次进入菜单时
未定义，脚本依赖“未定义即空”的隐式行为。已在入口显式置空。

### 9. 重复标签 `:dexd_OK`

`apkdb_d.cmd` 中存在两个 `:dexd_OK` 标签，虽无 `goto` 引用，但会增加维护风险。
已保留首个定义。

### 10. 其它清理

- 移除失效的 `idoog.me` 页面跳转与页脚，改为项目说明与统一的 `[ APKDB ]` 标识。
- 删除 `Temp\Signer\signapk.jar`、`Temp\Signer\signapk2.jar`、`Update\wget.exe`
  及 `Update\log` 历史目录，减小安装包体积。
- 随包提供 `apktool\default.bat` 与 `Tools\Signer\signapk.bat` 默认配置，
  首次运行时不再需要动态生成。
- `cleanup.bat` 增加旧签名 jar 的清理。

---

## 三、v2.1.5 已完成的主要修复（沿用）

| 脚本 | 问题 | 处理 |
|---|---|---|
| `apkdb.cmd` / `apkdb_d.cmd` | Keytool2 段与查看签名段共用 `DP / DP86 / javahome / CPNV / CP` 标签，跳转进入错误分支 | 第二组标签改名为 `DP2 / DP862 / javahome2 / CPNV2 / CP2` |
| `apkdb.cmd` | 菜单 `[7]` 跳转 `APKinTool` 标签不存在 | 改为启动 `apktool.exe` 并返回主菜单 |
| `apkdb.cmd` | `:b1x` 标签重复；`:bxxx2` 条件成立时跳回自身 | 拆分 `:b1x_err`；修正循环跳转 |
| `apkdb_d.cmd` | `%dexd_ERRORLEVEL%` 拼写错误，展开为 `IF  == 1` | 改为 `%ERRORLEVEL%` |
| `apkdb_d.cmd` | `goto 230c` 目标不存在 | 移除该死跳转 |
| `odex.cmd` | 标签 `A16` 缺少冒号；28 处 Shaka 专有 `bs` 命令改为 `baksmali deodex` | 已修正 |
| `sign.bat` | 裸 `exit` 会结束调用方控制台 | 改为 `exit /b` |
| `optipng.cmd` | `%parent%` 双重引号、`%ZIP%` 未定义、缺 `exit /b` 导致落入子过程 | 已修正 |
| `install.bat` | 未提权；依赖 `find.exe`；未检测 .NET 4.8；任务栏进程被结束 | 重写为带提权、.NET 4.8 检测与明确结果提示的版本 |
| `unins.bat` | 原文件含非法 GBK 字节，卸载时重新写入注册表 | 重写为 `cleanup.bat uninstall` 模式 |
| `uninstapkico.bat` | 仍使用 `find.exe` 判断架构、旧版缓存路径 | 改为 `%PROCESSOR_ARCHITECTURE%` 与 `%LOCALAPPDATA%` |
| `seesource.bat` | `%~p1seesource.bat` 未加引号 | 已加引号 |
| `Tools\reduce.bat` | `%delang%` 为空时会切换到 `\res` 并删除目录 | 增加空值保护 |
| `Tools\JavaSet.bat` | 使用已移除的 `wmic` 修改 `PATH` | 增加可用性检测与手动配置提示 |

---

## 四、附带工具的处理

### 1. `Tools\Hosts\Hostsup.bat`（已移除）

原通过“高级工具箱 → [1] HOSTS远程更新工具”调用；脚本内全部远程更新源
（coding.net、googlehosts、vokins/yhosts、racaljk、bebasid 等）均已 404 或不可达，
且存在 `copy/ b` 拼写错误。功能已无实际意义，已删除整个 `Tools\Hosts` 目录
（含 `defined_hosts.txt`、`更新说明.txt`）并移除菜单入口，其余项目序号顺延为 1~8。

### 2. `Tools\FLV2MP4.bat`（保留并修复，随包内置 ffmpeg 9.1）

原通过 `apkdb_d.cmd` 对 `.flv/.mp4/.mkv/.avi/.MOV/.wmv` 文件的右键处理调用，原脚本依赖
`Tools\ffmpeg.exe` 而安装包未提供。本版内置 gyan.dev 的 ffmpeg 9.1（essentials，静态单文件），
保留 1/2/Y/N 四种转换模式（转 MP4、提取 MP3、H.264 压缩、直接封装）。

按 ffmpeg 9.1 实测修正的命令：

- 去掉 `-bsf:a aac_adtstoasc`：该 bitstream filter 仅适用于 AAC，遇到 MP3 等音轨会直接失败
  （`Error initializing bitstream filter`）；ffmpeg 9.1 封装 MP4 已自动处理 AAC。
- 压缩模式改为 `-c:v libx264 -preset fast -vf "scale=-2:%WH%" -c:a aac -b:a 128k`，
  避免同时出现 `-c:v copy` 与 `-vcodec libx264` 的冲突，`-ss` 置于 `-i` 前。
- MP3 提取用 `-vn -c:a libmp3lame -q:a 2`。
- 输出文件名自动避让已存在文件（`_2/_3/_4`），修正原版 `:end` 标签重复、
  MP3 模式错误执行 `REN "%TempMP3%.mp4"` 等缺陷。
- `apkdb_d.cmd` 中 6 条视频扩展名分支的路径补上引号，支持含空格的路径。

三种模式均已用 ffmpeg 9.1 实测通过（输出 MP4/MP3 正常生成）。

---

## 四之二、旧版本残留清理

`Tools\cleanup.bat` 在覆盖安装与卸载时执行，负责清理 2.1.4 / 2.1.5 安装目录中的遗留文件：

- v2.1.4 及更早：`Tools\ApkTool333\`、`Tools\apkshellext.dll`、`apktool200~241.jar`、
  `jadx\lib\*.jar`（保留 `jadx-1.5.7-all.jar`）
- v2.1.5：`Tools\Hosts\`、`Update\log\`、`Update\wget.exe`、`apktool\apktool251.jar`、
  `Temp\Signer\signapk*.jar`、`Tools\Signer\signapk*.jar`、`Temp\unjar.reg`、
  `Icon\wxzf.jpg`、`Icon\cwm.ico`、`Icon\sign.ico`、`ja2.txt`、
  `Tools\ADB\libwinpthread-1.dll`、`Temp\*.log`

已用「2.1.5 完整目录 + 模拟 2.1.4 旧文件」做覆盖安装演练：执行 `cleanup.bat` 后，
与 2.1.6 载荷逐文件比对，残留为 0。

---

## 五、使用的第三方官方脚本（保留原逻辑）

- `apksigner\apksigner.bat`、`jadx\bin\jadx*.bat`：AOSP / jadx 官方脚本，
  仅补充了 `JAVA_HOME` 失效时回退到 `PATH` 中 `java` 的处理。
- `Tools\apkshellext2\*.bat`：ApkShellext2-Plus 上游脚本，仅修复 `find.exe` 依赖。

---

## 六、已知限制

1. 批处理脚本采用 **GBK + CRLF** 编码。cmd.exe 对含中文的 UTF-8 批处理存在
   解析不稳定现象（同一脚本多次运行结果不一致），因此未做 UTF-8 转换。
   若系统启用了“Beta: 使用 UTF-8 提供全球语言支持”，请关闭该选项。
2. `apkdb.cmd` 中部分路径参数依赖资源管理器传入时自带引号，手工命令行调用时
   需自行给路径加引号。
3. `Language_en.bat.ini` 与 `Language_zh_tw.bat.ini` 使用 Big5 编码，切换语言后
   需保证控制台代码页为 950，否则中文显示为乱码。
4. 工作目录建议不含空格与中文。

---

## 七、组件版本核对（2026-12-15）

| 组件 | 版本 |
|---|---|
| Apktool | 3.0.3 |
| smali / baksmali | 3.0.10 |
| jadx | 1.5.7 |
| platform-tools | 37.0.3 |
| build-tools | 37.0.0 |
| 7-Zip | 26.06 |
| OptiPNG | 0.7.8 |
| ApkShellext2-Plus | 2.1.5.0 |
| ffmpeg | 9.1 essentials (gyan.dev) |
| 安装外壳 | 7-Zip 26.06 Installer SFX (7zSD.sfx) |
