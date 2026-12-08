param([string]$Destination = (Join-Path $env:LOCALAPPDATA 'MobiCoreRecoveryDev/versions/0.2.0'))
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath $PSScriptRoot).Path
$expected = Import-Csv -LiteralPath (Join-Path $source 'SHA256.csv')
if (!$expected) { throw 'No se encontró un manifiesto de instalación válido' }
$root = [IO.Path]::GetFullPath($Destination)
if (Test-Path -LiteralPath $root) { throw 'El destino ya existe. Elige una ruta nueva para esta copia' }
foreach ($row in $expected) {
    $file = [IO.Path]::GetFullPath((Join-Path $source $row.Path))
    if (!$file.StartsWith($source + [IO.Path]::DirectorySeparatorChar, [StringComparison]::OrdinalIgnoreCase) -or
        !(Test-Path -LiteralPath $file -PathType Leaf) -or
        (Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash -ne $row.SHA256) {
        throw 'El paquete local no pasó la verificación de integridad'
    }
}
$null = New-Item -ItemType Directory -Path $root
Copy-Item -LiteralPath (Join-Path $source 'bin') -Destination $root -Recurse
Copy-Item -LiteralPath (Join-Path $source 'notices') -Destination $root -Recurse
Get-Item -LiteralPath (Join-Path $root 'bin/MobiCoreRecovery.exe') | Select-Object -ExpandProperty FullName
