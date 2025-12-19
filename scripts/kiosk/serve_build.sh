#!/bin/bash

# Exit immediately if a command exits with a non-zero status
set -e

NGINX_CONF="/etc/nginx/sites-available/default"
NGINX_DIR="/usr/share/nginx/html"
PORT=8080
DOMAIN="localhost"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BUILD_DIR="dist"

if ! command -v nginx >/dev/null 2>&1; then
    echo "Nginx is not installed. Installing..."
    sudo apt update
    sudo apt install -y nginx
    sudo systemctl enable nginx
    sudo systemctl start nginx
fi

# Nginx setup
if [ ! -d "$NGINX_DIR" ]; then
    echo "Nginx root folder '$NGINX_DIR' does not exist. Creating it..."
    sudo mkdir -p "$NGINX_DIR"
    sudo chown -R www-data:www-data "$NGINX_DIR"
    sudo chmod -R 755 "$NGINX_DIR"
fi

# Build configuration
cd "$SCRIPT_DIR/../../code/vision/projection/frontend" || {
	echo "Directory not found!";
	exit 1;
}

# Build npm project
echo "Building the project..."
npm install
npm run build

# Check if build directory exists
if [ ! -d "$BUILD_DIR" ]; then
  echo "Error: Build directory '$BUILD_DIR' does not exist!"
  exit 1
fi

# Deploy to Nginx folder
echo "Deploying build files to Nginx folder..."
sudo rm -rf "$NGINX_DIR"/*
sudo cp -r "$BUILD_DIR"/. "$NGINX_DIR"/

# Set correct permissions
sudo chown -R www-data:www-data "$NGINX_DIR"
sudo chmod -R 755 "$NGINX_DIR"

# Override default Nginx configuration
echo "Setting up Nginx configuration..."
sudo bash -c "cat > $NGINX_CONF" <<EOL
server {
    listen $PORT;
    server_name $DOMAIN;

    root $NGINX_DIR;
    index index.html;

    # SPA fallback to index.html
    location / {
        try_files \$uri /index.html;
    }

    # Serve static assets efficiently
    location ~* \.(?:ico|css|js|gif|jpe?g|png|woff2?|eot|ttf|svg|mp4)$ {
        expires 30d;
        add_header Cache-Control "public";
    }

    error_page 404 /index.html;
}
EOL

# Enable site and reload Nginx
sudo ln -sf "$NGINX_CONF" /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx

echo "Deployment complete! Your project is now served by Nginx at http://$DOMAIN:$PORT"
