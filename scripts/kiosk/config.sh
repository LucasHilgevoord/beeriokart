#!/bin/bash

# Kiosk Configuration
# Edit these values to customize your setup

# Development server URL (for npm / Vite / start_frontend.sh)
DEV_SERVER_URL="http://localhost:5173"

# Production NGINX server URL (example using port 8080)
NGINX_SERVER_URL="http://localhost:8080"

# Zoom level (1.0 = 100%, 1.5 = 150%, 2.0 = 200%)
KIOSK_ZOOM="1.0"

# Display name (usually HDMI-1 for Pi5)
PRIMARY_DISPLAY="HDMI-1"

# Auto-login user
KIOSK_USER="beerio"

# Use development server instead of production URL
USE_DEV_SERVER=false