# Email Deployment Checklist

Use this checklist to ensure your email functionality is properly set up before and after deployment.

## Pre-Deployment Checklist

- [ ] Gmail app password is created and noted: `hqqneflnzggdbmao`
- [ ] Email settings in `settings.py` are configured to use environment variables
- [ ] Test SMTP connection using the `test_smtp.py` script
- [ ] Email templates are properly formatted and contain correct links
- [ ] Customer communication app is included in `INSTALLED_APPS`
- [ ] Migrations for customer communication app are applied

## Deployment Environment Setup

- [ ] Set the `EMAIL_PASSWORD` environment variable on your production server
- [ ] Configure your production server to use `DEBUG=False`
- [ ] Ensure your production `SITE_URL` is set correctly in settings
- [ ] Set up proper error logging to catch any email-related errors

## Post-Deployment Testing

- [ ] Submit a test support ticket and verify notification email is received
- [ ] Place a test order and verify order confirmation email is received
- [ ] Check email formatting and links in received emails
- [ ] Verify that email sender appears as "PickMeTrend <support@pickmetrend.com>"

## Common Deployment Issues

### Email Not Sending

- [ ] Check server logs for SMTP errors
- [ ] Verify environment variables are correctly set
- [ ] Test SMTP connection directly from the server
- [ ] Check if server firewall allows outgoing connections on port 587

### Authentication Failures

- [ ] Regenerate app password if necessary
- [ ] Check for any Gmail security alerts
- [ ] Verify the correct email address is being used for authentication
- [ ] Try using an alternative email provider like SendGrid

### Email Content Issues

- [ ] Check template rendering in the Django admin
- [ ] Verify context variables are being passed correctly
- [ ] Test email templates with sample data
- [ ] Check for any missing static files (images, etc.)

## Long-Term Email Management

- [ ] Set up email monitoring to track delivery rates
- [ ] Create a process for updating email templates
- [ ] Plan for scaling email sending as your business grows
- [ ] Consider implementing email analytics

## Alternative Solutions

If Gmail SMTP continues to cause issues:

- [ ] Set up SendGrid (recommended for production)
- [ ] Configure Mailgun as an alternative
- [ ] Consider using Amazon SES for high-volume sending

## Support Resources

- Gmail SMTP Documentation: https://support.google.com/mail/answer/7126229
- Django Email Documentation: https://docs.djangoproject.com/en/5.0/topics/email/
- SendGrid Django Integration: https://sendgrid.com/docs/for-developers/sending-email/django/
