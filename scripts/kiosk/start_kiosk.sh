#!/bin/bash

# Kiosk startup script - runs the actual kiosk display
# This script is called by the systemd service
echo setup the link to can0 device and set bitrate to 500000
sudo ip link set can0 up type can bitrate 500000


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

# Get script directory and load configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/config.sh"

# Start npm server
"$SCRIPT_DIR/start_frontend.sh" &


print_status "Starting single display kiosk..."
print_status "Display URL: $KIOSK_URL (zoom: ${KIOSK_ZOOM}x)"

# Set display
export DISPLAY=:0

# Start X server if not already running
if ! pgrep -x "Xorg" > /dev/null && ! pgrep -x "X" > /dev/null; then
    print_status "Starting X server..."
    startx &
    sleep 8
else
    print_status "X server is already running"
fi

# Wait for X server to be ready
print_status "Waiting for X server to be ready..."
timeout=30
while ! xset q >/dev/null 2>&1 && [ $timeout -gt 0 ]; do
    sleep 2
    timeout=$((timeout - 2))
done

if [ $timeout -le 0 ]; then
    print_error "X server failed to start"
    exit 1
fi

print_success "X server is ready"

# Configure display settings
print_status "Configuring display settings..."
xset s off         # Disable screen saver
xset -dpms         # Disable power management
xset s noblank     # Disable screen blanking

# Start window manager
print_status "Starting window manager..."
openbox-session &
sleep 3

# Start unclutter to hide cursor
print_status "Starting cursor hider..."
unclutter -idle 1 &

# Detect primary display
print_status "Detecting connected display..."
DISPLAY1=$(xrandr 2>/dev/null | grep " connected" | awk '{print $1}' | head -1)

if [ -z "$DISPLAY1" ]; then
    print_error "No display detected!"
    exit 1
fi

print_status "Using display: $DISPLAY1"
xrandr --output "$DISPLAY1" --auto --primary

# Start Chromium
print_status "Starting Chromium in fullscreen mode..."
chromium-browser \
    --app="$KIOSK_URL" \
    --start-fullscreen \
    --auto-open-devtools-for-tabs \
    --noerrdialogs \
    --disable-infobars \
    --disable-session-crashed-bubble \
    --disable-restore-session-state \
    --disable-background-timer-throttling \
    --disable-renderer-backgrounding \
    --disable-backgrounding-occluded-windows \
    --disable-features=TranslateUI \
    --disable-component-extensions-with-background-pages \
    --disable-web-security \
    --disable-features=VizDisplayCompositor \
    --force-device-scale-factor="$KIOSK_ZOOM" \
    --user-data-dir="/tmp/chromium-kiosk" &

# print_status "Starting Chromium in kiosk mode..."
# chromium-browser \
#     --kiosk \
#     --noerrdialogs \
#     --disable-infobars \
#     --disable-session-crashed-bubble \
#     --disable-restore-session-state \
#     --disable-background-timer-throttling \
#     --disable-renderer-backgrounding \
#     --disable-backgrounding-occluded-windows \
#     --disable-features=TranslateUI \
#     --disable-component-extensions-with-background-pages \
#     --disable-web-security \
#     --disable-features=VizDisplayCompositor \
#     --force-device-scale-factor="$KIOSK_ZOOM" \
#     --user-data-dir="/tmp/chromium-kiosk" \
#     --no-sandbox \
#     "$KIOSK_URL" & \
# TODO: Remove devtools on publish

print_success "Single display kiosk started!"

# Keep the script running to maintain the session
print_status "Kiosk is running. Press Ctrl+C to stop."
wait
