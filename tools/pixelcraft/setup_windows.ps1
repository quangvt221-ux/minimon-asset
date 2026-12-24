# Minimon NB3 Zero-Cost Setup (Windows 10/11)
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$Vendor = Join-Path $Root "vendor\nb3-pixel-character-craft"
$Venv = Join-Path $Root ".venv-nb3"
if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "Git is required. Install Git for Windows first: https://git-scm.com/download/win" }
if (-not (Get-Command py -ErrorAction SilentlyContinue) -and -not (Get-Command python -ErrorAction SilentlyContinue)) { throw "Python 3.10+ is required. Install from https://www.python.org/downloads/windows/ and enable PATH." }
if (-not (Test-Path $Vendor)) {
  New-Item -ItemType Directory -Force -Path (Split-Path $Vendor) | Out-Null
  git clone https://github.com/cayden970207/nb3-pixel-character-craft.git $Vendor
} else {
  Write-Host "Upstream already present: $Vendor"
}
$Py = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
if (-not (Test-Path $Venv)) { & $Py -3 -m venv $Venv 2>$null; if ($LASTEXITCODE -ne 0) { & python -m venv $Venv } }
$Pip = Join-Path $Venv "Scripts\python.exe"
& $Pip -m pip install --upgrade pip
& $Pip -m pip install pillow numpy
Write-Host ""
Write-Host "NB3 local tools are ready (no paid API configured)."
Write-Host "Upstream: $Vendor"
Write-Host "Python:   $Pip"
Write-Host "Next: run tools\pixelcraft\minimon_nb3_relay.py --help"
Write-Host "Nano Banana generation uses Gemini web manually; free account limits apply."
