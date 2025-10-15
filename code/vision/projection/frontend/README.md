# Frontend

## Getting Started
1. `sudo apt install npm`, install npm
2. `npm i node.js`, install node.js
3. `npm install`, install the dependencies
4. `npm run dev`, run the vite client.

## Running the page on Raspberry but access it though windows browser
1. **Find your Raspberry Pi’s IP address** on the local network:

   ```bash
   hostname -I
   ```

   Example output:

   ```
   192.168.1.42
   ```

2. **Start the Vite dev server so it’s visible to the network:**

   ```bash
   npm run dev -- --host
   ```

   or explicitly:

   ```bash
   vite --host 0.0.0.0
   ```

   You’ll then see something like:

   ```
   Local:    http://localhost:5173/
   Network:  http://192.168.1.42:5173/
   ```

3. **On your Windows PC**, open a browser and visit:

   ```
   http://192.168.1.42:5173/
   ```

   (Replace `192.168.1.42` with your Pi’s actual IP address.)
4. Make sure both devices (Windows + Pi) are on the **same Wi-Fi / LAN** network.

## Used Sources
- [Pixi.js Beginner Tutorial](https://www.youtube.com/playlist?list=PLjcjAqAnHd1ELH6j5RZaT2Ilvwj1sMCi6)