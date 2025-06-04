# Production Email Setup Guide for PickMeTrend

This guide provides detailed instructions for setting up email functionality in your production environment.

## Email Configuration Overview

The application is configured to use:
- Development: Console backend (prints emails to console)
- Production: Gmail SMTP with your support@pickmetrend.com account

## Step 1: Gmail App Password Setup

You've already created an app password: `hqqneflnzggdbmao`

If you need to create a new app password:
1. Go to https://myaccount.google.com/security
2. Under "Signing in to Google," select "2-Step Verification"
3. Scroll down and select "App passwords"
4. Generate a new app password for "Mail" and "Other/Custom"

## Step 2: Setting Up Environment Variables in Production

### Option 1: Direct Server Environment Variables

If you're deploying to a VPS or dedicated server:

```bash
# Add to your deployment script or server startup
export EMAIL_PASSWORD=hqqneflnzggdbmao
```

### Option 2: Using a .env File with python-decouple

1. Install python-decouple:
```bash
pip install python-decouple
```

2. Create a `.env` file in your project root:
```
EMAIL_PASSWORD=hqqneflnzggdbmao
```

3. Update settings.py to use decouple:
```python
from decouple import config

# Email settings
EMAIL_HOST_PASSWORD = config('EMAIL_PASSWORD', default='')
```

### Option 3: Platform-Specific Configuration

#### Heroku
```bash
heroku config:set EMAIL_PASSWORD=hqqneflnzggdbmao
```

#### PythonAnywhere
Add to the WSGI configuration file:
```python
import os
os.environ['EMAIL_PASSWORD'] = 'hqqneflnzggdbmao'
```

#### Docker
In your docker-compose.yml:
```yaml
environment:
  - EMAIL_PASSWORD=hqqneflnzggdbmao
```

## Step 3: Verifying Email Setup in Production

After deployment, verify your email setup:

1. Submit a test support ticket
2. Check if you receive the notification email at support@pickmetrend.com
3. Check if the customer receives a confirmation email

## Step 4: Troubleshooting Gmail SMTP Issues

If you encounter authentication issues:

### Check Gmail Account Settings

1. Make sure "Less secure app access" is turned ON if you're not using an app password
2. If using 2FA, verify the app password is correct
3. Check if your Google account has any security alerts

### Test Gmail SMTP Directly

You can test your Gmail SMTP connection directly using Python:

```python
import smtplib
from email.mime.text import MIMEText

def test_gmail_smtp():
    sender = 'support@pickmetrend.com'
    recipient = 'your-test-email@example.com'
    password = 'hqqneflnzggdbmao'  # Your app password
    
    msg = MIMEText('This is a test email from PickMeTrend.')
    msg['Subject'] = 'SMTP Test'
    msg['From'] = sender
    msg['To'] = recipient
    
    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(sender, password)
            server.sendmail(sender, recipient, msg.as_string())
            print("Email sent successfully!")
    except Exception as e:
        print(f"Failed to send email: {e}")

if __name__ == "__main__":
    test_gmail_smtp()
```

Save this as `test_smtp.py` and run it to test your SMTP connection.

### Common Error Messages

1. **"Username and Password not accepted"**
   - Verify your app password is correct
   - Try generating a new app password
   - Check if your account has any security restrictions

2. **"SMTP connection failed"**
   - Check if your server blocks outgoing SMTP connections
   - Try using port 465 with SSL instead of port 587 with TLS

3. **"Daily sending limit exceeded"**
   - Gmail limits regular accounts to 500 emails per day
   - Consider upgrading to Google Workspace for higher limits

## Step 5: Alternative Email Providers

If Gmail continues to cause issues, consider these alternatives:

### SendGrid (Recommended)

1. Sign up for a free SendGrid account
2. Create an API key
3. Update settings.py:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.sendgrid.net'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'apikey'  # This is literally the string 'apikey'
EMAIL_HOST_PASSWORD = os.environ.get('SENDGRID_API_KEY', '')
DEFAULT_FROM_EMAIL = 'PickMeTrend <support@pickmetrend.com>'
```

### Mailgun

1. Sign up for Mailgun
2. Verify your domain
3. Update settings.py:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.mailgun.org'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'postmaster@yourdomain.com'  # From Mailgun dashboard
EMAIL_HOST_PASSWORD = os.environ.get('MAILGUN_PASSWORD', '')
DEFAULT_FROM_EMAIL = 'PickMeTrend <support@pickmetrend.com>'
```

## Security Considerations

1. **Never hardcode passwords** in your settings.py file
2. Use environment variables or a secure configuration system
3. Regularly rotate your app passwords
4. Monitor your email sending patterns for unusual activity

## Email Templates

All email templates are stored in:
- `customer_communication/templates/customer_communication/emails/`

You can customize these templates to match your brand's style.

## Conclusion

With this setup, your PickMeTrend application will be able to send:
- Order confirmation emails
- Support ticket notifications
- Customer feedback requests

If you encounter any issues during deployment, check the Django logs for detailed error messages.
