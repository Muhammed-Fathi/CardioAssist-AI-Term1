# CardioAssist AI Term 1 — Team Dev Portable Wrapper (Windows PowerShell)
# Does NOT change global execution policy. Run via:
#   powershell -NoProfile -ExecutionPolicy Bypass -File delivery\term1-team-dev\scripts\team_dev.ps1 up
# Or invoke Python directly without PowerShell scripts:
#   .\.venv-backend-dev\Scripts\python.exe delivery\term1-team-dev\scripts\team_dev_runtime.py up

[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [ValidateSet("install", "setup", "start", "up", "stop", "status", "verify-isolation", "smoke", "negative-tests")]
    [string]$Action,

    [string]$RunRoot = "",
    [int]$Port = 0,
    [string]$BaseUrl = "",
    [ValidateSet("full", "post-restart")]
    [string]$Phase = "full",
    [string]$ReportDir = "",
    [string]$PythonExe = "",
    [string]$VenvPath = ".venv-backend-dev"
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version Latest

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoRoot = Resolve-Path (Join-Path $ScriptDir "..\..\..")

if ($Action -eq "install") {
    $TargetVenv = Join-Path $RepoRoot $VenvPath
    if (-not (Test-Path $TargetVenv)) {
        Write-Host "[install] creating Python 3.11 venv at $TargetVenv"
        & py -3.11 -m venv $TargetVenv
        if ($LASTEXITCODE -ne 0) { throw "py -3.11 -m venv failed (exit $LASTEXITCODE)" }
    }
    $Py = Join-Path $TargetVenv "Scripts\python.exe"
    & $Py -m pip install --upgrade pip
    if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed (exit $LASTEXITCODE)" }
    & $Py -m pip install -r (Join-Path $RepoRoot "backend\requirements.txt")
    if ($LASTEXITCODE -ne 0) { throw "pip install backend/requirements.txt failed (exit $LASTEXITCODE)" }
    & $Py -m pip check
    if ($LASTEXITCODE -ne 0) { throw "pip check failed (exit $LASTEXITCODE)" }
    Write-Host "[install] OK (exact runtime pins installed, no model/OCR bundles)."
    exit 0
}

if (-not $PythonExe) {
    $Candidate = Join-Path $RepoRoot "$VenvPath\Scripts\python.exe"
    if (Test-Path $Candidate) {
        $PythonExe = $Candidate
    } else {
        throw "Virtual environment Python not found at '$Candidate'. Run with 'install' first or pass -PythonExe."
    }
}

Push-Location $RepoRoot
try {
    switch ($Action) {
        "setup" {
            $ArgsList = @("delivery\term1-team-dev\scripts\team_dev_runtime.py", "setup")
            if ($RunRoot) { $ArgsList += @("--run-root", $RunRoot) }
        }
        "start" {
            if (-not $RunRoot) { throw "-RunRoot is required for 'start'." }
            $ArgsList = @("delivery\term1-team-dev\scripts\team_dev_runtime.py", "start", "--run-root", $RunRoot, "--port", "$Port")
        }
        "up" {
            $ArgsList = @("delivery\term1-team-dev\scripts\team_dev_runtime.py", "up", "--port", "$Port")
            if ($RunRoot) { $ArgsList += @("--run-root", $RunRoot) }
        }
        "stop" {
            if (-not $RunRoot) { throw "-RunRoot is required for 'stop'." }
            $ArgsList = @("delivery\term1-team-dev\scripts\team_dev_runtime.py", "stop", "--run-root", $RunRoot)
        }
        "status" {
            if (-not $RunRoot) { throw "-RunRoot is required for 'status'." }
            $ArgsList = @("delivery\term1-team-dev\scripts\team_dev_runtime.py", "status", "--run-root", $RunRoot)
        }
        "verify-isolation" {
            if (-not $RunRoot) { throw "-RunRoot is required for 'verify-isolation'." }
            $ArgsList = @("delivery\term1-team-dev\scripts\team_dev_runtime.py", "verify-isolation", "--run-root", $RunRoot)
        }
        "smoke" {
            if (-not $RunRoot -or -not $BaseUrl) { throw "-RunRoot and -BaseUrl are required for 'smoke'." }
            $ArgsList = @("delivery\term1-team-dev\scripts\http_smoke_and_regression.py", "--run-root", $RunRoot, "--base-url", $BaseUrl, "--phase", $Phase)
            if ($ReportDir) { $ArgsList += @("--report-dir", $ReportDir) }
        }
        "negative-tests" {
            $ArgsList = @("delivery\term1-team-dev\scripts\negative_isolation_tests.py")
        }
    }
    & $PythonExe @ArgsList
    exit $LASTEXITCODE
} finally {
    Pop-Location
}
