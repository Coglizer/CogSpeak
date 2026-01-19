#!/bin/bash
echo "Starting Cog Speak..."
cd "$(dirname "$0")"
source venv/bin/activate
python src/app.py
