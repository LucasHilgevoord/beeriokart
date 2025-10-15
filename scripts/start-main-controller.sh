#!/bin/bash

BLUE='\033[0;34m'
GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="$SCRIPT_DIR/../code/vision/main_controller"

# Change to target directory
if [ ! -d "$TARGET_DIR" ]; then
        echo -e "${RED}[ERROR] Directory not found: $TARGET_DIR${NC}"
        exit 1
fi
cd "$TARGET_DIR"

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
        echo -e "${BLUE}[MAIN CONTROLLER] Creating virtual environment...${NC}"
        python -m venv --system-site-packages venv || {
                echo -e "${RED}[ERROR] Failed to create venv. Installing python3-venv...${NC}"
                exit 1
        }
        echo -e "${BLUE}[MAIN CONTROLLER] Activating virtual environment...${NC}" && \
        source venv/bin/activate && \

        echo -e "${BLUE}[MAIN CONTROLLER] Installing system dependencies...${NC}" && \
        sudo apt install -y libcap-dev python3-picamera2 ffmpeg python3-opencv && \

        echo -e "${BLUE}[MAIN CONTROLLER] Installing Python dependencies...${NC}" && \
        pip install -r requirements.txt
else
        source venv/bin/activate
fi

echo "[MAIN CONTROLLER] Starting main controller..."
python src/main.py