param(
    [Parameter(Mandatory)][string]$Upstream,
    [Parameter(Mandatory)][string]$AndroidSdk,
    [Parameter(Mandatory)][string]$Output,
    [string]$Platform = 'android-36.1',
    [string]$BuildTools = '36.0.0'
)

$revision = 'fa57d7c6b47139797a8e103f87719740718887d4'
$sourceRoot = (Resolve-Path -LiteralPath $Upstream -ErrorAction Stop).Path
$head = & git -C $sourceRoot rev-parse HEAD
if ($LASTEXITCODE -ne 0 -or $head -ne $revision) {
    throw "Use the upstream scrcpy checkout at $revision"
}
$changes = & git -C $sourceRoot status --porcelain -- server
if ($LASTEXITCODE -ne 0 -or $changes) {
    throw 'Use a clean upstream server checkout'
}
if (Test-Path -LiteralPath $Output) {
    throw 'Use a new output directory'
}
$outputPath = (New-Item -ItemType Directory -Path $Output -ErrorAction Stop).FullName
$generated = (New-Item -ItemType Directory -Path (Join-Path $outputPath 'gen') -ErrorAction Stop).FullName
$classes = (New-Item -ItemType Directory -Path (Join-Path $outputPath 'classes') -ErrorAction Stop).FullName
$androidPlatform = Join-Path $AndroidSdk "platforms\$Platform"
$tools = Join-Path $AndroidSdk "build-tools\$BuildTools"
$androidJar = (Resolve-Path -LiteralPath (Join-Path $androidPlatform 'android.jar')).Path
$framework = (Resolve-Path -LiteralPath (Join-Path $androidPlatform 'framework.aidl')).Path
$lambdas = (Resolve-Path -LiteralPath (Join-Path $tools 'core-lambda-stubs.jar')).Path
$aidl = Join-Path $tools 'aidl.exe'
$d8 = Join-Path $tools 'd8.bat'

$config = New-Item -ItemType Directory -Path (Join-Path $generated 'com\genymobile\scrcpy')
@'
package com.genymobile.scrcpy;

public final class BuildConfig {
  public static final boolean DEBUG = false;
  public static final String VERSION_NAME = "4.1";
}
'@ | Set-Content -LiteralPath (Join-Path $config.FullName 'BuildConfig.java') -Encoding ascii

$interfaces = Join-Path $sourceRoot 'server\src\main\aidl'
& $aidl "-o$generated" "-I$interfaces" (Join-Path $interfaces 'android\content\IOnPrimaryClipChangedListener.aidl')
if ($LASTEXITCODE -ne 0) { throw 'AIDL generation failed for the clipboard listener' }
& $aidl "-o$generated" "-I$interfaces" "-p$framework" (Join-Path $interfaces 'android\view\IDisplayWindowListener.aidl')
if ($LASTEXITCODE -ne 0) { throw 'AIDL generation failed for the display listener' }

$sources = Get-ChildItem -LiteralPath (Join-Path $sourceRoot 'server\src\main\java'), $generated -Recurse -File -Filter '*.java'
$arguments = Join-Path $outputPath 'sources.rsp'
# The Java argument file uses slash-separated quoted paths to preserve spaces.
$argumentLines = $sources.FullName.ForEach({ '"' + $_.Replace('\', '/') + '"' })
[System.IO.File]::WriteAllLines($arguments, [string[]]$argumentLines, [System.Text.UTF8Encoding]::new($false))
& javac -encoding UTF-8 -bootclasspath $androidJar -classpath $lambdas -source 8 -target 8 -d $classes "@$arguments"
if ($LASTEXITCODE -ne 0) { throw 'javac failed' }

$classArchive = Join-Path $outputPath 'reference-classes.jar'
& jar cf $classArchive -C $classes .
if ($LASTEXITCODE -ne 0) { throw 'JAR assembly failed' }
$reference = Join-Path $outputPath 'scrcpy-reference.zip'
& $d8 --classpath $androidJar --output $reference $classArchive
if ($LASTEXITCODE -ne 0) { throw 'D8 compilation failed' }
Get-FileHash -Algorithm SHA256 -LiteralPath $reference
