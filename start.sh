#!/bin/bash
cd "$(dirname "$0")"

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
source venv/bin/activate

# Setup Kaggle Credentials
export KAGGLE_USERNAME="sakshampatelll"
export KAGGLE_KEY="KGAT_3b1f97066c0e9bef54b4a6bb06dd6d06"

# Install requirements
echo "Installing requirements..."
pip install -r requirements.txt

# Run app
echo "Starting Flask app..."
python app.py
