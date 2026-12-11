param(
    [Parameter(Mandatory = $true)]
    [string]$PythonExe,

    [Parameter(Mandatory = $true)]
    [string]$OutputRoot
)

$ErrorActionPreference = 'Stop'
$python = (Resolve-Path -LiteralPath $PythonExe).Path
$tool = $PSScriptRoot
$repo = (Resolve-Path -LiteralPath "$tool/../..").Path
$output = (New-Item -ItemType Directory -Path $OutputRoot -Force).FullName
$icon = Join-Path $repo 'artifacts/mobicore.ico'
& $python -c "import struct, sys, PyInstaller; assert sys.platform == 'win32' and struct.calcsize('P') == 8 and PyInstaller.__version__ == '6.22.3'"
if ($LASTEXITCODE -ne 0) { throw 'Expected Windows x64 Python and the pinned PyInstaller build environment.' }

$arguments = @('-m', 'PyInstaller', '--noconfirm', '--onefile', '--windowed', '--noupx',
    '--name', 'CorpMobiCoreLicenseManagerPro', '--distpath', "$output/dist", '--workpath', "$output/work",
    '--specpath', "$output/spec", '--paths', "$repo/tools/phase7", '--icon', $icon,
    '--add-data', "${icon}:artifacts", "$tool/license_manager_gui.py")
$command = ($arguments | ForEach-Object { '"' + $_ + '"' }) -join ' '
$process = Start-Process -FilePath $python -ArgumentList $command -WindowStyle Hidden -Wait -PassThru `
    -RedirectStandardOutput "$output/pyinstaller.stdout.log" -RedirectStandardError "$output/pyinstaller.stderr.log"
if ($process.ExitCode -ne 0) {
    Get-Content -LiteralPath "$output/pyinstaller.stderr.log" -Tail 24
    exit $process.ExitCode
}
Get-FileHash -LiteralPath "$output/dist/CorpMobiCoreLicenseManagerPro.exe" -Algorithm SHA256
