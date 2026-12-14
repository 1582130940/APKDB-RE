@ECHO OFF
setlocal EnableExtensions
if exist "%~dp0Tools\.icons-enabled" del /f /q "%~dp0Tools\.icons-enabled" >NUL 2>NUL
call "%~dp0Tools\cleanup.bat" uninstall >NUL 2>NUL
del /f /q "%PUBLIC%\Desktop\XML文件编辑器.lnk" >NUL 2>NUL
del /f /q "%PUBLIC%\桌面\XML文件编辑器.lnk" >NUL 2>NUL
rd /s /q "%ProgramData%\Microsoft\Windows\Start Menu\Programs\APKDB" >NUL 2>NUL
reg delete "HKCR\.apk" /f >NUL 2>NUL
reg delete "HKCR\.arsc" /f >NUL 2>NUL
reg delete "HKCR\.dex" /f >NUL 2>NUL
reg delete "HKCR\.odex" /f >NUL 2>NUL
reg delete "HKCR\*\shell\APKDB" /f >NUL 2>NUL
reg delete "HKCR\Directory\shell\apkdb" /f >NUL 2>NUL
cd /d "%USERPROFILE%" >NUL 2>NUL
exit /b 0
