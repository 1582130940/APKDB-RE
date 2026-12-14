# -*- coding: utf-8 -*-
"""Build APKDB v2.1.6 from the extracted v2.1.5 payload plus upstream updates.

Inputs (relative to this file):
  base/APKDB_X/                    extracted payload of APKDB_v2.1.5_20261119.exe
  dl/7zSD.sfx                      7-Zip 26.06 installer SFX module (LZMA SDK)
  dl/platform-tools_r37.0.3-win.zip
  stage/pt/                        extracted platform-tools 37.0.3
  overrides/                       rewritten scripts and documentation

Output:
  build/APKDB_X/                   assembled payload
  dist/APKDB_v2.1.6_20261215.exe   installer
"""
import os, re, shutil, subprocess, sys, time

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, 'base', 'APKDB_X')
BUILD = os.path.join(BASE, 'build')
PAYLOAD = os.path.join(BUILD, 'APKDB_X')
DL = os.path.join(BASE, 'dl')
STAGE = os.path.join(BASE, 'stage')
OVR = os.path.join(BASE, 'overrides')
SFX_MODULE = os.path.join(DL, '7zSD.sfx')
DIST = os.path.join(BASE, 'dist')
OUT_EXE = os.path.join(DIST, 'APKDB_v2.1.6_20261215.exe')
SEVEN = r'C:\Program Files\7-Zip\7z.exe'
VERSION = '2.1.6'
DATE = '2026-12-15'

log = []
def say(msg):
    log.append(msg)
    print(msg)

def rd(path, enc='gbk'):
    raw = open(path, 'rb').read()
    if raw.startswith(b'\xef\xbb\xbf'):
        raw = raw[3:]
    return raw.decode(enc)

def wr(path, text, enc='gbk'):
    import ctypes
    if enc == 'utf-8-sig':
        data = b'\xef\xbb\xbf' + text.encode('utf-8')
    else:
        data = text.encode(enc)
    if os.path.exists(path):
        try:
            ctypes.windll.kernel32.SetFileAttributesW(str(path), 0x80)
        except Exception:
            pass
        try:
            with open(path, 'r+b') as f:
                f.seek(0)
                f.write(data)
                f.truncate()
                return
        except OSError:
            pass
    open(path, 'wb').write(data)

def patch(path, pairs, enc='gbk', label=None):
    text = rd(path, enc)
    for old, new in pairs:
        if old not in text:
            raise SystemExit('MISS %s: %r' % (path, old[:90]))
        text = text.replace(old, new)
    wr(path, text, enc)
    say('[patch] %s%s' % (os.path.relpath(path, BUILD),
                          (' (%s)' % label) if label else ''))

def substitute_regex(path, regex, repl, enc='gbk', count=0):
    text = rd(path, enc)
    text2, n = re.subn(regex, repl, text, count=count, flags=re.M)
    if n == 0:
        raise SystemExit('REGEX MISS %s: %r' % (path, regex))
    wr(path, text2, enc)
    return n

def copy_file(src, dst, enc=None, text=None):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if text is not None and enc is not None:
        wr(dst, text, enc)
        return
    shutil.copy2(src, dst)

# ---------------------------------------------------------------- start
if os.path.isdir(BUILD):
    subprocess.run(['cmd', '/c', 'rmdir', '/s', '/q', BUILD], capture_output=True)
os.makedirs(BUILD)
shutil.copytree(SRC, PAYLOAD)
shutil.copy2(os.path.join(BASE, 'base', 'D.bat'), os.path.join(BUILD, 'D.bat'))
say('[1] payload copied: %d files' % sum(len(f) for _, _, f in os.walk(PAYLOAD)))

# ---------------------------------------------------------------- platform-tools 37.0.3
pt = os.path.join(STAGE, 'pt', 'platform-tools')
for name in ('adb.exe', 'fastboot.exe', 'AdbWinApi.dll', 'AdbWinUsbApi.dll'):
    copy_file(os.path.join(pt, name), os.path.join(PAYLOAD, 'Tools', 'ADB', name))
