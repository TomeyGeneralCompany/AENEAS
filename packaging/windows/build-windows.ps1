<#
.SYNOPSIS
  Build Windows distribution packages for AENEAS (Setup .exe, Portable .zip, optional Microsoft Store .msix).
#>
[CmdletBinding()]
param(
  [switch]$BuildMsix,
  [string]$CertThumbprint = "",
  [string]$TimestampUrl = "http://timestamp.digicert.com"
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Resolve-Path (Join-Path $ScriptDir "..\..")
Set-Location $RootDir

$Version = (& python -c "import aeneas; print(aeneas.__version__)").Trim()
New-Item -ItemType Directory -Force -Path "artifacts", "build" | Out-Null

Write-Host "==> Ensuring PyInstaller is installed..."
& python -m pip install --quiet --upgrade pyinstaller

Write-Host "==> Bundling AENEAS.exe (v$Version)..."
& pyinstaller packaging/aeneas.spec --noconfirm

$ExePath = Join-Path $RootDir "dist\AENEAS\AENEAS.exe"
if (-not (Test-Path $ExePath)) {
  throw "Expected PyInstaller output not found: $ExePath"
}

function Invoke-CodeSign([string]$TargetPath) {
  if ([string]::IsNullOrWhiteSpace($CertThumbprint)) { return }
  $SignTool = Get-Command signtool.exe -ErrorAction SilentlyContinue
  if (-not $SignTool) {
    Write-Warning "signtool.exe not found in PATH; skipping signing for $TargetPath"
    return
  }
  & $SignTool.Source sign /sha1 $CertThumbprint /fd SHA256 /tr $TimestampUrl /td SHA256 $TargetPath
}

Invoke-CodeSign $ExePath

# 1. Portable Windows ZIP
$PortableZip = Join-Path $RootDir "artifacts\AENEAS-Windows-v$Version-Portable.zip"
if (Test-Path $PortableZip) { Remove-Item -Force $PortableZip }
Compress-Archive -Path (Join-Path $RootDir "dist\AENEAS\*") -DestinationPath $PortableZip -CompressionLevel Optimal
Write-Host "Built $PortableZip"

# 2. Inno Setup Installer (.exe)
$Iscc = Get-Command iscc.exe -ErrorAction SilentlyContinue
if (-not $Iscc) {
  $Candidate = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
  if (Test-Path $Candidate) { $Iscc = Get-Item $Candidate }
}
if ($Iscc) {
  $IsccExe = if ($Iscc -is [System.IO.FileInfo]) { $Iscc.FullName } else { $Iscc.Source }
  & $IsccExe (Join-Path $ScriptDir "aeneas.iss")
  $SetupExe = Join-Path $RootDir "artifacts\AENEAS-Windows-v$Version-Setup.exe"
  if (Test-Path $SetupExe) {
    Invoke-CodeSign $SetupExe
    Write-Host "Built $SetupExe"
  }
} else {
  Write-Warning "Inno Setup (iscc.exe) not found; skipped Setup .exe build."
}

# 3. Optional Microsoft Store MSIX package
if ($BuildMsix) {
  $MsixStage = Join-Path $RootDir "build\windows-msix-stage"
  if (Test-Path $MsixStage) { Remove-Item -Recurse -Force $MsixStage }
  New-Item -ItemType Directory -Force -Path "$MsixStage\AENEAS", "$MsixStage\Assets" | Out-Null
  Copy-Item -Recurse -Force (Join-Path $RootDir "dist\AENEAS\*") "$MsixStage\AENEAS\"
  Copy-Item -Force (Join-Path $ScriptDir "AppxManifest.xml") "$MsixStage\AppxManifest.xml"
  Copy-Item -Force (Join-Path $RootDir "aeneas\brand\aeneas.png") "$MsixStage\Assets\StoreLogo.png"
  Copy-Item -Force (Join-Path $RootDir "aeneas\brand\aeneas.png") "$MsixStage\Assets\Square44x44Logo.png"
  Copy-Item -Force (Join-Path $RootDir "aeneas\brand\aeneas.png") "$MsixStage\Assets\Square150x150Logo.png"

  $MakeAppx = Get-Command makeappx.exe -ErrorAction SilentlyContinue
  if ($MakeAppx) {
    $MsixOut = Join-Path $RootDir "artifacts\AENEAS-Windows-v$Version.msix"
    & $MakeAppx.Source pack /d $MsixStage /p $MsixOut /o
    Invoke-CodeSign $MsixOut
    Write-Host "Built $MsixOut"
  } else {
    Write-Warning "makeappx.exe not found in PATH; MSIX layout staged at $MsixStage"
  }
}
