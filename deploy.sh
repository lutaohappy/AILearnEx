#!/bin/bash
# AILearnEx deployment script for 77 server
set -e

echo "=== AILearnEx Deployment ==="

# Check dependencies
echo "[1/6] Checking Python..."
python3 --version

echo "[2/6] Creating virtual environment..."
cd /opt/AILearnEx/backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

echo "[3/6] Checking LibreOffice..."
which libreoffice || echo "WARNING: LibreOffice not found. Install with: apt install libreoffice"

echo "[4/6] Setting up directories..."
mkdir -p uploads/materials uploads/previews uploads/submissions

echo "[5/6] Creating .env..."
if [ ! -f .env ]; then
    cp .env.example .env
fi

echo "[6/6] Starting server..."
uvicorn app.main:app --host 0.0.0.0 --port 5000 &
echo "Server started on port 5000"
echo "=== Done! ==="
echo "Access API docs at: http://192.168.200.77:5000/docs"
echo "Default admin: admin / admin123"
