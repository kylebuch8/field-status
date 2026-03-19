#!/usr/bin/env python3
"""
Bond Park Field 5 Status Monitor
Monitors the status of Bond Park Field 5 and notifies when it changes.
"""

import requests
from bs4 import BeautifulSoup
import json
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class FieldStatusMonitor:
    def __init__(self, status_file='field_status.json', config_file='config.json'):
        self.url = 'https://games.townofcarync.gov/ballfields/displaystatus.php'
        self.status_file = Path(status_file)
        self.config_file = Path(config_file)
        self.field_name = 'Bond Park Field 5'
        self.config = self.load_config()

    def fetch_field_status(self):
        """Fetch the current status of Bond Park Field 5."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(self.url, headers=headers, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')

            # Find the table with field statuses
            table = soup.find('table')
            if not table:
                return None

            # Look for Bond Park Field 5
            for row in table.find_all('tr'):
                cells = row.find_all('td')
                if len(cells) >= 3:
                    park = cells[0].get_text(strip=True)
                    field = cells[1].get_text(strip=True)
                    status = cells[2].get_text(strip=True)
                    comment = cells[3].get_text(strip=True) if len(cells) > 3 else ''

                    # Check if this is Bond Park Field 5
                    if 'Bond Park' in park and 'Field 5' in field:
                        return {
                            'park': park,
                            'field': field,
                            'status': status,
                            'comment': comment,
                            'timestamp': datetime.now().isoformat()
                        }

            return None

        except Exception as e:
            print(f"Error fetching field status: {e}")
            return None

    def load_config(self):
        """Load email configuration from file and environment variables."""
        config = {}
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                config = json.load(f)

        # Override with environment variables if present (more secure)
        email_config = config.get('email', {})
        if os.environ.get('SMTP_PASSWORD'):
            email_config['smtp_password'] = os.environ.get('SMTP_PASSWORD')
        if os.environ.get('SMTP_USER'):
            email_config['smtp_user'] = os.environ.get('SMTP_USER')
        if os.environ.get('EMAIL_TO'):
            email_config['to_email'] = os.environ.get('EMAIL_TO')

        config['email'] = email_config
        return config

    def load_previous_status(self):
        """Load the previously saved status."""
        if self.status_file.exists():
            with open(self.status_file, 'r') as f:
                return json.load(f)
        return None

    def save_status(self, status):
        """Save the current status to file."""
        with open(self.status_file, 'w') as f:
            json.dump(status, f, indent=2)

    def has_status_changed(self, old_status, new_status):
        """Check if the status has changed."""
        if old_status is None:
            return True

        if new_status is None:
            return False

        # Compare the status field
        return old_status.get('status') != new_status.get('status')

    def send_email(self, old_status, new_status):
        """Send email notification about status change."""
        email_config = self.config.get('email', {})

        if not email_config.get('enabled', False):
            return

        try:
            to_email = email_config.get('to_email')
            from_email = email_config.get('from_email', to_email)

            if not to_email:
                print("Email notification enabled but no recipient configured")
                return

            # Create message
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f"Bond Park Field 5 Status Changed: {new_status.get('status')}"
            msg['From'] = from_email
            msg['To'] = to_email

            # Create email body
            old_status_text = old_status.get('status', 'Unknown') if old_status else 'None (first run)'
            old_comment_text = old_status.get('comment', '') if old_status else ''

            text_body = f"""
Bond Park Field 5 Status Change Alert

Field: {self.field_name}
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

New Status: {new_status.get('status', 'Unknown')}
{f'New Comment: {new_status.get("comment", "")}' if new_status.get('comment') else ''}

Previous Status: {old_status_text}
{f'Previous Comment: {old_comment_text}' if old_comment_text else ''}

Check the website: {self.url}
"""

            html_body = f"""
<html>
  <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <h2 style="color: #2c5282;">Bond Park Field 5 Status Change Alert</h2>

    <div style="background-color: #f7fafc; padding: 15px; border-radius: 5px; margin: 15px 0;">
      <p><strong>Field:</strong> {self.field_name}</p>
      <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>

    <div style="background-color: #edf2f7; padding: 15px; border-radius: 5px; margin: 20px 0;">
      <h3 style="color: #22543d;">New Status</h3>
      <p><strong>Status:</strong> <span style="font-size: 1.2em; color: #2c5282;">{new_status.get('status', 'Unknown')}</span></p>
      {f'<p><strong>Comment:</strong> {new_status.get("comment", "")}</p>' if new_status.get('comment') else ''}
    </div>

    <div style="margin: 20px 0;">
      <h3 style="color: #744210;">Previous Status</h3>
      <p><strong>Status:</strong> {old_status_text}</p>
      {f'<p><strong>Comment:</strong> {old_comment_text}</p>' if old_comment_text else ''}
    </div>

    <p><a href="{self.url}" style="color: #2c5282;">View Full Field Status Page</a></p>
  </body>
</html>
"""

            part1 = MIMEText(text_body, 'plain')
            part2 = MIMEText(html_body, 'html')
            msg.attach(part1)
            msg.attach(part2)

            # Send email based on provider
            smtp_server = email_config.get('smtp_server', 'smtp.gmail.com')
            smtp_port = email_config.get('smtp_port', 587)
            smtp_user = email_config.get('smtp_user')
            smtp_password = email_config.get('smtp_password')

            if not smtp_user or not smtp_password:
                print("Email notification enabled but SMTP credentials not configured")
                return

            with smtplib.SMTP(smtp_server, smtp_port) as server:
                server.starttls()
                server.login(smtp_user, smtp_password)
                server.send_message(msg)

            print(f"✉️  Email notification sent to {to_email}")

        except Exception as e:
            print(f"Error sending email: {e}")

    def notify(self, old_status, new_status):
        """Notify about status change."""
        print("\n" + "="*60)
        print("FIELD STATUS CHANGE DETECTED!")
        print("="*60)
        print(f"Field: {self.field_name}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        if old_status:
            print(f"\nPrevious Status: {old_status.get('status', 'Unknown')}")
            if old_status.get('comment'):
                print(f"Previous Comment: {old_status.get('comment')}")
        else:
            print("\nPrevious Status: None (first run)")

        print(f"\nNew Status: {new_status.get('status', 'Unknown')}")
        if new_status.get('comment'):
            print(f"New Comment: {new_status.get('comment')}")

        print("="*60 + "\n")

        # Send email notification
        self.send_email(old_status, new_status)

    def check_status(self):
        """Check the current status and compare with previous."""
        print(f"Checking status at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}...")

        current_status = self.fetch_field_status()

        if current_status is None:
            print("⚠️  Could not fetch field status")
            return

        previous_status = self.load_previous_status()

        if self.has_status_changed(previous_status, current_status):
            self.notify(previous_status, current_status)
            self.save_status(current_status)
        else:
            print(f"✓ No change - Status: {current_status.get('status')}")

        return current_status


def main():
    monitor = FieldStatusMonitor()
    monitor.check_status()


if __name__ == '__main__':
    main()
