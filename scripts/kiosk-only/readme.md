# Raspberry Pi 5 Dual Display Kiosk

A simple kiosk setup for Raspberry Pi 5 that displays different web pages on HDMI-1 and HDMI-2.

## Quick Setup

1. **Run the setup script** (only needed once):
   ```bash
   cd /home/admin/kiosk
   sudo ./setup.sh
   ```

2. **Edit the configuration** to set your URLs:
   ```bash
   nano config.sh
   ```

3. **Reboot** to start the kiosk automatically:
   ```bash
   sudo reboot
   ```

## Configuration

Edit `config.sh` to customize:

```bash
# URLs for each display
HDMI1_URL="http://192.168.2.10/dashboard-dummy"
HDMI2_URL="http://192.168.2.10/dashboard-dummy"

# Zoom levels (1.0 = 100%, 1.5 = 150%, 2.0 = 200%)
HDMI1_ZOOM="1.5"
HDMI2_ZOOM="1.5"
```

## Manual Control

- **Start kiosk**: `sudo systemctl start kiosk.service`
- **Stop kiosk**: `sudo systemctl stop kiosk.service`
- **Check status**: `sudo systemctl status kiosk.service`
- **View logs**: `sudo journalctl -u kiosk.service -f`
- **Disable auto-start**: `sudo systemctl disable kiosk.service`
- **Enable auto-start**: `sudo systemctl enable kiosk.service`

## Files

- `setup.sh` - Initial setup script (run once)
- `config.sh` - Configuration file (edit this for your URLs)
- `start_kiosk.sh` - Main kiosk script (runs automatically)
- `README.md` - This file

## Features

- ✅ Automatic startup on boot
- ✅ Dual display support (different URLs on each HDMI)
- ✅ Configurable zoom levels
- ✅ Full-screen kiosk mode
- ✅ Cursor hiding
- ✅ Screen saver disabled
- ✅ Auto-restart on failure
- ✅ Easy configuration editing

## Troubleshooting

If the kiosk doesn't start:

1. Check the service status:
   ```bash
   sudo systemctl status kiosk.service
   ```

2. Check the logs:
   ```bash
   sudo journalctl -u kiosk.service -f
   ```

3. Test manually:
   ```bash
   cd /home/admin/kiosk
   ./start_kiosk.sh
   ```

4. Verify X server permissions:
   ```bash
   sudo dpkg-reconfigure x11-common
   ```

## Display Configuration

The script automatically detects connected displays. For Pi5:
- HDMI-1 is usually the first display
- HDMI-2 is usually the second display

If you need to adjust display names, edit the `config.sh` file.