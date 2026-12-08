param(
    [Parameter(Mandatory)][string]$Executable,
    [Parameter(Mandatory)][string]$Python,
    [string]$AndroidTools,
    [string]$IosPython,
    [switch]$Launch
)
$ErrorActionPreference = 'Stop'
$exe = (Resolve-Path -LiteralPath $Executable).Path
$authorityTool = Join-Path $PSScriptRoot 'dev_authority.py'
$homeDir = Join-Path $env:LOCALAPPDATA 'MobiCoreRecoveryDev'
$keys = Join-Path $homeDir 'authority'
$data = Join-Path $homeDir 'workstation'
$passPath = Join-Path $homeDir 'issuer.pass'
$trust = Join-Path $keys 'trust.ed25519'
$signedCert = Join-Path $data 'owner.devlic'
function Invoke-Checked([string]$program, [string[]]$options) {
    & $program @options
    if ($LASTEXITCODE) { throw "$program falló con código $LASTEXITCODE" }
}
if (!(Test-Path -LiteralPath $homeDir)) {
    $null = New-Item -ItemType Directory -Path $homeDir
    $userSid = [Security.Principal.WindowsIdentity]::GetCurrent().User.Value
    Invoke-Checked icacls.exe @($homeDir, '/inheritance:r', '/grant:r', "*$($userSid):(OI)(CI)F", '*S-1-5-18:(OI)(CI)F', '/Q')
}
$null = New-Item -ItemType Directory -Force -Path $data
if (!(Test-Path -LiteralPath $keys)) {
    if (!(Test-Path -LiteralPath $passPath)) {
        $salt = [byte[]]::new(32)
        $random = [Security.Cryptography.RandomNumberGenerator]::Create()
        try { $random.GetBytes($salt) } finally { $random.Dispose() }
        [IO.File]::WriteAllText($passPath, [Convert]::ToBase64String($salt), [Text.UTF8Encoding]::new($false))
    }
    Invoke-Checked $Python @($authorityTool, '--password-file', $passPath, 'init', $keys)
}
if (!(Test-Path -LiteralPath $signedCert)) {
    $device = (Invoke-Checked $exe @('--device-id') | Select-Object -Last 1).Trim()
    if ($device -notmatch '^[0-9a-f]{64}$') { throw 'El ejecutable no devolvió un identificador de desarrollo válido' }
    Invoke-Checked $Python @($authorityTool, '--password-file', $passPath, 'issue',
                            (Join-Path $keys 'authority.pem'), $device, $signedCert)
}
if ($AndroidTools) { $env:MOBICORE_ANDROID_TOOLS = (Resolve-Path -LiteralPath $AndroidTools).Path }
if ($IosPython) { $env:MOBICORE_IOS_PYTHON = (Resolve-Path -LiteralPath $IosPython).Path }
Invoke-Checked $exe @('--data-dir', $data, '--verify-license', '--cert', $signedCert, '--trust', $trust)
if ($Launch) { Start-Process -FilePath $exe -ArgumentList @('--data-dir', ('"' + $data + '"')) -WorkingDirectory (Split-Path -Parent $exe) }
