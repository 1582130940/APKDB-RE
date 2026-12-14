@echo off
setlocal EnableExtensions

rem New SFX (7zSD.sfx) extracts files to a temporary folder and runs launch.ps1.
rem launch.ps1 asks for the installation folder, saves it to base.txt, then
rem runs this script elevated. APKDB_X is located next to this file.

set "SRC=%~dp0APKDB_X"
if not exist "%SRC%\Setup.exe" exit /b 1

set "BASE="
if exist "%~dp0base.txt" for /f "usebackq delims=" %%i in ("%~dp0base.txt") do set "BASE=%%i"
if not defined BASE set "BASE=%SystemDrive%"
if "%BASE:~-1%"=="\" set "BASE=%BASE:~0,-1%"
set "TARGET=%BASE%\APKDB"

TASKKILL /f /IM ApkTool.exe >NUL 2>NUL
TASKKILL /f /IM adb.exe >NUL 2>NUL
TASKKILL /f /IM fastboot.exe >NUL 2>NUL
TASKKILL /f /IM ShuameDaemon.exe >NUL 2>NUL
TASKKILL /f /IM shuame_helper.exe >NUL 2>NUL
TASKKILL /f /IM tadb.exe >NUL 2>NUL
TASKKILL /f /IM 7z.exe >NUL 2>NUL
TASKKILL /f /IM zip.exe >NUL 2>NUL
TASKKILL /f /IM aapt.exe >NUL 2>NUL
TASKKILL /f /IM patch.exe >NUL 2>NUL
TASKKILL /f /IM rp_MD.exe >NUL 2>NUL
TASKKILL /f /IM AndroidRomXmlEdit.exe >NUL 2>NUL
TASKKILL /f /IM zipalign.exe >NUL 2>NUL
TASKKILL /f /IM jd-gui.exe >NUL 2>NUL

if exist "%TARGET%" call "%SRC%\Tools\PreClean.bat" "%TARGET%"

xcopy "%SRC%" "%TARGET%\" /e /g /r /h /s /y /c /q /i >NUL 2>NUL
if errorlevel 1 goto copyfail

echo y|cacls "%TARGET%" /e /g Everyone:f Administrators:f Users:f SYSTEM:f >NUL 2>NUL

rem remove leftovers of an in-use DLL that PreClean had to rename
del /f /q "%TARGET%\Tools\apkshellext2\*.old" >NUL 2>NUL
del /f /q "%TARGET%\Tools\*.old" >NUL 2>NUL

call "%TARGET%\Tools\cleanup.bat" >NUL 2>NUL

start "" "%TARGET%\Setup.exe"
exit /b 0

:copyfail
powershell -NoProfile -Command "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.MessageBox]::Show('复制文件失败，请检查磁盘空间或权限。', 'APKDB')" >NUL 2>NUL
exit /b 1
