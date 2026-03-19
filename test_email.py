#!/usr/bin/env python3
"""
Test email notification setup
"""

import os
from monitor import FieldStatusMonitor


def test_email():
    """Send a test email notification."""
    print("Testing email notification setup...\n")

    monitor = FieldStatusMonitor()

    # Check if email is configured
    email_config = monitor.config.get('email', {})

    if not email_config.get('enabled', False):
        print("❌ Email notifications are disabled in config.json")
        print("   Set 'enabled': true to enable email notifications")
        return

    if not email_config.get('to_email'):
        print("❌ No recipient email configured in config.json")
        return

    # Check environment variables
    smtp_user = email_config.get('smtp_user') or os.environ.get('SMTP_USER')
    smtp_password = email_config.get('smtp_password') or os.environ.get('SMTP_PASSWORD')

    if not smtp_user:
        print("❌ SMTP_USER not found")
        print("   Set environment variable: export SMTP_USER=\"your-email@gmail.com\"")
        print("   See EMAIL_SETUP.md for complete instructions")
        return

    if not smtp_password:
        print("❌ SMTP_PASSWORD not found")
        print("   Set environment variable: export SMTP_PASSWORD=\"your-app-password\"")
        print("   See EMAIL_SETUP.md for complete instructions")
        return

    print(f"✓ Configuration found:")
    print(f"  Recipient: {email_config.get('to_email')}")
    print(f"  SMTP Server: {email_config.get('smtp_server')}")
    print(f"  SMTP User: {smtp_user}")
    print(f"  Password: {'*' * len(smtp_password)} (from environment)")
    print(f"\nSending test email...\n")

    # Create test status data
    old_status = {
        'status': 'Closed',
        'comment': 'All scheduled activities have been canceled.',
        'timestamp': '2024-01-01T12:00:00'
    }

    new_status = {
        'status': 'Open',
        'comment': 'Fields are open for play.',
        'timestamp': '2024-01-01T14:00:00'
    }

    # Send test email
    try:
        monitor.send_email(old_status, new_status)
        print("\n✅ Test email sent successfully!")
        print(f"   Check your inbox at {email_config.get('to_email')}")
        print("\n   If you don't see the email:")
        print("   1. Check your spam/junk folder")
        print("   2. Verify your App Password is correct")
        print("   3. Make sure 2-Factor Authentication is enabled")
        print("\n   Your credentials are stored securely in environment variables,")
        print("   not in files that could be committed to git.")
    except Exception as e:
        print(f"\n❌ Failed to send test email: {e}")
        print("\n   Common issues:")
        print("   - Incorrect App Password (must be Gmail App Password, not regular password)")
        print("   - 2-Factor Authentication not enabled on Google account")
        print("   - Environment variables not set correctly")
        print("\n   See EMAIL_SETUP.md for setup instructions")


if __name__ == '__main__':
    test_email()
