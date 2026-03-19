#!/bin/bash
# Setup script for systemd user timer

set -e

echo "Setting up serverless monitoring with systemd timer..."
echo ""

# Check if image exists
if ! podman images | grep -q field-status-monitor; then
    echo "Building container image..."
    podman build -f Containerfile -t field-status-monitor .
    echo ""
fi

# Create systemd user directory if it doesn't exist
SYSTEMD_USER_DIR="${HOME}/.config/systemd/user"
mkdir -p "$SYSTEMD_USER_DIR"

# Get the absolute path to the current directory
CURRENT_DIR="$(pwd)"

# Copy and update service file with absolute paths
echo "Installing systemd service and timer..."
sed "s|%h/Documents/development/field-status|${CURRENT_DIR}|g" field-status-monitor.service > "${SYSTEMD_USER_DIR}/field-status-monitor.service"
cp field-status-monitor.timer "${SYSTEMD_USER_DIR}/field-status-monitor.timer"

# Reload systemd
systemctl --user daemon-reload

# Enable and start the timer
systemctl --user enable field-status-monitor.timer
systemctl --user start field-status-monitor.timer

echo ""
echo "✓ Systemd timer installed and started!"
echo ""
echo "The monitor will now run every 15 minutes automatically."
echo ""
echo "Useful commands:"
echo "  Check timer status:    systemctl --user status field-status-monitor.timer"
echo "  List all timers:       systemctl --user list-timers"
echo "  View service logs:     journalctl --user -u field-status-monitor.service -f"
echo "  Run immediately:       systemctl --user start field-status-monitor.service"
echo "  Stop timer:            systemctl --user stop field-status-monitor.timer"
echo "  Disable timer:         systemctl --user disable field-status-monitor.timer"
echo ""
echo "Note: To ensure the timer runs even when you're not logged in:"
echo "  sudo loginctl enable-linger $(whoami)"
