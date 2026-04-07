# Build SmartSort: install deps, editable package, PyInstaller, optional Inno Setup installer.
# Requires a virtual environment at .\venv or .\.venv (create with: python -m venv venv)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path $PSScriptRoot -Parent
Set-Location $ProjectRoot

$activate = $null
foreach ($name in @("venv", ".venv")) {
    $candidate = Join-Path $ProjectRoot "$name\Scripts\Activate.ps1"
    if (Test-Path $candidate) {
        $activate = $candidate
        break
    }
}

if (-not $activate) {
    Write-Error "No virtual environment found. Create one from the project root:`n  python -m venv venv`nThen: .\\venv\\Scripts\\Activate.ps1`n  python -m pip install -r requirements.txt"
    exit 1
}

Write-Host "Activating: $activate"
. $activate

Write-Host "Using Python: $(Get-Command python | Select-Object -ExpandProperty Source)"
python -m pip install -r requirements.txt
python -m pip install -e .

Write-Host "Running PyInstaller..."
python -m PyInstaller --noconfirm smartsort.spec
if ($LASTEXITCODE -ne 0) {
    Write-Error "PyInstaller failed (exit $LASTEXITCODE)."
    exit $LASTEXITCODE
}

$iscc = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
if (Test-Path $iscc) {
    if (Test-Path (Join-Path $ProjectRoot "installer\SmartSort.iss")) {
        $distApp = Join-Path $ProjectRoot "dist\SmartSort"
        if (Test-Path $distApp) {
            Write-Host "Building installer with Inno Setup..."
            & $iscc (Join-Path $ProjectRoot "installer\SmartSort.iss")
        } else {
            Write-Warning "dist\SmartSort missing; skip Inno Setup."
        }
    }
} else {
    Write-Host "Inno Setup 6 not found; skipping .exe installer. Build output: dist\SmartSort\"
}

Write-Host "Done. Application folder: $ProjectRoot\dist\SmartSort\"
