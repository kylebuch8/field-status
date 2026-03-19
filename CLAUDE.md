# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Bond Park Field 5 Status Monitor - A Python application that scrapes the Cary Parks website to monitor field status and sends email notifications when the status changes.

**Data Source**: https://games.townofcarync.gov/ballfields/displaystatus.php

## Commands

### Running the Monitor

```bash
# Single status check
python3 monitor.py

# Continuous monitoring (default: every 15 minutes)
python3 run_monitor.py

# Continuous monitoring with custom interval
python3 run_monitor.py --interval 10
```

### Setup and Testing

```bash
# Install dependencies
pip3 install -r requirements.txt

# Set up email notifications (interactive)
./setup_email.sh

# Test email configuration
python3 test_email.py
```

### Container Commands (Podman)

```bash
# Build container image
podman build -f Containerfile -t field-status-monitor .

# Run with helper script
./run-podman.sh

# Run with podman-compose
podman-compose up -d

# Manual run with volumes
podman run -d --name field-status-monitor \
  -v ./config.json:/app/config.json:ro \
  -v ./.env:/app/.env:ro \
  -v ./field_status.json:/app/field_status.json:rw \
  field-status-monitor

# View container logs
podman logs -f field-status-monitor

# Custom check interval
podman run -d ... field-status-monitor python run_monitor.py --interval 10
```

### Serverless Mode - macOS (launchd)

```bash
# Setup launchd LaunchAgent (runs every 15 minutes)
./setup-launchd.sh

# Check if running
launchctl list | grep fieldstatus

# View logs
tail -f launchd.log
tail -f launchd.error.log

# Trigger immediate run
launchctl start com.fieldstatus.monitor

# Unload (disable)
launchctl unload ~/Library/LaunchAgents/com.fieldstatus.monitor.plist
```

### Serverless Mode - Linux (systemd)

```bash
# Setup one-shot systemd timer (runs every 15 minutes)
./setup-systemd-timer.sh

# Check timer status and next run time
systemctl --user list-timers

# View service logs
journalctl --user -u field-status-monitor.service -f

# Trigger immediate run
systemctl --user start field-status-monitor.service

# Stop timer
systemctl --user stop field-status-monitor.timer
systemctl --user disable field-status-monitor.timer

# Enable persistent timers (run when logged out)
sudo loginctl enable-linger $USER
```

### Dependencies

- `requests` - HTTP requests to fetch the field status page
- `beautifulsoup4` - HTML parsing to extract field status from table
- `python-dotenv` - Load email credentials from .env file

## Architecture

### Core Components

**FieldStatusMonitor class** (`monitor.py`) - Main monitoring logic:
- `fetch_field_status()` - Scrapes the webpage, parses HTML table with BeautifulSoup to find Bond Park Field 5
- `check_status()` - Compares current status with previous, triggers notifications on change
- `send_email()` - Sends HTML/text email notifications via SMTP
- `load_config()` - Merges config.json with .env environment variables (env takes precedence)

**Continuous monitoring** (`run_monitor.py`) - Wrapper that runs check_status() on an interval using time.sleep()

### Configuration System

Split between two files for security:

- **config.json** - Non-sensitive settings (SMTP server, ports, recipient email, enabled flag)
- **.env** - Credentials (SMTP_USER, SMTP_PASSWORD, EMAIL_TO) - Never committed to git
- Environment variables in .env override config.json values

### State Management

- **field_status.json** - Auto-generated file storing the last known status
- Status includes: park name, field name, status, comment, timestamp
- Status change detected by comparing `status` field only

### Web Scraping Logic

The monitor parses an HTML table structure:
1. Finds the `<table>` element
2. Iterates through `<tr>` rows
3. Extracts 4 `<td>` cells: park, field, status, comment
4. Matches rows where park contains "Bond Park" and field contains "Field 5"

User-Agent header set to avoid bot detection.

## Email Notifications

Uses Gmail App Passwords (16-character tokens, not regular passwords):
- Get from: https://myaccount.google.com/apppasswords
- Requires 2-Factor Authentication enabled
- Sends both plain text and HTML formatted emails
- SMTP connection via TLS on port 587

Can be disabled by setting `"enabled": false` in config.json without removing credentials.

## Container Deployment

**Containerfile** - Podman/Docker build instructions:
- Based on `python:3.12-slim` for minimal footprint
- Runs as non-root user (UID 1000)
- Default CMD runs continuous monitoring every 15 minutes

**Volume Mounts Required:**
- `config.json` - Read-only, email configuration
- `.env` - Read-only, credentials (SMTP_USER, SMTP_PASSWORD, EMAIL_TO)
- `field_status.json` - Read-write, persistent state across container restarts

**compose.yaml** - Podman Compose/Docker Compose configuration with restart policy and volume mappings

### Serverless Deployment

More efficient than continuous container - spins up only when needed:

#### macOS (launchd)

**com.fieldstatus.monitor.plist** - LaunchAgent configuration:
- StartInterval: 900 seconds (15 minutes)
- RunAtLoad: true (runs immediately when loaded)
- Runs `podman run --rm` with single check mode
- Volume mounts same as continuous mode
- Logs to `launchd.log` and `launchd.error.log`

**setup-launchd.sh** - Installation script:
- Detects podman location automatically
- Builds image if not present
- Installs plist to `~/Library/LaunchAgents/`
- Replaces paths with absolute paths for current directory
- Loads the LaunchAgent automatically

#### Linux (systemd)

**field-status-monitor.service** - Systemd service unit:
- Type: oneshot (runs once then exits)
- Runs `python monitor.py` (single check, not continuous)
- Uses `--rm` flag to auto-remove container after completion
- Volume mounts same as continuous mode

**field-status-monitor.timer** - Systemd timer unit:
- OnBootSec: 15min (first run after boot)
- OnUnitActiveSec: 15min (interval between runs)
- Persistent: true (catches up missed runs after system downtime)

**setup-systemd-timer.sh** - Installation script:
- Builds image if not present
- Installs service/timer to `~/.config/systemd/user/`
- Replaces `%h` placeholders with absolute paths
- Enables and starts the timer
- Logs written to systemd journal (view with `journalctl --user -u field-status-monitor.service`)
