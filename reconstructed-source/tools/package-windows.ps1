param([Parameter(Mandatory)][string]$Archive)
$ErrorActionPreference = 'Stop'
$project = Split-Path -Parent $PSScriptRoot
$deploy = Join-Path $project 'dist/MobiCoreRecovery-0.2.0-win-x64'
$exe = Join-Path $deploy 'bin/MobiCoreRecovery.exe'
if (!(Test-Path -LiteralPath $exe)) { throw 'Ejecuta build-windows.ps1 con -Package primero' }
Copy-Item -LiteralPath (Join-Path $project 'installer/Install-MobiCoreRecovery.ps1') -Destination $deploy -Force
$notices = Join-Path $deploy 'notices'
$null = New-Item -ItemType Directory -Force -Path $notices
$repositoryNotices = Join-Path (Split-Path -Parent $project) 'notices'
foreach ($notice in @('MobiCore-LICENSE.txt','Qt-LGPL.txt','OpenSSL-Apache-2.0.txt','VC-redist-license.txt','OFL-BeVietnamPro.txt')) {
    Copy-Item -LiteralPath (Join-Path $repositoryNotices $notice) -Destination $notices -Force
}
$files = Get-ChildItem -LiteralPath (Join-Path $deploy 'bin'),$notices -File -Recurse
$files | ForEach-Object {
    [pscustomobject]@{Path=$_.FullName.Substring($deploy.Length + 1); SHA256=(Get-FileHash -LiteralPath $_.FullName).Hash}
} | Export-Csv -LiteralPath (Join-Path $deploy 'SHA256.csv') -NoTypeInformation -Encoding UTF8
Compress-Archive -LiteralPath $deploy -DestinationPath $Archive -CompressionLevel Optimal -Force
Get-FileHash -LiteralPath $Archive -Algorithm SHA256
