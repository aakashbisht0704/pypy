#!/bin/bash
echo "Installing ML Service Dependencies..."
echo

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing Python packages..."
pip install -r requirements.txt

echo
echo "Installation complete!"
echo
echo "To start the ML service:"
echo "1. Activate the virtual environment: source venv/bin/activate"
echo "2. Run: python start_server.py"
echo
