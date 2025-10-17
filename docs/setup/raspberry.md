# Raspberry Pi Environment setup.

## Install Raspberry Pi Imager
 
1. Download Raspberry Pi Imager from the [official website](https://www.raspberrypi.org/software/).
2. Download the latest version for windows.
 
3. Open Raspberry Pi Imager.
 
    <img src="/../assets/setup/rpi_imager.png" alt="Raspberry Pi Imager" width="600"/>
 
4. Choose **Raspberry Pi 4** from the dropdown **Raspberry Pi Device**.<br>
    To choose the correct OS you click on the **Choose OS** -> **Raspberry Pi OS (other)** -> **Raspberry Pi OS Lite (64-bit)**.<br>
    Please make sure that you are using the **Raspberry Pi OS LITE (Legacy, 64-bit)** and **NOT** the **Raspberry Pi OS (64-bit)**.
 
5. Insert your SD card and click **CHOOSE STORAGE** and select your SD card you want to flash the OS to.
 
6. After clicking next please make sure to select **Edit Settings**
 
7. In the general tab you set the following fields
   - **Hostname**
   - **Username**
   - **Password**
 
    If you know your wifi **ssid** and **password** then also fill that in.
 
8. In the services section, make sure SSH is enabled.
 
9. Once everything is set, click **SAVE** to go back.
 
10. Click **WRITE** to flash the OS to the SD card and confirm that you want to erase all the data on the SD card.
 
11. When the SD card is done flashing you can take it out and put it into the Raspberry Pi.


## Installing Git
To Install git use:
```bash
sudo apt-get install git
```

### SSH connection to gitlab
To be able to connect to the repository stored in gitlab or any other git provider an ssh key is required. To generate this key run: `ssh-keygen -t ed25519 -C "your_email@example.com"` in the terminal of the Raspberry. 

A folder named `.ssh` will be created inside this folder you will find 2 files:

- id_rsa_pub (Public key)
- id_rsa (Private key - DO NOT SHARE WITH ANYONE)

Now navigate to this .ssh folder and run `cat id_rsa_pub`. Copy the contents that is printed to the console and input this in your SSH tokens on your git provider.

### Setting git user on raspberry
To switch between the git user currently developing on the raspberry a small script was created `switch-git-user.sh`.

To use run in root of project
```bash
./scripts/switch-git-user.sh "Name" "Email"
```

## Adding another WiFi network
1. List WiFi networks
    ```bash
    nmcli dev wifi list
    ```
2. Connect to a WiFi network
    ```bash
    sudo nmcli dev wifi connect "SSDID" password "Password"
    ```
3. Verify Connection
    ```bash
    nmcli connection show
    ```
    ```bash
    ip a
    ```
3. Configs are stored:
    ```bash
    cd /etc/NetworkManager/system-connections/
    ```

## Installing Dependencies
1. NPM
    ```bash
    sudo apt install npm
    ```
2. NVM (Switching versions for NPM) [Guide:](https://github.com/nvm-sh/nvm)
    ``` bash
    curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
    nvm install 22
    ```
    ``` bash
    export NVM_DIR="$HOME/.nvm"
    [ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
    [ -s "$NVM_DIR/bash_completion" ] && \. "$NVM_DIR/bash_completion"
    ```
3. OpenCV
    ``` bash
    sudo apt install python3-opencv
    ```

## Known issues
1. When starting the kiosk, it returns `Fatal server error: Cannot run in framebuffer mode.`. This can be inspected through: `sudo journalctl -u kiosk.service -f`
    1. Remove lagacy framebuffer drivers
        ``` bash
        sudo apt-get purge -y xserver-xorg-video-fbdev xserver-xorg-video-fbturbo
        ```
    2. Force X to use the modesettings (KMS) driver
        ``` bash
        sudo mkdir -p /etc/X11/xorg.conf.d
        sudo tee /etc/X11/xorg.conf.d/10-modesetting.conf >/
        dev/null <<'EOF'
        Section "Device"
            Identifier "Pi5-KMS"
            Driver "modesetting"
            Option "AccelMethod" "glamor"
        EndSection
        EOF
        ```

