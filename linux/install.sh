#!/bin/bash
# Set up ImmoCheck as an always-on service on Debian. Safe to run again.
# Usage: ./linux/install.sh [env file]     (default: .env.local)
set -euo pipefail

cd "$(dirname "$0")/.."
ROOT=$PWD
ENV_FILE=${1:-.env.local}

fail() { echo "Error: $*" >&2; exit 1; }

[ "$(id -u)" -ne 0 ] || fail "run this as your normal user, not as root."
command -v apt-get >/dev/null || fail "this script needs Debian or a system based on it."
command -v sudo >/dev/null || fail "sudo is missing. As root: apt install sudo && adduser $USER sudo, then log in again."
[[ $ROOT != *[[:space:]]* ]] || fail "the project path must not contain spaces: $ROOT"
[ -f "$ENV_FILE" ] || fail "$ENV_FILE not found. Copy it here first, or run: python3 setup.py --config-only"
chmod 600 "$ENV_FILE"

echo "==> Installing system packages"
sudo apt-get update
sudo apt-get install -y python3-venv xserver-xorg xinit xauth x11-xserver-utils \
    openbox dbus-user-session kbd fonts-liberation zram-tools libatomic1

echo "==> Installing Python packages and the browser"
# Recreates a virtual environment that was copied from another machine.
.venv/bin/python --version >/dev/null 2>&1 || python3 -m venv --clear .venv
.venv/bin/python -m pip install -q --upgrade pip
.venv/bin/python -m pip install -q -r requirements.txt
.venv/bin/python -m playwright install --with-deps --no-shell chromium

echo "==> Turning off sleep"
sudo systemctl mask sleep.target suspend.target hibernate.target hybrid-sleep.target
sudo mkdir -p /etc/systemd/logind.conf.d
sudo tee /etc/systemd/logind.conf.d/immocheck.conf >/dev/null <<EOF
[Login]
HandleLidSwitch=ignore
HandleLidSwitchExternalPower=ignore
EOF

echo "==> Installing the service"
sudo tee /etc/systemd/system/immocheck.service >/dev/null <<EOF
[Unit]
Description=ImmoCheck apartment bot
Wants=network-online.target
After=network-online.target systemd-user-sessions.service

[Service]
User=$USER
WorkingDirectory=$ROOT
Environment=DOTENV_FILE=$ENV_FILE
Environment=XDG_SESSION_TYPE=x11
# A login session on virtual terminal 7 lets X run without root rights.
PAMName=login
TTYPath=/dev/tty7
StandardInput=tty
StandardOutput=journal
StandardError=journal
UnsetEnvironment=TERM
UtmpIdentifier=tty7
UtmpMode=user
ExecStartPre=+/usr/bin/chvt 7
ExecStart=/usr/bin/startx $ROOT/linux/session.sh -- vt7 -keeptty
Restart=always
RestartSec=60

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl daemon-reload
sudo systemctl enable immocheck.service

echo
echo "Done. Restart the machine to start ImmoCheck:  sudo reboot"
echo "Then watch it with:                            journalctl -u immocheck -f"
