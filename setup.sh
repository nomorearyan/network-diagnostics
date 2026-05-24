#!/bin/bash
echo "Setting up Network Diagnostics Tool..."
chmod +x diagnostics.py

if command -v pip3 &> /dev/null; then
    pip3 install -r requirements.txt
elif command -v pip &> /dev/null; then
    pip install -r requirements.txt
else
    echo "Warning: pip not found. Install colorama manually."
fi

echo ""
echo "Setup complete!"
echo ""
echo "Run full diagnostics : python diagnostics.py"
echo "Ping checks only     : python diagnostics.py --ping-only"
echo "DNS checks only      : python diagnostics.py --dns-only"
echo "Enable logging       : python diagnostics.py --log"
