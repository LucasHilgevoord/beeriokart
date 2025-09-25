#!/bin/bash

# Kiosk startup script - runs the actual kiosk displays
# This script is called by the systemd service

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

print_status "Starting dual display kiosk..."
print_status "HDMI-1: $HDMI1_URL (zoom: ${HDMI1_ZOOM}x)"
print_status "HDMI-2: $HDMI2_URL (zoom: ${HDMI2_ZOOM}x)"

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

# Configure dual displays
print_status "Configuring dual display setup..."

# Wait a bit more for displays to be detected
sleep 5

# Get connected displays
CONNECTED_DISPLAYS=$(xrandr 2>/dev/null | grep " connected" | awk '{print $1}')
DISPLAY_COUNT=$(echo "$CONNECTED_DISPLAYS" | wc -l)

print_status "Connected displays: $DISPLAY_COUNT"
echo "$CONNECTED_DISPLAYS" | while read -r display; do
    print_status "Found display: $display"
done

# Convert to array
DISPLAYS_ARRAY=($CONNECTED_DISPLAYS)

if [ "$DISPLAY_COUNT" -ge 2 ]; then
    print_status "Setting up dual display configuration..."
    
    # Use first two displays
    DISPLAY1="${DISPLAYS_ARRAY[0]}"
    DISPLAY2="${DISPLAYS_ARRAY[1]}"
    
    print_status "Primary display: $DISPLAY1"
    print_status "Secondary display: $DISPLAY2"
    
    # Configure displays side by side
    xrandr --output "$DISPLAY1" --auto --primary
    xrandr --output "$DISPLAY2" --auto --right-of "$DISPLAY1"
    
    # Get primary display width for positioning
    PRIMARY_WIDTH=$(xrandr | grep "$DISPLAY1" | grep -oP '\d+x\d+' | cut -d'x' -f1 | head -1)
    PRIMARY_WIDTH=${PRIMARY_WIDTH:-1920}  # Default fallback
    
    print_status "Primary display width: ${PRIMARY_WIDTH}px"
    
    # Function to start Chromium on a specific display
    start_chromium() {
        local display_name=$1
        local window_position=$2
        local user_data_dir=$3
        local url=$4
        local zoom_level=$5
        
        print_status "Starting Chromium on $display_name with URL: $url"
        
        chromium-browser \
            --kiosk \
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
            --force-device-scale-factor="$zoom_level" \
            --window-position="$window_position" \
            --user-data-dir="$user_data_dir" \
            --no-sandbox \
            "$url" &
    }
    
    # Start Chromium on both displays
    print_status "Starting Chromium on primary display..."
    start_chromium "$DISPLAY1" "0,0" "/tmp/chromium-kiosk-1" "$HDMI1_URL" "$HDMI1_ZOOM"
    
    sleep 3
    
    print_status "Starting Chromium on secondary display..."
    start_chromium "$DISPLAY2" "${PRIMARY_WIDTH},0" "/tmp/chromium-kiosk-2" "$HDMI2_URL" "$HDMI2_ZOOM"
    
    print_success "Dual display kiosk started successfully!"
    
elif [ "$DISPLAY_COUNT" -eq 1 ]; then
    print_warning "Only one display detected, starting single display kiosk..."
    
    DISPLAY1="${DISPLAYS_ARRAY[0]}"
    xrandr --output "$DISPLAY1" --auto --primary
    
    chromium-browser \
        --kiosk \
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
        --force-device-scale-factor="$HDMI1_ZOOM" \
        --user-data-dir="/tmp/chromium-kiosk" \
        --no-sandbox \
        "$HDMI1_URL" &
    
    print_success "Single display kiosk started!"
    
else
    print_error "No displays detected!"
    exit 1
fi

# Keep the script running to maintain the session
print_status "Kiosk is running. Press Ctrl+C to stop."
wait