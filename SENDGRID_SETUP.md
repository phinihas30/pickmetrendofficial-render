# SendGrid Email Setup for PickMeTrend

This guide explains how to use SendGrid for sending emails in your PickMeTrend application.

## IMPORTANT: Sender Verification Required

Before your emails will send successfully, you must verify your sender identity in SendGrid:

1. Log in to your SendGrid account: https://app.sendgrid.com/
2. Go to Settings > Sender Authentication
3. Click "Verify a Single Sender"
4. Enter the following information:
   - From Name: PickMeTrend
   - From Email Address: support@pickmetrend.com
   - Reply To: support@pickmetrend.com
   - Company Name: PickMeTrend
   - Company Address: Your business address
   - City, State, Zip, Country: Your business location
5. Click "Create"
6. Check the inbox for support@pickmetrend.com
7. Click the verification link in the email from SendGrid

**Your emails will not send until you complete this verification step!**

## Current Configuration

Your application is now configured to use SendGrid for email delivery in production. This provides several advantages over Gmail:

- Higher sending limits (100 emails/day free tier, upgradable)
- Better deliverability rates
- Detailed email analytics
- Reliable delivery infrastructure

## SendGrid Configuration Details

Your SendGrid API key has been configured in `settings.py`:

```python
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.sendgrid.net'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'apikey'  # This is literally the string 'apikey'
EMAIL_HOST_PASSWORD = 'YOUR_SENDGRID_API_KEY'
```

## Testing SendGrid Integration

You can test the SendGrid integration using the provided management command:

```bash
python manage.py test_sendgrid_email --to=your-email@example.com
```

Or use the standalone test script:

```bash
python test_sendgrid.py your-email@example.com
```

## Securing Your API Key in Production

For better security in production, it's recommended to use environment variables instead of hardcoding the API key:

1. Update `settings.py`:

```python
EMAIL_HOST_PASSWORD = os.environ.get('SENDGRID_API_KEY', '')
```

2. Set the environment variable in your production environment:

```bash
# Linux/Mac
export SENDGRID_API_KEY='YOUR_SENDGRID_API_KEY'

# Windows
set SENDGRID_API_KEY=YOUR_SENDGRID_API_KEY
```

## SendGrid Dashboard Setup

To get the most out of SendGrid, complete these additional steps in your SendGrid account:

1. **Verify Your Sender Identity**:
   - Go to Settings > Sender Authentication
   - Verify your domain or at least your sender email address

2. **Set Up Domain Authentication (SPF/DKIM)**:
   - This improves deliverability and prevents emails from being marked as spam
   - Follow SendGrid's domain authentication wizard

3. **Configure Event Webhook** (optional):
   - Track email opens, clicks, and bounces
   - Go to Settings > Mail Settings > Event Webhook

## Troubleshooting SendGrid Issues

### Sender Identity Verification Error

If you see this error: "The from address does not match a verified Sender Identity":
- This means you haven't verified support@pickmetrend.com as a sender
- Follow the steps in the "IMPORTANT: Sender Verification Required" section above
- Wait for the verification email and click the link to complete verification
- This is a mandatory step and emails will not send until completed

### Authentication Errors

If you see "Authentication failed" errors:
- Verify your API key is correct
- Check if your SendGrid account is active
- Ensure your API key has the necessary permissions (at least "Mail Send" permission)

### Delivery Issues

If emails aren't being delivered:
- Check if your sender email is verified in SendGrid
- Look for any sending restrictions in your SendGrid account
- Check your SendGrid Activity Feed for specific delivery errors

### Rate Limiting

SendGrid's free tier allows 100 emails per day. If you need more:
- Upgrade to a paid plan
- Implement email batching for bulk emails
- Prioritize critical transactional emails

## Monitoring Email Activity

You can monitor your email sending activity in the SendGrid dashboard:
- Go to Activity > Email Activity
- Filter by status, recipient, or time period
- View detailed information about each email sent

## Best Practices for Production

1. **Use Templates**: Consider using SendGrid's template system for consistent emails
2. **Implement Tracking**: Add tracking parameters to monitor open and click rates
3. **Handle Bounces**: Set up webhook notifications for bounced emails
4. **Rotate API Keys**: Periodically generate new API keys for security
5. **Monitor Usage**: Keep an eye on your sending volume to avoid hitting limits

## Additional Resources

- [SendGrid Documentation](https://docs.sendgrid.com/)
- [Django Email Documentation](https://docs.djangoproject.com/en/5.0/topics/email/)
- [SendGrid SMTP API Documentation](https://docs.sendgrid.com/for-developers/sending-email/getting-started-smtp)

## Support

If you encounter any issues with SendGrid integration, you can:
- Check SendGrid's status page: https://status.sendgrid.com/
- Contact SendGrid support: https://support.sendgrid.com/
- Review your SendGrid activity logs for specific error messages
