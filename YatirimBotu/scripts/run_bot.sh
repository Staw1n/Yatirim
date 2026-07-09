#!/bin/zsh
cd /Users/tunahan/Desktop/YatirimBotu || exit 1
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
/usr/local/bin/python3 /Users/tunahan/Desktop/YatirimBotu/main.py >> /Users/tunahan/Desktop/YatirimBotu/logs/launchd.log 2>&1
