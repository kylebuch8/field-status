#!/bin/bash
# Script to set up email credentials securely using .env file

echo "Email Notification Setup"
echo "========================"
echo ""
echo "This script will help you configure email notifications securely."
echo "Your credentials will be stored in a .env file (not tracked by git)."
echo ""

# Check if .env already exists
if [ -f .env ]; then
    echo "⚠️  .env file already exists!"
    read -p "Do you want to overwrite it? (y/n): " OVERWRITE
    if [[ "$OVERWRITE" != "y" && "$OVERWRITE" != "Y" ]]; then
        echo "Setup cancelled."
        exit 0
    fi
fi

# Get Gmail address
read -p "Enter your Gmail address (e.g., your-email@gmail.com): " GMAIL_ADDRESS

# Get App Password
echo ""
echo "Enter your Gmail App Password (16 characters, no spaces)."
echo "If you don't have one, see EMAIL_SETUP.md for instructions."
echo ""
read -s -p "Gmail App Password: " APP_PASSWORD
echo ""

# Create .env file
cat > .env << EOF
# Email Configuration
# This file contains sensitive credentials - never commit it to git!

# Your Gmail address
SMTP_USER=$GMAIL_ADDRESS

# Your Gmail App Password (16 characters, no spaces)
SMTP_PASSWORD=$APP_PASSWORD

# Email address to receive notifications
EMAIL_TO=$GMAIL_ADDRESS
EOF

echo ""
echo "✅ .env file created successfully!"
echo ""
echo "Your credentials are stored in .env (hidden from git)"
echo ""

# Test the setup
read -p "Would you like to test the email setup now? (y/n): " TEST_CHOICE

if [[ "$TEST_CHOICE" == "y" || "$TEST_CHOICE" == "Y" ]]; then
    echo ""
    echo "Installing python-dotenv if needed..."
    python3 -m pip install python-dotenv -q
    echo "Running email test..."
    python3 test_email.py
fi
