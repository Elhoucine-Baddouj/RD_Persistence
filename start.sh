#!/bin/bash
# Start script pour le Persistence Framework C2 (Linux/Mac)

set -e

echo "========================================"
echo "Persistence Framework C2 Launcher"
echo "========================================"

# Vérifier Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python 3.10+"
    exit 1
fi

echo "✓ Python found"

# Créer venv si nécessaire
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activer venv
source venv/bin/activate

# Installer dépendances
if [ ! -f ".installed" ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
    touch .installed
fi

# Copier .env si nécessaire
if [ ! -f ".env" ]; then
    echo "Copying .env.example..."
    cp .env.example .env
fi

echo ""
echo "========================================"
echo "Persistence Framework C2"
echo "========================================"
echo ""
echo "1. Teamserver (C2 Server)"
echo "2. Beacon Agent (Windows - for testing)"
echo "3. Operator Console"
echo ""

read -p "Select option (1-3): " choice

case $choice in
    1)
        echo "Starting Teamserver..."
        cd server
        python main.py
        ;;
    2)
        echo "Starting Beacon Agent..."
        cd agent
        python beacon.py --server http://localhost:8000 --listener listener_1
        ;;
    3)
        echo "Starting Operator Console..."
        cd operator_console
        python -m cli
        ;;
    *)
        echo "Invalid option"
        exit 1
        ;;
esac
