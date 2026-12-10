param(
    [Parameter(Mandatory = $true)]
    [string]$InstallRoot,

    [ValidateRange(250, 5000)]
    [int]$SampleMilliseconds = 1000
)

$root = (Resolve-Path -LiteralPath $InstallRoot -ErrorAction Stop).ProviderPath
$processPaths = @{
    MobiCoreDesktop = 'MobiCoreDesktop.exe'
    MobiCoreIosBridge = 'ios/MobiCoreIosBridge.exe'
    MobiCoreIosSidecar = 'ios/sidecar/MobiCoreIosSidecar.exe'
}
$disk = @{}
$before = @{}
$watch = [Diagnostics.Stopwatch]::StartNew()
foreach ($name in ($processPaths.Keys | Sort-Object)) {
    $file = Join-Path $root $processPaths[$name]
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { continue }
    $disk[$name] = [ordered]@{
        version = [Diagnostics.FileVersionInfo]::GetVersionInfo($file).ProductVersion
        sha256 = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()
    }
    foreach ($process in @(Get-Process -Name $name -ErrorAction SilentlyContinue)) {
        if ($process.Path -and [IO.Path]::GetFullPath($process.Path) -eq [IO.Path]::GetFullPath($file)) {
            $before[$process.Id] = @{ cpu = $process.TotalProcessorTime.TotalMilliseconds; elapsed = $watch.Elapsed.TotalMilliseconds }
        }
    }
}
Start-Sleep -Milliseconds $SampleMilliseconds

$modulePattern = '^(Qt6[\w]*|avcodec-[0-9]+|avutil-[0-9]+|swscale-[0-9]+|dxgi|d3d11|mfplat|mfreadwrite|mmdevapi|audioses|winusb|qwindows|python315|AppleMobileDevice)\.dll$'
$processes = @(foreach ($name in ($processPaths.Keys | Sort-Object)) {
    $file = Join-Path $root $processPaths[$name]
    foreach ($process in @(Get-Process -Name $name -ErrorAction SilentlyContinue)) {
        try {
            if (-not $process.Path -or [IO.Path]::GetFullPath($process.Path) -ne [IO.Path]::GetFullPath($file)) { continue }
            $cpu = $null
            if ($before.ContainsKey($process.Id)) {
                $elapsed = $watch.Elapsed.TotalMilliseconds - $before[$process.Id].elapsed
                $delta = $process.TotalProcessorTime.TotalMilliseconds - $before[$process.Id].cpu
                if ($elapsed -gt 0 -and $delta -ge 0) { $cpu = [Math]::Round(100 * $delta / $elapsed, 2) }
            }
            $modules = $null
            try {
                $modules = @($process.Modules | ForEach-Object ModuleName | Where-Object { $_ -match $modulePattern } | Sort-Object -Unique)
            } catch { }
            [ordered]@{
                name = $name
                window_present = ($process.MainWindowHandle -ne [IntPtr]::Zero)
                window_responding = if ($process.MainWindowHandle -ne [IntPtr]::Zero) { $process.Responding } else { $null }
                thread_count = $process.Threads.Count
                working_set_mib = [Math]::Round($process.WorkingSet64 / 1MB, 2)
                private_mib = [Math]::Round($process.PrivateMemorySize64 / 1MB, 2)
                cpu_percent_of_one_core = $cpu
                selected_loaded_modules = $modules
            }
        } catch {
            [ordered]@{ name = $name; status = 'exited-or-unreadable-during-sample' }
        }
    }
})

$adb = Join-Path $root 'adb.exe'
$android = [ordered]@{ status = 'adb-not-present-or-no-local-listener' }
$serverListening = [Net.NetworkInformation.IPGlobalProperties]::GetIPGlobalProperties().GetActiveTcpListeners().Port -contains 5037
if ($serverListening -and (Test-Path -LiteralPath $adb -PathType Leaf)) {
    $reported = @(& $adb -H 127.0.0.1 -P 5037 devices 2>$null)
    if ($LASTEXITCODE -eq 0) {
        $android = [ordered]@{
            status = 'queried'
            online = @($reported | Where-Object { $_ -match '\tdevice$' }).Count
            unauthorized = @($reported | Where-Object { $_ -match '\tunauthorized$' }).Count
            offline = @($reported | Where-Object { $_ -match '\toffline$' }).Count
            other = @($reported | Where-Object { $_ -match '\t' -and $_ -notmatch '\t(device|unauthorized|offline)$' }).Count
        }
    } else {
        $android = [ordered]@{ status = 'adb-query-failed'; exit_code = $LASTEXITCODE }
    }
}

$appleService = Get-Service -DisplayName 'Apple Mobile Device Service' -ErrorAction SilentlyContinue
[ordered]@{
    sampled_utc = [DateTimeOffset]::UtcNow.ToString('o')
    requested_interval_ms = $SampleMilliseconds
    installed_files = $disk
    processes = $processes
    android = $android
    apple_mobile_device_service = if ($appleService) { $appleService.Status.ToString() } else { 'NotFound' }
} | ConvertTo-Json -Depth 6
