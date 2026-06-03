<#
.SYNOPSIS
AI Voice Studio — Windows Setup Script (PowerShell)
#>

Write-Host ""
Write-Host "==========================================================="
Write-Host "  AI Voice Studio — Backend Setup (Windows)"
Write-Host "==========================================================="
Write-Host ""

# 1. PyTorch
Write-Host "[1/3] Installing PyTorch..."
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu

# 2. OpenVoice V2
Write-Host "[2/3] Installing OpenVoice V2..."
pip install git+https://github.com/myshell-ai/OpenVoice.git

# 3. Checkpoints
Write-Host "[3/3] Downloading model checkpoints (~500MB)..."
$checkpointDir = "checkpoints"
If (!(Test-Path $checkpointDir)) {
    New-Item -ItemType Directory -Force -Path $checkpointDir | Out-Null
}

$zipPath = "$checkpointDir\basespeakers.zip"
Invoke-WebRequest -Uri "https://myshell-public-repo-hosting.s3.amazonaws.com/openvoice/basespeakers.zip" -OutFile $zipPath

Write-Host "Extracting checkpoints..."
Expand-Archive -Path $zipPath -DestinationPath $checkpointDir -Force
Remove-Item -Path $zipPath

Write-Host ""
Write-Host "==========================================================="
Write-Host "  Setup complete!"
Write-Host "  Checkpoints: backend/checkpoints/"
Write-Host ""
Write-Host "  Next steps:"
Write-Host "    cp .env.example .env        # fill in your DB password"
Write-Host "    alembic upgrade head        # run DB migrations"
Write-Host "    uvicorn main:app --reload   # start the server"
Write-Host "==========================================================="
