@echo off
setlocal EnableExtensions
title 视频转换工具

if not exist "%~dp0ffmpeg.exe" (
  ECHO.
  ECHO  未找到 ffmpeg.exe，无法转换视频。
  ECHO  请将 ffmpeg.exe 放到本目录后重试：%~dp0
  ECHO.
  pause
  exit /b 1
)
if "%~1"=="" (
  ECHO.
  ECHO  用法：把视频文件拖到本脚本上，或在资源管理器右键选择“使用 APKDB 编译”。
  ECHO.
  pause
  exit /b 1
)

set "FF=%~dp0ffmpeg.exe"
set "IN=%~f1"
set "DIR=%~dp1"
set "NAME=%~n1"
set "EXT=%~x1"

:menu
cls
color 5f
ECHO.
ECHO  ============================================================
ECHO    视频转换工具  (ffmpeg)
ECHO  ============================================================
ECHO    文件：%~nx1
ECHO.
ECHO    [1] 转换视频为 MP4（直接封装，不重新编码）
ECHO    [2] 转换视频为 MP3（提取音频）
ECHO    [Y] 压缩视频（H.264 重新编码）
ECHO    [N] 不压缩，仅转换封装（同 [1]）
ECHO    [X] 退出
ECHO.
set "MU=1"
set /p "MU=请选择(回车键=1): "
if "%MU%"=="" set "MU=1"
if /i "%MU%"=="1" goto :2mp4
if /i "%MU%"=="2" goto :mp3
if /i "%MU%"=="Y" goto :vf
if /i "%MU%"=="N" goto :2mp4
if /i "%MU%"=="X" goto :eof
goto :menu

:2mp4
set "OUTEXT=.mp4"
call :setout "%NAME%"
ECHO.
ECHO  正在转换为 MP4：%~nx1
ECHO.
"%FF%" -hide_banner -y -i "%IN%" -c copy "%OUT%"
if errorlevel 1 goto :ERROR
ECHO.
ECHO  【转换完成】 %OUT%
ping 127.1 -n 2 >NUL 2>NUL
exit /b 0

:mp3
set "OUTEXT=.mp3"
call :setout "%NAME%"
ECHO.
ECHO  正在转换为 MP3：%~nx1
ECHO.
"%FF%" -hide_banner -y -i "%IN%" -vn -c:a libmp3lame -q:a 2 "%OUT%"
if errorlevel 1 goto :ERROR
ECHO.
ECHO  【转换完成】 %OUT%
ping 127.1 -n 2 >NUL 2>NUL
exit /b 0

:vf
ECHO.
ECHO   高度： 480   576   720   1080
ECHO.
set "WH=720"
set /p "WH=压缩高度(默认720): "
if "%WH%"=="" set "WH=720"
set "TT=0"
set /p "TT=开始时间，秒(默认0): "
if "%TT%"=="" set "TT=0"

set "OUTEXT=_%WH%p.mp4"
call :setout "%NAME%"

set "SS="
if not "%TT%"=="0" set "SS=-ss %TT% "

ECHO.
ECHO  正在压缩视频：%~nx1  →  高度 %WH%px
ECHO.
"%FF%" -hide_banner -y %SS%-i "%IN%" -c:v libx264 -preset fast -vf "scale=-2:%WH%" -c:a aac -b:a 128k "%OUT%"
if errorlevel 1 goto :ERROR
ECHO.
ECHO  【转换完成】 %OUT%
ping 127.1 -n 2 >NUL 2>NUL
exit /b 0

:setout
rem %1 = base name, %OUTEXT% = extension; selects a non-existing output path
set "OUT=%DIR%%~1%OUTEXT%"
if /i "%OUT%"=="%IN%" set "OUT=%DIR%%~1_out%OUTEXT%"
if exist "%OUT%" set "OUT=%DIR%%~1_2%OUTEXT%"
if exist "%OUT%" set "OUT=%DIR%%~1_3%OUTEXT%"
if exist "%OUT%" set "OUT=%DIR%%~1_4%OUTEXT%"
exit /b 0

:ERROR
title 转换失败
ECHO.
ECHO   转换失败，请检查文件是否损坏，或查看上面的 ffmpeg 错误信息。
ECHO.
pause
exit /b 1
