#!/bin/bash
# AI Voice Studio — One-command setup
# Usage: bash setup.sh
# Run from inside the backend/ directory.

set -e

echo ""
echo "===========================================================" 
echo "  AI Voice Studio — Backend Setup"
echo "==========================================================="
echo ""

# 1. PyTorch (CPU by default — change 'cpu' to 'cu121' for NVIDIA GPU)
echo "[1/3] Installing PyTorch..."
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu

# 2. OpenVoice V2
echo "[2/3] Installing OpenVoice V2..."
pip install git+https://github.com/myshell-ai/OpenVoice.git

# 3. Checkpoints
echo "[3/3] Downloading model checkpoints (~500MB)..."
mkdir -p checkpoints

if command -v wget &> /dev/null; then
    wget -q --show-progress \
        "https://myshell-public-repo-hosting.s3.amazonaws.com/openvoice/basespeakers.zip" \
        -O checkpoints/basespeakers.zip
else
    curl -L --progress-bar \
        "https://myshell-public-repo-hosting.s3.amazonaws.com/openvoice/basespeakers.zip" \
        -o checkpoints/basespeakers.zip
fi

unzip -q -o checkpoints/basespeakers.zip -d checkpoints/
rm checkpoints/basespeakers.zip

echo ""
echo "===========================================================" 
echo "  Setup complete!"
echo "  Checkpoints: backend/checkpoints/"
echo ""
echo "  Next steps:"
echo "    cp .env.example .env        # fill in your DB password"
echo "    alembic upgrade head        # run DB migrations"
echo "    uvicorn main:app --reload   # start the server"
echo "==========================================================="
