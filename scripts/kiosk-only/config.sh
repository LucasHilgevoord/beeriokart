#!/bin/bash

# Kiosk Configuration
# Edit these values to customize your setup

# URLs for each display
HDMI1_URL="http://192.168.2.10/dashboard-dummy"
HDMI2_URL="http://192.168.2.10/dashboard"

# Zoom levels (1.0 = 100%, 1.5 = 150%, 2.0 = 200%)
HDMI1_ZOOM="1.5"
HDMI2_ZOOM="1.5"

# Display names (usually HDMI-1 and HDMI-2 for Pi5)
PRIMARY_DISPLAY="HDMI-1"
SECONDARY_DISPLAY="HDMI-2"

# Auto-login user
KIOSK_USER="admin"