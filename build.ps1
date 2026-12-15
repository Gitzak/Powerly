$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$python = ".\.venv\Scripts\python.exe"
& $python make_assets.py
if ($LASTEXITCODE) { throw "Assets failed" }
& $python -m PyInstaller --clean --noconfirm --windowed --name Powerly --icon assets\power.ico --add-data "assets;assets" main.py
if ($LASTEXITCODE) { throw "Packaging failed" }
$compiler = ".\tools\Inno\ISCC.exe"
if (!(Test-Path $compiler)) { $compiler = "ISCC.exe" }
& $compiler /Qp setup.iss
if ($LASTEXITCODE) { throw "Installer failed" }