copy_file(os.path.join(pt, 'adb.exe'), os.path.join(PAYLOAD, 'Tools', 'ApkTool', 'adb.exe'))
copy_file(os.path.join(pt, 'AdbWinApi.dll'), os.path.join(PAYLOAD, 'Tools', 'ApkTool', 'AdbWinApi.dll'))
copy_file(os.path.join(pt, 'AdbWinUsbApi.dll'), os.path.join(PAYLOAD, 'Tools', 'ApkTool', 'AdbWinUsbApi.dll'))
say('[2] platform-tools 37.0.3 installed')
# ---------------------------------------------------------------- ffmpeg 9.1 (for FLV2MP4.bat)
ffmpeg_src = os.path.join(DL, 'ffmpeg.exe')
if not os.path.exists(ffmpeg_src):
    raise SystemExit('missing dl/ffmpeg.exe')
copy_file(ffmpeg_src, os.path.join(PAYLOAD, 'Tools', 'ffmpeg.exe'))
say('[2b] ffmpeg 9.1 bundled: %.1f MB' % (os.path.getsize(ffmpeg_src) / 1048576.0))
# ---------------------------------------------------------------- obsolete files
obsolete = [
    os.path.join(PAYLOAD, 'Temp', 'Signer', 'signapk.jar'),
    os.path.join(PAYLOAD, 'Temp', 'Signer', 'signapk2.jar'),
    os.path.join(PAYLOAD, 'Update', 'wget.exe'),
    os.path.join(PAYLOAD, 'Tools', 'ADB', 'libwinpthread-1.dll'),
    os.path.join(PAYLOAD, 'apktool', 'apktool251.jar'),
    os.path.join(PAYLOAD, 'Icon', 'wxzf.jpg'),
    os.path.join(PAYLOAD, 'Icon', 'cwm.ico'),
    os.path.join(PAYLOAD, 'Icon', 'sign.ico'),
    os.path.join(PAYLOAD, 'ja2.txt'),
    os.path.join(PAYLOAD, 'Temp', 'unjar.reg'),
    os.path.join(PAYLOAD, 'Tools', 'bootimg', 'magiskboot.exe'),
]
for p in obsolete:
    if os.path.exists(p):
        os.remove(p)
for d in (os.path.join(PAYLOAD, 'Tools', 'Hosts'), os.path.join(PAYLOAD, 'Update', 'log')):
    if os.path.isdir(d):
        shutil.rmtree(d)
say('[3] obsolete legacy signer/wget/log/Hosts files removed')

