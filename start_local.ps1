param(
    [string]$HostAddress = "127.0.0.1",
    [int]$Port = 8000,
    [switch]$RebuildFrontend
)

$ErrorActionPreference = "Stop"
$RootDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RootDir

Write-Host "============================================" -ForegroundColor Cyan
Write-Host "  DocuAsk - Local Hosting Startup" -ForegroundColor Cyan
Write-Host "============================================" -ForegroundColor Cyan

if ($RebuildFrontend -or -not (Test-Path "frontend\dist\index.html")) {
    Write-Host "[1/3] Building React frontend..." -ForegroundColor Yellow
    Push-Location frontend
    if (-not (Test-Path "node_modules")) {
        cmd /c npm install
    }
    cmd /c npm run build
    Pop-Location
} else {
    Write-Host "[1/3] React build ready (pass -RebuildFrontend to force rebuild)." -ForegroundColor Green
}

Write-Host "[2/3] Applying Django database migrations..." -ForegroundColor Yellow
Push-Location backend
python manage.py migrate --noinput

Write-Host "[3/3] Starting DocuAsk at http://${HostAddress}:${Port}/" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop." -ForegroundColor DarkGray
python manage.py runserver "${HostAddress}:${Port}"
Pop-Location
