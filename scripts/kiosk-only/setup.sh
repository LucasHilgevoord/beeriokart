#!/bin/bash

# Simple Kiosk Setup Script for Raspberry Pi 5
# This script sets up a dual-display kiosk with different URLs on each HDMI output

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

print_status() { echo -e "${BLUE}[KIOSK]${NC} $1"; }
print_success() { echo -e "${GREEN}[KIOSK]${NC} $1"; }
print_warning() { echo -e "${YELLOW}[KIOSK]${NC} $1"; }
print_error() { echo -e "${RED}[KIOSK]${NC} $1"; }

# Change this to the correct user
USER="melvin"

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

print_status "Setting up Raspberry Pi 4 Kiosk..."

# Install required packages
print_status "Installing required packages..."
sudo apt-get update
sudo apt-get install -y \
    xserver-xorg \
    x11-xserver-utils \
    xinit \
    openbox \
    chromium-browser \
    unclutter

# Configure auto-login for the user
print_status "Configuring auto-login..."
sudo mkdir -p /etc/systemd/system/getty@tty1.service.d
sudo tee /etc/systemd/system/getty@tty1.service.d/override.conf > /dev/null << 'EOF'
[Service]
ExecStart=
ExecStart=-/sbin/agetty --noissue --autologin $USER %I $TERM
Type=idle
EOF

# Configure X server permissions
print_status "Configuring X server permissions..."
sudo tee /etc/X11/Xwrapper.config > /dev/null << 'EOF'
allowed_users=anybody
needs_root_rights=yes
EOF

# Create the kiosk systemd service
print_status "Creating kiosk systemd service..."
sudo tee /etc/systemd/system/kiosk.service > /dev/null << EOF
[Unit]
Description=Raspberry Pi Dual Display Kiosk
After=multi-user.target network.target
Wants=multi-user.target

[Service]
Type=simple
User=$USER
Environment=DISPLAY=:0
Environment=HOME=/home/$USER
ExecStartPre=/bin/sleep 15
ExecStart=/bin/bash $SCRIPT_DIR/start_kiosk.sh
Restart=on-failure
RestartSec=10
WorkingDirectory=/home/$USER
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Enable the service
print_status "Enabling kiosk service..."
sudo systemctl daemon-reload
sudo systemctl enable kiosk.service

# Set proper permissions
chmod +x "$SCRIPT_DIR/start_kiosk.sh"
chmod +x "$SCRIPT_DIR/config.sh"

print_success "Kiosk setup complete!"
print_status "Configuration files are in: $SCRIPT_DIR"
print_status "Edit $SCRIPT_DIR/config.sh to change URLs and zoom levels"
print_status ""
print_status "The kiosk will start automatically after reboot."
print_status "To start manually: sudo systemctl start kiosk.service"
print_status "To check status: sudo systemctl status kiosk.service"
print_status "To view logs: sudo journalctl -u kiosk.service -f"
print_status ""
print_warning "Please reboot your Pi to start the kiosk: sudo reboot"