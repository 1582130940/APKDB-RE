APKDB v2.1.6 使用說明
====================================================================

一、簡介
  APKDB（安卓逆手）是面向 Windows 的 Android 應用包逆向工具整合包。
  安裝後在檔案總管中透過右鍵選單呼叫 Apktool、jadx、smali/baksmali 等
  工具，可完成 APK / DEX / ODEX / JAR 的還原、重新編譯、簽章、最佳化與安裝。
  本版基於 APKDB v2.1.4（2021-07-02）整理，將內建工具鏈升級至目前上游
  穩定版本，並修正原有批次腳本中的多處缺陷。

二、環境需求
  1. Windows 7 以上（64 位元）
  2. Java 8 以上（Apktool 3 的最低需求）
  3. Java 11 以上 64 位元（jadx 1.5.7 的需求；如同時安裝多個 JDK，
     請將 JAVA_HOME 指向 Java 11 以上）
  4. .NET Framework 4.8（僅「顯示 APK 自身圖示」功能需要，缺少不影響其他功能）

三、安裝與解除安裝
  1. 執行 APKDB_v2.1.6_20261215.exe，選擇安裝路徑並解壓縮。
  2. 解壓縮完成後自動進入安裝精靈。寫入登錄檔與註冊 Shell 擴充需要管理員權限。
  3. 安裝精靈中可設定預設 APK 安裝器，並選擇是否啟用「顯示 APK 自身圖示」。
  4. 解除安裝：執行安裝目錄下的 Uninstall.exe。覆蓋安裝前會自動清理舊版殘留。

四、主要功能（檔案總管右鍵選單）
  1. .apk 檔案：反編譯、重新編譯、簽章、zipalign 最佳化、極限壓縮、
     檢視或安裝、檢視簽章資訊。
  2. 資料夾：批次反編譯、批次重新編譯、安裝或刪除 Apktool 框架檔案。
  3. .dex / .odex：Smali 反編譯與重新編譯，ODEZ 合併到 APK/JAR。
  4. .jar 檔案：檢視原始碼、反編譯。
  5. .flv / .mp4 / .mkv / .avi / .MOV / .wmv：轉換為 MP4、擷取 MP3、
     依高度壓縮為 H.264 MP4（內建 ffmpeg 9.1）。
  6. 進階選單：Java 環境變數設定、ADB / Fastboot 工具、
     boot.img 解包與打包（bootimg 工具）。

五、內建元件
  Apktool 3.0.3            smali / baksmali 3.0.10        jadx 1.5.7
  Android platform-tools 37.0.3（adb、fastboot）
  Android build-tools 37.0.0（aapt2、zipalign、apksigner）
  7-Zip 26.06              OptiPNG 0.7.8
  ApkShellext2-Plus 2.1.5（APK 圖示擴充，強式名稱簽章）
  ffmpeg 9.1（影片轉換）

六、注意事項
  1. Apktool 3 僅支援 64 位元系統，且只使用 aapt2，不再支援 aapt1。
  2. 批次腳本使用 GBK 編碼。若系統啟用「Beta: 使用 UTF-8 提供全球語言支援」，
     請先關閉該選項，或將非 Unicode 程式的語言設為中文，否則提示文字會顯示為亂碼。
  3. 工作目錄及檔案名稱建議不要包含特殊符號、空格或中文（與原版要求一致）。
  4. 本整合包不包含 JRE，請自行安裝。
  5. 本版不提供線上更新。原更新伺服器已停止服務。

七、專案網址
  https://github.com/1582130940/APKDB-RE

  本整合包僅做工具打包與腳本修復，各工具版權歸其原作者所有。
