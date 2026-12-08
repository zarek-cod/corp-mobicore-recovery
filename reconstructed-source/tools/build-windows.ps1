param(
    [Parameter(Mandatory)][string]$QtPrefix,
    [Parameter(Mandatory)][string]$CryptoDll,
    [Parameter(Mandatory)][string]$Python,
    [switch]$Test,
    [switch]$Package,
    [switch]$Rebuild
)
$ErrorActionPreference = 'Stop'
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
$vsPath = & $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (!$vsPath) { throw 'No se encontró el toolset x64 de Visual Studio' }
$vcvars = Join-Path $vsPath 'VC/Auxiliary/Build/vcvars64.bat'
$env:VSLANG = '1033'
$env:Path = "$(Split-Path -Parent $vswhere);$env:Path"
$environment = & $env:ComSpec /d /c "call `"$vcvars`" >nul && set"
if ($LASTEXITCODE) { throw 'No se pudo inicializar MSVC x64' }
foreach ($line in $environment) {
    if ($line -match '^([^=]+)=(.*)$') {
        [Environment]::SetEnvironmentVariable($Matches[1], $Matches[2], 'Process')
    }
}
$env:MOBICORE_QT_PREFIX = (Resolve-Path -LiteralPath $QtPrefix).Path
$env:MOBICORE_CRYPTO_DLL = (Resolve-Path -LiteralPath $CryptoDll).Path
$env:MOBICORE_PYTHON = (Resolve-Path -LiteralPath $Python).Path
$bin = Join-Path $env:MOBICORE_QT_PREFIX 'bin'
$tools = Split-Path -Parent $env:MOBICORE_PYTHON
$env:Path = "$tools;$bin;$env:Path"
function Invoke-Checked([string]$program, [string[]]$options) {
    & $program @options
    if ($LASTEXITCODE) { throw "$program falló con código $LASTEXITCODE" }
}
Push-Location (Split-Path -Parent $PSScriptRoot)
try {
    Invoke-Checked cmake @('--preset', 'windows-release')
    $build = @('--build', '--preset', 'windows-release', '--parallel', '6')
    if ($Rebuild) { $build += '--clean-first' }
    Invoke-Checked cmake $build
    if ($Test) { Invoke-Checked ctest @('--preset', 'windows-release') }
    if ($Package) { Invoke-Checked cmake @('--install', 'out/windows-release', '--prefix', 'dist/MobiCoreRecovery-0.2.0-win-x64') }
} finally {
    Pop-Location
}
