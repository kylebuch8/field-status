# Bond Park Field 5 Status Monitor

Monitors the status of Bond Park Field 5 from the Cary Parks, Recreation and Cultural Resources website and notifies you when the status changes.

## Setup

1. Install Python dependencies:
```bash
pip3 install -r requirements.txt
```

2. (Optional) Set up email notifications:
```bash
./setup_email.sh
```

See `EMAIL_SETUP.md` for detailed email configuration instructions.

## Usage

### Single Check

Run a single status check:
```bash
python monitor.py
```

This will check the current status and notify you if it has changed since the last check.

### Continuous Monitoring

Run continuous monitoring with automatic checks every 15 minutes:
```bash
python run_monitor.py
```

Or specify a custom interval (in minutes):
```bash
python run_monitor.py --interval 10
```

Press Ctrl+C to stop monitoring.

### Using Cron (Scheduled Checks)

You can set up a cron job to check the status periodically. For example, to check every 15 minutes:

1. Edit your crontab:
```bash
crontab -e
```

2. Add this line (adjust the path to match your installation):
```
*/15 * * * * cd /Users/kylebuchanan/Documents/development/field-status && /usr/bin/python3 monitor.py >> monitor.log 2>&1
```

### Using Podman/Docker (Containerized)

Run the monitor in a container for isolated deployment:

**Quick Start:**
```bash
chmod +x run-podman.sh
./run-podman.sh
```

**Using Podman Compose:**
```bash
podman-compose up -d
```

**Manual Podman commands:**
```bash
# Build the image
podman build -f Containerfile -t field-status-monitor .

# Run the container
podman run -d \
  --name field-status-monitor \
  --restart unless-stopped \
  -v ./config.json:/app/config.json:ro \
  -v ./.env:/app/.env:ro \
  -v ./field_status.json:/app/field_status.json:rw \
  field-status-monitor

# View logs
podman logs -f field-status-monitor
```

**Requirements:**
- `.env` file with email credentials (see Email Notifications section)
- `config.json` with notification settings

The container runs continuously by default, checking every 15 minutes. To customize the interval, override the command:
```bash
podman run -d ... field-status-monitor python run_monitor.py --interval 10
```

### Serverless Mode (One-shot Container)

For more efficient resource usage, run the container as a one-shot job every 15 minutes:

#### macOS (launchd)

**Quick Setup:**
```bash
./setup-launchd.sh
```

This creates a LaunchAgent that:
- Spins up a container every 15 minutes
- Runs a single status check
- Automatically removes the container when done

**Useful Commands:**
```bash
# Check if running
launchctl list | grep fieldstatus

# View logs
tail -f launchd.log

# Run immediately
launchctl start com.fieldstatus.monitor

# Unload (disable)
launchctl unload ~/Library/LaunchAgents/com.fieldstatus.monitor.plist
```

#### Linux (systemd)

**Quick Setup:**
```bash
./setup-systemd-timer.sh
```

This creates a systemd user service that:
- Spins up a container every 15 minutes
- Runs a single status check
- Automatically removes the container when done

**Useful Commands:**
```bash
# Check when next run is scheduled
systemctl --user list-timers

# View logs
journalctl --user -u field-status-monitor.service -f

# Run immediately (for testing)
systemctl --user start field-status-monitor.service

# Stop the timer
systemctl --user stop field-status-monitor.timer
systemctl --user disable field-status-monitor.timer
```

**Enable persistent timers (run even when logged out):**
```bash
sudo loginctl enable-linger $USER
```

## How It Works

1. **monitor.py**: Core monitoring script that fetches the webpage, extracts Bond Park Field 5 status, and compares it with the previous status
2. **run_monitor.py**: Wrapper script for continuous monitoring at regular intervals
3. **field_status.json**: Stores the last known status (auto-generated)
4. **config.json**: Email notification settings (no passwords stored here!)

## Email Notifications

The monitor supports email notifications when the field status changes.

**Setup:**
1. Run `./setup_email.sh` for guided setup, OR
2. Manually copy `.env.example` to `.env` and fill in your credentials

**Security:** Your email credentials are stored in a `.env` file that is:
- Hidden from git (listed in `.gitignore`)
- Never committed to the repository
- Kept local to your machine

**Test:** Run `python3 test_email.py` to verify your email setup works.

See `EMAIL_SETUP.md` for detailed instructions on getting a Gmail App Password.

## Additional Notification Options

Want more notification methods? You can add:
- SMS notifications (via Twilio)
- Desktop notifications (macOS notification center)
- Slack/Discord webhooks
- Push notifications (Pushover, Pushbullet)

## Data Source

Website: https://games.townofcarync.gov/ballfields/displaystatus.php
