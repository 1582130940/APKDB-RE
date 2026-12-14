param(
    [string]$Base = ''
)

$ErrorActionPreference = 'Stop'

$scriptDir = (Get-Location).Path
if (-not (Test-Path (Join-Path $scriptDir 'D.bat'))) {
    $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
}

Add-Type -AssemblyName System.Windows.Forms

if (-not $Base) {
    if (Test-Path 'D:\') { $defaultPath = 'D:\' } else { $defaultPath = $env:SystemDrive + '\' }
    $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
    $dlg.Description = '选择 APKDB 安装目录（将在其中创建 APKDB 文件夹）'
    $dlg.SelectedPath = $defaultPath
    $dlg.ShowNewFolderButton = $true
    try {
        if ($dlg.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { exit 0 }
        $Base = $dlg.SelectedPath
    } finally {
        $dlg.Dispose()
    }
}

$Base = $Base.TrimEnd([char]92)
if (-not $Base) { exit 0 }

$baseFile = Join-Path $scriptDir 'base.txt'
[System.IO.File]::WriteAllText($baseFile, $Base, [System.Text.Encoding]::Default)

$bat = Join-Path $scriptDir 'D.bat'
try {
    $cmdArgs = @('/c', ('"' + $bat + '"'), '--elevated')
    $p = Start-Process -FilePath 'cmd.exe' -ArgumentList $cmdArgs -Verb RunAs -PassThru -Wait -WindowStyle Hidden -ErrorAction Stop
    exit $p.ExitCode
} catch {
    [System.Windows.Forms.MessageBox]::Show('安装已取消，或未能获取管理员权限。', 'APKDB', [System.Windows.Forms.MessageBoxButtons]::OK, [System.Windows.Forms.MessageBoxIcon]::Exclamation) | Out-Null
    exit 1
}
