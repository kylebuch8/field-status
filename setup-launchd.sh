#!/bin/bash
# Setup script for macOS launchd

set -e

echo "Setting up serverless monitoring with launchd (macOS)..."
echo ""

# Find podman location
PODMAN_PATH=$(which podman)
if [ -z "$PODMAN_PATH" ]; then
    echo "❌ Error: podman not found in PATH"
    echo "   Please install podman first: brew install podman"
    exit 1
fi

echo "Found podman at: $PODMAN_PATH"

# Check if image exists
if ! podman images | grep -q field-status-monitor; then
    echo "Building container image..."
    podman build -f Containerfile -t field-status-monitor .
    echo ""
fi

# Get the absolute path to the current directory
CURRENT_DIR="$(pwd)"

# Create a temporary plist with correct paths
TEMP_PLIST=$(mktemp)
sed "s|/opt/homebrew/bin/podman|${PODMAN_PATH}|g" com.fieldstatus.monitor.plist | \
sed "s|/Users/kylebuchanan/Documents/development/field-status|${CURRENT_DIR}|g" > "$TEMP_PLIST"

# Install to user's LaunchAgents directory
LAUNCHAGENTS_DIR="${HOME}/Library/LaunchAgents"
PLIST_FILE="${LAUNCHAGENTS_DIR}/com.fieldstatus.monitor.plist"

mkdir -p "$LAUNCHAGENTS_DIR"

# Unload if already loaded
launchctl unload "$PLIST_FILE" 2>/dev/null || true

# Copy the plist
cp "$TEMP_PLIST" "$PLIST_FILE"
rm "$TEMP_PLIST"

# Load the agent
launchctl load "$PLIST_FILE"

echo ""
echo "✓ LaunchAgent installed and started!"
echo ""
echo "The monitor will now run every 15 minutes (900 seconds) automatically."
echo ""
echo "Useful commands:"
echo "  Check if running:      launchctl list | grep fieldstatus"
echo "  View stdout logs:      tail -f ${CURRENT_DIR}/launchd.log"
echo "  View error logs:       tail -f ${CURRENT_DIR}/launchd.error.log"
echo "  Run immediately:       launchctl start com.fieldstatus.monitor"
echo "  Stop:                  launchctl stop com.fieldstatus.monitor"
echo "  Unload (disable):      launchctl unload ${PLIST_FILE}"
echo "  Reload (after edits):  launchctl unload ${PLIST_FILE} && launchctl load ${PLIST_FILE}"
echo ""
