#!/bin/bash

## Setup the Canbus
### /boot/firmware/config.txt

set -e

CONFIG_FILE="/boot/firmware/config.txt"

echo "Setting up CAN bus on Raspberry Pi..."


if [ ! -f $CONFIG_FILE ]; then
    echo "File not found!"
fi

echo "Backing up current config.txt"
sudo cp "$CONFIGFILE" "$CONFIGFILE.bak"

echo "Adding CAN and SPI overlays..."
sudo sed -i '/^dtparam=spi=.*/d' "$CONFIGFILE"


cat <<EOF | sudo tee -a "$CONFIGFILE" 
dtparam=spi=on 
dtoverlay=mcp2515-can0,oscillator=8000000,interrupt=25
dtoverlay=spi-bcm2835-overlay 
EOF


echo "Installing can-utils..."
sudo apt update
sudo apt install -y can-utils


echo "Bringing up CAN interface..."
sudo ip link set can0 up type can bitrate 500000

echo "Setup complete. You may need to reboot for overlays to fully apply."
