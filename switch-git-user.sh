#!/bin/bash

# Check if user arguments are passed
if [ $# -ne 2 ]; then
  echo "Usage: $0 <user_name> <user_email>"
  exit 1
fi

# Set the git user name and email
git config user.name "$1"
git config user.email "$2"

echo "Git user switched to $1 ($2)"

#chmod +x switch-git-user.sh
