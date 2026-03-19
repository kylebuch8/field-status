# Email Notification Setup Guide

Email credentials are stored securely in a `.env` file that is never committed to git.

## Quick Setup (Recommended)

Run the setup script:
```bash
chmod +x setup_email.sh
./setup_email.sh
```

This will guide you through creating your `.env` file and test your email configuration.

## Manual Setup

### Step 1: Enable 2-Factor Authentication

1. Go to your Google Account: https://myaccount.google.com/
2. Click on "Security" in the left sidebar
3. Under "How you sign in to Google", enable "2-Step Verification" if not already enabled

### Step 2: Create a Gmail App Password

1. Go to https://myaccount.google.com/apppasswords
2. You may need to sign in again
3. In the "Select app" dropdown, choose "Mail"
4. In the "Select device" dropdown, choose "Other (Custom name)"
5. Enter a name like "Field Status Monitor"
6. Click "Generate"
7. Google will display a 16-character password (e.g., "abcd efgh ijkl mnop")
8. Copy this password **without spaces** (e.g., `abcdefghijklmnop`)

### Step 3: Create .env File

Copy the example file and edit it:
```bash
cp .env.example .env
```

Then edit `.env` with your credentials:
```bash
# Email Configuration
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=abcdefghijklmnop
EMAIL_TO=your-email@gmail.com
```

Replace `abcdefghijklmnop` with your actual app password from Step 2.

### Step 4: Test the Setup

Run a test to verify email notifications work:
```bash
python3 test_email.py
```

## How It Works

- **.env**: Contains your credentials (never committed to git, listed in .gitignore)
- **config.json**: Contains non-sensitive settings (SMTP server, port)
- **monitor.py**: Loads credentials from .env automatically using python-dotenv

## Security Benefits

✅ Credentials stored in a single, hidden file
✅ .env is in .gitignore, so it won't be committed
✅ Easy to manage and update
✅ Standard practice for Python projects
✅ Can have different credentials per machine

## Alternative Email Providers

### Using Outlook/Hotmail

Edit your `.env`:
```bash
SMTP_USER=your-email@outlook.com
SMTP_PASSWORD=your-password
EMAIL_TO=your-email@gmail.com
```

And update `config.json`:
```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp-mail.outlook.com",
    "smtp_port": 587,
    "from_email": "your-email@outlook.com",
    "to_email": "your-email@gmail.com"
  }
}
```

### Using Yahoo Mail

Yahoo also requires an app password: https://login.yahoo.com/account/security

Edit your `.env`:
```bash
SMTP_USER=your-email@yahoo.com
SMTP_PASSWORD=your-yahoo-app-password
EMAIL_TO=your-email@gmail.com
```

And update `config.json`:
```json
{
  "email": {
    "enabled": true,
    "smtp_server": "smtp.mail.yahoo.com",
    "smtp_port": 587,
    "from_email": "your-email@yahoo.com",
    "to_email": "your-email@gmail.com"
  }
}
```

## Disabling Email Notifications

To temporarily disable without removing your `.env` file:

Edit `config.json`:
```json
{
  "email": {
    "enabled": false,
    ...
  }
}
```

## Troubleshooting

**"Authentication failed"**: Check that you're using an App Password, not your regular Gmail password

**"SMTP connection failed"**: Verify the SMTP server and port in config.json

**No email received**: Check spam/junk folder

**.env file not found**: Make sure you copied `.env.example` to `.env` and filled in your credentials

**"python-dotenv not found"**: Run `pip3 install -r requirements.txt`

## What NOT to Do

❌ Don't commit `.env` to git
❌ Don't share your `.env` file
❌ Don't use your regular Gmail password (use App Password)
❌ Don't include spaces in the app password

## Rotating Credentials

To change your password:
1. Generate a new App Password in Google
2. Update the `SMTP_PASSWORD` in your `.env` file
3. Test with `python3 test_email.py`
