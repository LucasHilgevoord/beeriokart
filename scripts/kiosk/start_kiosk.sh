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

if [ "$USE_DEV_SERVER" = true ]; then
    print_status "Starting development server..."
    KIOSK_URL="$DEV_SERVER_URL"
    "$SCRIPT_DIR/start_frontend.sh" &
else
    print_status "Using production NGINX server at $NGINX_SERVER_URL"
    KIOSK_URL="$NGINX_SERVER_URL"
fi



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

print_status "Waiting for frontend to be ready at $KIOSK_URL..."
for i in {1..120}; do
  if curl -s -o /dev/null -L "$KIOSK_URL"; then
    print_success "Frontend is up"
    break
  fi
  sleep 1
done

# Start Firefox ESR
print_status "Starting Firefox ESR in kiosk mode..."

# Clean, throwaway profile
FIREFOX_PROFILE=/tmp/firefox-kiosk
mkdir -p "$FIREFOX_PROFILE"

# Persist prefs
cat > "$FIREFOX_PROFILE/user.js" <<EOF
user_pref("browser.aboutwelcome.enabled", false);
user_pref("browser.startup.page", 1);
user_pref("browser.startup.homepage", "$KIOSK_URL");
user_pref("browser.sessionstore.resume_session_once", false);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);
user_pref("toolkit.winRegisterApplicationRestart", false);
user_pref("browser.tabs.warnOnOpen", false);
user_pref("layout.css.devPixelsPerPx", "${KIOSK_ZOOM:-1.0}");
EOF

# Launch Firefox
export MOZ_USE_XINPUT2=1
export MOZ_DISABLE_RDD_SANDBOX=1
export MOZ_X11_EGL=1

firefox-esr \
  --kiosk "$KIOSK_URL" \
  --private-window \
  --new-instance \
  --no-remote \
  --profile "$FIREFOX_PROFILE" &


print_success "Single display kiosk started!"

# Keep the script running to maintain the session
print_status "Kiosk is running. Press Ctrl+C to stop."
wait
