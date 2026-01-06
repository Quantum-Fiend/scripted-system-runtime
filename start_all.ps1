# Scripted System Runtime - Startup Script
$ErrorActionPreference = "Stop"

Write-Host ">>> Starting Scripted System Runtime (Production Mode)" -ForegroundColor Cyan

# 1. Environment Check
Write-Host "[1/3] Checking Dependencies..."
python --version
if ($LASTEXITCODE -ne 0) { Write-Error "Python is required." }

# 2. Compile Policies
Write-Host "[2/3] Compiling Security Policies..."
python policies/policy_compiler.py policies/ruby/example_policy.rb policies/policies.json
if ($LASTEXITCODE -ne 0) { Write-Error "Policy Compilation Failed." }
Write-Host "Policy Compilation Successful." -ForegroundColor Green

# 3. Start Components
Write-Host "[3/3] Launching Components..."

# Start Dashboard in Background
$dashProc = Start-Process python -ArgumentList "analysis/dashboard_server.py" -PassThru -WindowStyle Hidden
Write-Host "   + Dashboard started at http://localhost:8000 (PID: $($dashProc.Id))"

# Start Runtime (Simulation since Lua is missing, or real if present)
Write-Host "   + Starting Runtime Kernel..." -NoNewline

$luaPath = (Get-Command "lua" -ErrorAction SilentlyContinue).Source
if ($luaPath) {
    try {
         Start-Process -FilePath "powershell" -ArgumentList "-c", "lua lua/runtime.lua > runtime.log 2>&1" -WindowStyle Minimized
         Write-Host " [Lua Engine] Started." -ForegroundColor Green
    } catch {
         Write-Host " Failed." -ForegroundColor Red
    }
} else {
    Write-Host " Lua not found. Switching to Python Emulator..." -ForegroundColor Yellow
    try {
        Start-Process -FilePath "powershell" -ArgumentList "-c", "python lua/runtime_emulator.py > runtime.log 2>&1" -WindowStyle Minimized
        Write-Host " [Python Emulator] Started." -ForegroundColor Green
    } catch {
        Write-Host " Emulator Failed." -ForegroundColor Red
    }
}

Write-Host "`nSystem is LIVE." -ForegroundColor Green
Write-Host "Press Enter to stop all services..."
Read-Host

# Cleanup
Stop-Process -Id $dashProc.Id -Force
Write-Host "Services stopped."
