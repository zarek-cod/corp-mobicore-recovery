param(
    [Parameter(Mandatory)][string]$CursorJar,
    [Parameter(Mandatory)][string]$JadxJar,
    [Parameter(Mandatory)][string]$Output
)

$cursorPath = (Resolve-Path -LiteralPath $CursorJar -ErrorAction Stop).Path
$jadxPath = (Resolve-Path -LiteralPath $JadxJar -ErrorAction Stop).Path
if (Test-Path -LiteralPath $Output) { throw 'Use a new output directory' }
$outputPath = (New-Item -ItemType Directory -Path $Output -ErrorAction Stop).FullName
$original = Join-Path $outputPath 'original'
$roundtrip = Join-Path $outputPath 'roundtrip'
$dex = Join-Path $outputPath 'roundtrip.dex'

& java -cp $jadxPath com.android.tools.smali.baksmali.Main disassemble --api 23 --jobs 4 --output $original $cursorPath
if ($LASTEXITCODE -ne 0) { throw 'Baksmali failed on the original' }
& java -cp $jadxPath com.android.tools.smali.smali.Main assemble --api 23 --jobs 4 --output $dex $original
if ($LASTEXITCODE -ne 0) { throw 'Smali assembly failed' }
& java -cp $jadxPath com.android.tools.smali.baksmali.Main disassemble --api 23 --jobs 4 --output $roundtrip $dex
if ($LASTEXITCODE -ne 0) { throw 'Baksmali failed on the reassembled DEX' }

function Get-SmaliManifest([string]$Root) {
    Get-ChildItem -LiteralPath $Root -Recurse -File -Filter '*.smali' | Sort-Object FullName | ForEach-Object {
        $relativePath = $_.FullName.Substring($Root.Length + 1)
        $hash = (Get-FileHash -LiteralPath $_.FullName).Hash
        "$relativePath $hash"
    }
}

$originalManifest = @(Get-SmaliManifest $original)
$roundtripManifest = @(Get-SmaliManifest $roundtrip)
if ($originalManifest.Count -eq 0 -or $roundtripManifest.Count -eq 0) {
    throw 'Expected nonempty Smali exports'
}
$same = -not (Compare-Object $originalManifest $roundtripManifest)

Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [System.IO.Compression.ZipFile]::OpenRead($cursorPath)
try {
    $originalDex = $archive.GetEntry('classes.dex')
    if ($null -eq $originalDex) { throw 'Expected classes.dex in the archive' }
    $stream = $originalDex.Open()
    try {
        $originalHash = (Get-FileHash -InputStream $stream).Hash
    } finally {
        $stream.Dispose()
    }
} finally {
    $archive.Dispose()
}

[pscustomobject]@{
    original_dex_sha256 = $originalHash.ToLowerInvariant()
    roundtrip_dex_sha256 = (Get-FileHash -LiteralPath $dex).Hash.ToLowerInvariant()
    original_smali_count = $originalManifest.Count
    roundtrip_smali_count = $roundtripManifest.Count
    same_smali = $same
} | ConvertTo-Json | Tee-Object -FilePath (Join-Path $outputPath 'roundtrip.json')
if (-not $same) { throw 'Smali manifests differ' }
