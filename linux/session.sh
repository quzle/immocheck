#!/bin/sh
# Runs inside the X session started by immocheck.service: a minimal window
# manager plus the bot. The session, and so the service, ends when the bot does.
cd "$(dirname "$0")/.." || exit 1

xset s off
xset dpms 0 0 120   # turn the screen off after 2 minutes; touch it to wake it

openbox &
exec .venv/bin/python main.py