# ---------------------------------------------------------------- overrides
override_map = [
    ('D.bat', os.path.join(BUILD, 'D.bat'), 'gbk'),
    ('launch.ps1', os.path.join(BUILD, 'launch.ps1'), 'utf-8-sig'),
    ('Tools/Signer/signapk.bat', os.path.join(PAYLOAD, 'Tools', 'Signer', 'signapk.bat'), 'gbk'),
    ('apktool/default.bat', os.path.join(PAYLOAD, 'apktool', 'default.bat'), 'gbk'),
    ('Tools/FLV2MP4.bat', os.path.join(PAYLOAD, 'Tools', 'FLV2MP4.bat'), 'gbk'),
    ('unins.bat', os.path.join(PAYLOAD, 'unins.bat'), 'gbk'),
    ('Readme-CHS.txt', os.path.join(PAYLOAD, 'Readme-CHS.txt'), 'utf-8-sig'),
    ('Readme-CHT.txt', os.path.join(PAYLOAD, 'Readme-CHT.txt'), 'utf-8-sig'),
    ('Update/update.bat', os.path.join(PAYLOAD, 'Update', 'update.bat'), 'gbk'),
]
for rel, dst, enc in override_map:
    src = os.path.join(OVR, rel)
    text = open(src, 'r', encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    wr(dst, text, enc)
    say('[4] override %s' % rel)

# ---------------------------------------------------------------- main scripts
def patch_main_script(path, is_d=False):
    t = rd(path).replace('\r\n', '\n').replace('\r', '\n')
    # dead domain footers / links
    t = t.replace('[ idoog.me ]', '[ APKDB ]').replace('[ www.idoog.me ]', '[ APKDB ]')
    t = t.replace('start "" "http://idoog.me"', 'start "" "%~dp0%Readme%"')

    # menu labels
    t = re.sub(r'(?m)^((?:%rem%)?ECHO\.\s+)\[1\]-v2\.5\.0\s+\[2\]-v3\.0\.3[ \t]*$',
               r'\1[1]-Apktool 3.0.3            [2]-Apktool 3.0.3 备用', t)
    t = re.sub(r'(?m)^(?:%rem%)?ECHO\.\s+\[3\]-v2\.0\.3\s+\[4\]-v2\.0\.0\s*\r?\n', '', t)
    t = t.replace('自定义Aptoool版本1      [6]-自定义Aptoool版本2',
                  '自定义版本1              [6]-自定义版本2')
    t = re.sub(r'(?m)^%rem%ECHO\.\s+\[0\]-ShakaApktool[^\r\n]*\r?\n', '', t)
    t = re.sub(r'(?m)^(?:%rem%)?ECHO\.\s+\[P\]-\^>Apktool 2\.5\.0 使用APPT2构建[^\r\n]*\r?\n', '', t)
    # obsolete aapt2 toggle handlers
    t = re.sub(r'(?m)^%Px%%rem%if /i "%id%"=="P"[^\r\n]*\r?\n', '', t)
    t = re.sub(r'(?m)^%rem%if /i "%id%"=="P"[^\r\n]*\r?\n', '', t)
    t = t.replace('检测更新', '版本信息')

    # version handlers / labels
    t = t.replace('set "ver1=ApkTool v2.5.0" && set ver2=a300sk && set "apktooljar=apktool250.jar"',
                  'set "ver1=Apktool 3.0.3" && set ver2=ERROR && set "apktooljar=apktool250.jar"')
    t = t.replace('set "ver1=Apktool 3.0.3" && set ver2=a203 && set "apktooljar=apktoolsk.jar"',
                  'set "ver1=Apktool 3.0.3 备用" && set ver2=ERROR && set "apktooljar=apktoolsk.jar"')
    # drop all lines that still reference deleted jars or the removed Shaka/old slot handlers
    t = re.sub(r'(?m)^(?!::).*(?:apktool203\.jar|apktool200\.jar).*\r?\n', '', t)
    t = re.sub(r'(?m)^%rem%if /i "%id%"=="(?:3|4)" (?:set|goto)[^\r\n]*\r?\n', '', t)
    t = re.sub(r'(?m)^%rem%if /i "%id%"=="0" goto ShakaApktool\s*\r?\n', '', t)
    t = re.sub(r'(?m)^%rem%if /i "%id%"=="j" [^\r\n]*\r?\n', '', t)

    # old apktool 200/203 slot blocks (:a203 :a200)
    t = re.sub(r'(?ms)^:a203\r?\n.*?(?=^::\r?\n::=)', '', t)
    # :sa203 / :sa200 blocks in :seapktool
    t = re.sub(r'(?ms)^:sa203\r?\n.*?(?=^:diy1\b)', '', t)
    t = re.sub(r'(?m)^:a200\r?\n.*?(?=^::\r?\n::=)', '', t, count=1)
    # selection handlers for removed slots
    t = re.sub(r'(?m)^if /i "%se%"=="(?:3|4)" goto sa(?:203|200)\s*\r?\n', '', t)
    # remove :a200 block if still there (apkdb.cmd has a203+a200 adjacent; handled by :a203 block above to ::==; do explicit)
    t = re.sub(r'(?ms)^:a203\r?\n(:a200\r?\n.*?)?(?=^::\r?\n::=)', '', t, count=1)

    # seapktool default labels text
    t = t.replace('echo set seapktool00=v2.5.0', 'echo set seapktool00=v3.0.3')
    t = t.replace('echo set seapktool00=v3.0.0-ShakaApktool', 'echo set seapktool00=v3.0.3 备用')

    # remove :ShakaApktool section (up to :signed in apkdb.cmd / :APKinTool in apkdb_d.cmd)
    end_label = ':APKinTool' if is_d else ':signed'
    m = re.search(r'(?ms)^:ShakaApktool\r?\n.*?(?=^' + re.escape(end_label) + r'\r?$)', t)
    if m:
        t = t[:m.start()] + t[m.end():]

    # signer cleanup: signapk2 retry no longer exists
    t = re.sub(r'(?m)^%IFF%IF %ERRORLEVEL% == 1[^\r\n]*GOTO (?:signapk|signer2|ZipSigner2)\s*\r?\n', '', t)
    t = re.sub(r'(?m)^set "signapk=signapk2"\s*\r?\n', '', t)
    # signer files check
    t = t.replace('if /i not exist "%~dp0Tools\\Signer\\signapk.jar" xcopy "%~dp0Temp\\signer" "%~dp0Tools\\signer\\" /e /g /r /h /a /y >nul 2>nul',
                  'if /i not exist "%~dp0Tools\\Signer\\testkey.pk8" xcopy "%~dp0Temp\\signer" "%~dp0Tools\\signer\\" /e /g /r /h /a /y >nul 2>nul')
    t = t.replace('copy /d /y "%~dp0Temp\\signer" "%~dp0Tools\\signer" >nul 2>nul',
                  'xcopy "%~dp0Temp\\signer" "%~dp0Tools\\signer\\" /e /g /r /h /a /y >nul 2>nul')
    t = t.replace('copy /d /y "%~dp0Temp\\signer" "%~dp0Tools\\signer" >nul 2>nul&&echo set key=testkey>"%~dp0Tools\\Signer\\signapk.bat"',
                  'xcopy "%~dp0Temp\\signer" "%~dp0Tools\\signer\\" /e /g /r /h /a /y >nul 2>nul&&echo set key=testkey>"%~dp0Tools\\Signer\\signapk.bat"')

    if is_d:
        # framework fallback: keep 250 -> sk -> error only
        t = t.replace('IF %ERRORLEVEL% == 1 GOTO FWKERROR200', 'IF %ERRORLEVEL% == 1 GOTO FWKERROR')
        t = re.sub(r'(?ms)^:FWKERROR200\n.*?(?=^:FWKOK\b)', '', t)
        # remove hidden broken id 33 handler
        t = re.sub(r'(?m)^if /i "%id%"=="33"[^\n]*\n', '', t)
        # duplicate :dexd_OK label: keep first only
        seen = []
        def _dedup(mo):
            seen.append(1)
            return '' if len(seen) > 1 else mo.group(0)
        t = re.sub(r'(?m)^:dexd_OK[ \t]*\n', _dedup, t)
        # explicit defaults for decode flags
        t = t.replace('call "%~dp0language\\Language.bat"\n',
                      'call "%~dp0language\\Language.bat"\n'
                      'set "nosources="\nset "noresources="\nset "aapt2="\nset "BL="\n', 1)
        # tolerate a stale JAVA_HOME when java is available on PATH
        new_java = ('if /i exist "%JAVA_HOME%\\bin\\java.exe" goto javaok\n'
                    'where java >nul 2>nul\n'
                    'if not errorlevel 1 goto javaok\n'
                    'cls\n'
                    'echo.\n'
                    'echo  未检测到 JAVA 环境\n'
                    'echo.\n'
                    'echo  请安装 Java 8 以上（jadx 1.5.7 需要 64 位 Java 11 以上），\n'
                    'echo  或运行 Tools\\JavaSet.bat 配置 JAVA_HOME。\n'
                    'echo.\n'
                    'echo  按任意键打开 JAVA 配置工具...\n'
                    'pause>nul\n'
                    'start "" "%~dp0Tools\\JavaSet.bat"\n'
                    'exit\n'
                    ':javaok\n')
        t = re.sub(r'(?m)^if /i not exist "%JAVA_HOME%\\bin" \([^\n]*\n', lambda m: new_java, t, count=1)
    else:
        # Apktool 3: install-framework has no /i switch
        t = t.replace(' if /i %%q', ' if %%q')

    # ---- drop the dead HOSTS tool entry from the advanced toolbox, renumber 2..9 -> 1..8
    mbox = re.search(r'(?ms)^:Sperbox1\n.*?^GOTO Sperbox1\n', t)
    if mbox:
        blk = mbox.group(0)
        blk = re.sub(r'(?m)^ECHO\.\s+\[1\]-\^>\^> HOSTS[^\n]*\n', '', blk)
        blk = re.sub(r'(?m)^%Lang2%if /i "%id%"=="1" start "" "%~dp0Tools\\Hosts\\Hostsup\.bat"[^\n]*\n', '', blk)
        for n in range(2, 10):
            blk = blk.replace('ECHO.         [%d]-' % n, 'ECHO.         [%d]-' % (n - 1))
            blk = blk.replace('if /i "%%id%%"=="%d" ' % n, 'if /i "%%id%%"=="%d" ' % (n - 1))
        t = t[:mbox.start()] + blk + t[mbox.end():]

    if is_d:
        # video converter branches: quote paths so spaces in file/dir names work
        t = t.replace('start "" %~dp0Tools\FLV2MP4.bat %flv%',
                      'start "" "%~dp0Tools\FLV2MP4.bat" "%~1"')
    # drop the donation QR shortcut (Icon\wxzf.jpg) and its menu label
    t = re.sub(r'(?m)^if /i "%(?:id|all|ZIP|tk)%"=="M" start "" "%~dp0Icon\\wxzf\.jpg"[^\n]*\n', '', t)
    t = re.sub(r'[ \t]*\[M\]-\^>%apkd024%', '', t)
    # drop MagiskBoot entries that v2.1.5 added (not part of the original toolkit)
    t = re.sub(r'(?m)^ECHO\.\s+\[[45]\] MagiskBoot[^\n]*\n', '', t)
    t = re.sub(r'(?m)^if /i "%id%"=="[45]" goto magiskboot(?:unpack|repack)\s*\n', '', t)
    t = re.sub(r'(?ms)^:magiskbootunpack\n.*?(?=^:diyapktool\b)', '', t)
    # normalise line endings after regex surgery
    t = t.replace('\r\n', '\n').replace('\r', '\n').replace('\n', '\r\n')
    wr(path, t)

for fn, is_d in (('apkdb.cmd', False), ('apkdb_d.cmd', True)):
    patch_main_script(os.path.join(PAYLOAD, fn), is_d)
    say('[5] patched %s' % fn)

# apktool/sign.bat footer
p = os.path.join(PAYLOAD, 'apktool', 'sign.bat')
patch(p, [('[ idoog.me ]', '[ APKDB ]')], label='footer')

# cleanup.bat: remove files that existed in v2.1.4 / v2.1.5 but are not part of v2.1.6
p = os.path.join(PAYLOAD, 'Tools', 'cleanup.bat')
patch(p, [('del /f /q "%ROOT%\\Temp\\*.log" >NUL 2>NUL',
           'del /f /q "%ROOT%\\Temp\\*.log" >NUL 2>NUL\r\n'
           'REM ---- leftovers from v2.1.4 / v2.1.5 installs ----\r\n'
           'rd /s /q "%ROOT%\\Tools\\Hosts" >NUL 2>NUL\r\n'
           'rd /s /q "%ROOT%\\Update\\log" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Update\\wget.exe" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\apktool\\apktool251.jar" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Temp\\Signer\\signapk.jar" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Temp\\Signer\\signapk2.jar" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Temp\\unjar.reg" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Icon\\wxzf.jpg" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Icon\\cwm.ico" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Icon\\sign.ico" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\ja2.txt" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Tools\\ADB\\libwinpthread-1.dll" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Tools\\Signer\\signapk.jar" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Tools\\Signer\\signapk2.jar" >NUL 2>NUL\r\n'
           'del /f /q "%ROOT%\\Tools\\bootimg\\magiskboot.exe" >NUL 2>NUL')],
      label='legacy cleanup (v2.1.4/2.1.5 leftovers)')

# ---------------------------------------------------------------- language packs
def update_lang(path, enc, helps):
    t = rd(path, enc).replace(chr(13) + chr(10), chr(10)).replace(chr(13), chr(10))
    t = re.sub(r'V2\.1\.\d+', 'V2.1.6', t)
    t = t.replace('http://www.idoog.me', 'https://github.com/1582130940/APKDB-RE')
    t = t.replace('http://idoog.me', 'https://github.com/1582130940/APKDB-RE')
    t = re.sub(r'^set Date=.*$', 'set Date=' + DATE, t, flags=re.M)
    t = re.sub(r'(?m)^set apkd011=.*$', 'set apkd011=' + helps, t)
    t = re.sub(r'(?m)^set apkd024=.*$\n?', '', t)
    t = t.replace(chr(10), chr(13) + chr(10))
    wr(path, t, enc)

lang_dir = os.path.join(PAYLOAD, 'language')
lang_specs = [
    ('Language.bat', 'gbk', '使用说明'),
    ('Language.bat.ini', 'gbk', '使用说明'),
    ('Language_zh_cn.bat.ini', 'gbk', '使用说明'),
    ('Language_zh_tw_gb.bat.ini', 'gbk', '使用說明'),
    ('Language_zh_tw.bat.ini', 'big5', '使用說明'),
    ('Language_en.bat.ini', 'big5', 'Documentation'),
    ('Language_ug.bat.ini', 'gbk', 'Documentation'),
]
for fn, enc, helps in lang_specs:
    p = os.path.join(lang_dir, fn)
    if not os.path.exists(p):
        say('[6] WARN language file missing: %s' % fn)
        continue
    update_lang(p, enc, helps)
say('[6] language packs updated to V%s' % VERSION)

# ---------------------------------------------------------------- changelog
chs_entry = '''===================================================================

\t\t\tAPKDB 更新记录

___________________________________________________________________
v2.1.6 重制版 2026.12.15
*.升级，Android platform-tools 37.0.3（adb / fastboot）
*.核对，全部内置组件更新至当前最新稳定版本
*.修复，D.bat 残留 chcp 65001 与 GBK 脚本冲突
*.修复，版本选择菜单残留 v2.5.0 / v2.0.3 / v2.0.0 及已删除的 jar 引用
*.修复，批量安装框架误用 Apktool 2 参数 /i（Apktool 3 会报 Invalid arguments）
*.修复，框架安装回退链引用已删除的 apktool200.jar / apktool203.jar
*.修复，Language.bat 版本号仍为 V2.1.3，与安装界面不一致
*.修复，签名失败时重复尝试已移除的 signapk2
*.移除，失效的官网链接与残留的 ShakaApktool 菜单
*.移除，已全部失效的 HOSTS 远程更新工具（文件与菜单入口）
*.移除，非原版内置的 MagiskBoot 及其菜单入口
*.更新，安装外壳更换为 7-Zip 26.06 官方 Installer SFX（7zSD.sfx）
*.恢复，视频转换脚本 FLV2MP4.bat，内置 ffmpeg 9.1 并适配新版命令
*.移除，未使用的 wget.exe、signapk.jar、signapk2.jar 及旧日志
*.新增，随包提供 apktool/default.bat 与 Tools/Signer/signapk.bat
*.增强，覆盖安装时自动清理 2.1.4 / 2.1.5 遗留文件（Hosts、Update\log、wget、旧图标等）
*.整理，说明文档与界面提示文字
___________________________________________________________________

'''
cht_entry = '''===================================================================

\t\t\tAPKDB 更新記錄

___________________________________________________________________
v2.1.6 重製版 2026.12.15
*.升級，Android platform-tools 37.0.3（adb / fastboot）
*.核對，全部內建元件更新至目前最新穩定版本
*.修復，D.bat 殘留 chcp 65001 與 GBK 腳本衝突
*.修復，版本選擇選單殘留 v2.5.0 / v2.0.3 / v2.0.0 及已刪除的 jar 引用
*.修復，批次安裝框架誤用 Apktool 2 參數 /i（Apktool 3 會回報 Invalid arguments）
*.修復，框架安裝回退鏈引用已刪除的 apktool200.jar / apktool203.jar
*.修復，Language.bat 版本號仍為 V2.1.3，與安裝介面不一致
*.修復，簽章失敗時重複嘗試已移除的 signapk2
*.移除，失效的官網連結與殘留的 ShakaApktool 選單
*.移除，已全部失效的 HOSTS 遠端更新工具（檔案與選單入口）
*.移除，非原版內建的 MagiskBoot 及其選單入口
*.更新，安裝外殼更換為 7-Zip 26.06 官方 Installer SFX（7zSD.sfx）
*.恢復，影片轉換腳本 FLV2MP4.bat，內建 ffmpeg 9.1 並適配新版命令
*.移除，未使用的 wget.exe、signapk.jar、signapk2.jar 及舊日誌
*.新增，隨包提供 apktool/default.bat 與 Tools/Signer/signapk.bat
*.增強，覆蓋安裝時自動清理 2.1.4 / 2.1.5 遺留檔案（Hosts、Update\log、wget、舊圖示等）
*.整理，說明文件與介面提示文字
___________________________________________________________________

'''
def prepend_changelog(path, entry):
    raw = open(path, 'rb').read()
    while raw.startswith(b'\xef\xbb\xbf'):
        raw = raw[3:]
    text = raw.decode('utf-8', 'replace')
    # drop any previous v2.1.6 entry (idempotent)
    text = re.sub(r'(?s)={10,}\r?\n\r?\n\t+APKDB 更新[^\n]*\r?\n.*?_{10,}\r?\n\r?\n(?=={10,})', '', text, count=1)
    # v2.1.5 shipped an unofficial MagiskBoot component; remove that line from its entry
    text = re.sub(r'(?m)^.*MagiskBoot.*\r?\n', '', text)
    wr(path, entry.replace('\n', '\r\n') + text, 'utf-8-sig')

prepend_changelog(os.path.join(PAYLOAD, 'Changelog-CHS.txt'), chs_entry)
prepend_changelog(os.path.join(PAYLOAD, 'Changelog-CHT.txt'), cht_entry)
say('[7] changelog updated')

# ---------------------------------------------------------------- package
archive = os.path.join(BUILD, 'payload.7z')
p = subprocess.run([SEVEN, 'a', '-t7z', '-mx=9', '-m0=lzma2', '-ms=on', archive,
                    'APKDB_X', 'D.bat', 'launch.ps1'],
                   cwd=BUILD, capture_output=True)
if p.returncode != 0:
    sys.stderr.write(p.stdout.decode('utf-8', 'replace') + p.stderr.decode('utf-8', 'replace'))
    raise SystemExit('7z failed')
say('[8] payload archive: %.1f MB' % (os.path.getsize(archive) / 1048576.0))

# build SFX with the official 7-Zip 26.06 installer module (7zSD.sfx)
if not os.path.exists(SFX_MODULE):
    raise SystemExit('missing dl/7zSD.sfx')
stub = open(SFX_MODULE, 'rb').read()
cfg = (
    ';!@Install@!UTF-8!\r\n'
    'Title="APKDB v2.1.6"\r\n'
    'BeginPrompt="APKDB v2.1.6 (2026-12-15)\\n需要 Java 8+ （jadx 需要 64 位 Java 11+）\\n是否开始安装？"\r\n'
    'Progress="yes"\r\n'
    'Directory=""\r\n'
    'RunProgram="powershell.exe -NoProfile -ExecutionPolicy Bypass -STA -WindowStyle Hidden -File launch.ps1"\r\n'
    ';!@InstallEnd@!\r\n'
)
os.makedirs(DIST, exist_ok=True)
with open(OUT_EXE, 'wb') as f:
    f.write(stub)
    f.write(cfg.encode('utf-8'))
    f.write(open(archive, 'rb').read())
say('[9] SFX built: %s (%.1f MB)' % (OUT_EXE, os.path.getsize(OUT_EXE) / 1048576.0))
open(os.path.join(BUILD, 'BUILD-LOG.txt'), 'wb').write('\r\n'.join(log).encode('utf-8'))
