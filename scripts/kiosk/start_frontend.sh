#!/bin/bash

export NVM_DIR="$HOME/.nvm"
[ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
[ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"

echo "[KIOSK] Using Node version: $(node -v)"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

cd "$SCRIPT_DIR/../../code/vision/projection/frontend" || {
	echo "Directory not found!";
	exit 1;
}

echo "Selecting correct version..."
nvm use 22

echo "Installing dependencies..."
npm install

echo "Starting dev server..."
npm run dev
