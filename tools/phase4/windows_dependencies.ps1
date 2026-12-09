[CmdletBinding()]
param(
    [Parameter(Mandatory)] [string] $Payload,
    [Parameter(Mandatory)] [string] $QtSdkBin,
    [Parameter(Mandatory)] [string] $Output
)

$ErrorActionPreference = 'Stop'
$payloadRoot = (Resolve-Path -LiteralPath $Payload).Path.TrimEnd('\', '/')
$sdkRoot = (Resolve-Path -LiteralPath $QtSdkBin).Path
$entries = @(Get-ChildItem -LiteralPath $payloadRoot -Recurse -File |
    Where-Object { $_.Extension -in '.exe', '.dll', '.pyd' } |
    Sort-Object FullName | ForEach-Object {
        $path = $_.FullName.Substring($payloadRoot.Length + 1).Replace('\', '/')
        $version = [Diagnostics.FileVersionInfo]::GetVersionInfo($_.FullName)
        $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        $sdk = $null
        if ($path -notmatch '/' -and $_.Name -like 'Qt6*.dll') {
            $sdkFile = Join-Path $sdkRoot $_.Name
            if (Test-Path -LiteralPath $sdkFile -PathType Leaf) {
                $sdkHash = (Get-FileHash -LiteralPath $sdkFile -Algorithm SHA256).Hash.ToLowerInvariant()
                $sdk = [ordered]@{ sha256 = $sdkHash; identical = ($hash -eq $sdkHash) }
            }
        }
        [ordered]@{
            path = $path
            bytes = $_.Length
            sha256 = $hash
            file_version = $version.FileVersion
            product_version = $version.ProductVersion
            has_windows_version = [bool]$version.FileVersion
            qt_sdk_match = $sdk
        }
    })
$summary = [ordered]@{
    native_files = $entries.Count
    with_windows_version = @($entries | Where-Object { $_.has_windows_version }).Count
    qt_compared = @($entries | Where-Object { $null -ne $_.qt_sdk_match }).Count
    qt_identical = @($entries | Where-Object { $_.qt_sdk_match -and $_.qt_sdk_match.identical }).Count
    files = $entries
}
$summary | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $Output -Encoding utf8
