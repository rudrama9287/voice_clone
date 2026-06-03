@echo off
echo.
echo ===========================================================
echo   AI Voice Studio - Backend Setup (Windows)
echo ===========================================================
echo.

echo [1/3] Installing PyTorch...
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu

echo [2/3] Installing OpenVoice V2...
pip install git+https://github.com/myshell-ai/OpenVoice.git

echo [3/3] Downloading model checkpoints (~500MB)...
if not exist checkpoints mkdir checkpoints

powershell -Command "Invoke-WebRequest -Uri 'https://myshell-public-repo-hosting.s3.amazonaws.com/openvoice/basespeakers.zip' -OutFile 'checkpoints\basespeakers.zip'"
powershell -Command "Expand-Archive -Path 'checkpoints\basespeakers.zip' -DestinationPath 'checkpoints' -Force"
del checkpoints\basespeakers.zip

echo.
echo ===========================================================
echo   Setup complete!
echo   Checkpoints: backend\checkpoints\
echo.
echo   Next steps:
echo     copy .env.example .env
echo     alembic upgrade head
echo     uvicorn main:app --reload
echo ===========================================================
