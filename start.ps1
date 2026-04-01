param(
    [string]$Component = ""
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Persistence Framework C2 Launcher" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan

# Check Python
$pythonVersion = (python --version 2>&1)
if ($?) {
    Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
} else {
    Write-Host "❌ Python not found. Install Python 3.10+" -ForegroundColor Red
    exit 1
}

# Create venv if not exists
if (!(Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate venv
& ".\venv\Scripts\Activate.ps1"

# Install dependencies if needed
if (!(Test-Path ".installed")) {
    Write-Host "Installing dependencies..." -ForegroundColor Yellow
    pip install -r requirements.txt
    New-Item -ItemType File ".installed" | Out-Null
}

# Copy .env if needed
if (!(Test-Path ".env")) {
    Write-Host "Copying .env.example to .env..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "What would you like to start?" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Teamserver (C2 Server)"
Write-Host "2. Beacon Agent (Windows)"
Write-Host "3. Operator Console"
Write-Host ""

if ($Component -eq "") {
    $choice = Read-Host "Select option (1-3)"
} else {
    $choice = $Component
}

switch ($choice) {
    "1" {
        Write-Host "Starting Teamserver..." -ForegroundColor Green
        Set-Location server
        python main.py
    }
    "2" {
        Write-Host "Starting Beacon Agent..." -ForegroundColor Green
        Set-Location agent
        python beacon.py --server http://localhost:8000 --listener listener_1
    }
    "3" {
        Write-Host "Starting Operator Console..." -ForegroundColor Green
        Set-Location operator_console
        python -m cli
    }
    default {
        Write-Host "Invalid option" -ForegroundColor Red
        exit 1
    }
}
