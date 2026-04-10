#!/bin/bash
echo "========================================"
echo "  SmartAttend - Setup Script (Linux/Mac)"
echo "========================================"

echo "[1/4] Creating virtual environment..."
python3 -m venv venv

echo "[2/4] Activating virtual environment..."
source venv/bin/activate

echo "[3/4] Installing dependencies..."
pip install -r requirements.txt

echo "[4/4] Starting application..."
python app.py
