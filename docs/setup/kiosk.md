# Setting up Chromium Kiosk Mode on Raspberry pi

For this project the raspberry pi needs to be able to display a webpage. 
To do this we use a Chromium Kiosk to set this up we have 3 scripts in the `scripts/kiosk/` folder.

- `config.sh` This file can be edited to change the destination url and the zoom.
- `setup.sh` This file is the only file that needs to be run on the pi.
- `start_kiosk.sh` This script runs the code required to start the kiosk. (Will run automatically on reboot)

## Setting up
To set up the kiosk ssh into the pi or connect a monitor and keyboard to the pi and folow these steps:
- Edit the `config.sh`, `setup.sh`, and enter in your pi username
- `cd {project-folder}/` into the project folder
- `cd scripts/kiosk/` open the kiosk scripts folder
- Check to make sure the config.sh file has the correct url
- `chmod +x setup.sh` make setup.sh executable
- `sudo ./setup.sh` run the setup file
- `sudo reboot` reboot the system to test (Make sure to connect a display to the pi)

**(WARNING: Editing the bash files in windows can cause the file to not work on linux to fix this run `dos2unix {script}.sh` to fix the formatting)**

## Manual Control

- **Start kiosk**: `sudo systemctl start kiosk.service`
- **Stop kiosk**: `sudo systemctl stop kiosk.service`
- **Check status**: `sudo systemctl status kiosk.service`
- **View logs**: `sudo journalctl -u kiosk.service -f`
- **Disable auto-start**: `sudo systemctl disable kiosk.service`
- **Enable auto-start**: `sudo systemctl enable kiosk.service`