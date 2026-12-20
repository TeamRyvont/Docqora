<#
.SYNOPSIS
  Pack already built docqora.exe and docqora-cli.exe with their licences as the portable zip.
.EXAMPLE
  pwsh packaging/windows/portable.ps1 -Bin target/release
#>
param([Parameter(Mandatory)] [string] $Bin, [string] $Arch = 'x64')
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$Version = [regex]::Match((Get-Content -Raw (Join-Path $Root 'Cargo.toml')), '(?ms)^\[workspace\.package\].*?^version = "([^"]+)"').Groups[1].Value
if (-not $Version) { throw 'could not read the version from Cargo.toml' }
$Dist = Join-Path $Root 'dist\release'
$Folder = Join-Path $Root "dist\docqora-$Version-windows-$Arch-portable"
if (Test-Path $Folder) { Remove-Item -Recurse -Force $Folder }
New-Item -ItemType Directory -Force $Dist, $Folder | Out-Null
Copy-Item (Join-Path $Bin 'docqora.exe'), (Join-Path $Bin 'docqora-cli.exe') $Folder
Copy-Item (Join-Path $Root 'README.md'), (Join-Path $Root 'LICENSE-MIT'), (Join-Path $Root 'LICENSE-APACHE'), (Join-Path $Root 'NOTICE'), (Join-Path $Root 'ATTRIBUTION.md') $Folder
if ($env:CRAFT_FONTS_DIR) {
  foreach ($f in Get-ChildItem (Join-Path $env:CRAFT_FONTS_DIR 'fonts\*\OFL.txt')) { Copy-Item $f.FullName (Join-Path $Folder "OFL-$($f.Directory.Name).txt") }
}
$Zip = Join-Path $Dist "docqora-$Version-windows-$Arch-portable.zip"
Compress-Archive -Path $Folder -DestinationPath $Zip -Force
Get-Item $Zip | Select-Object Name, Length
