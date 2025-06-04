# SendGrid Deployment Checklist

Use this checklist to ensure your SendGrid email integration is properly set up for deployment.

## Pre-Deployment Tasks

- [ ] SendGrid account is created and active
- [ ] API key is configured in settings.py: `YOUR_SENDGRID_API_KEY`
- [ ] **CRITICAL:** Verify sender identity for support@pickmetrend.com in SendGrid dashboard
- [ ] Test SendGrid connection using the test_sendgrid.py script
- [ ] Ensure all email templates are properly formatted

## Sender Verification Process

- [ ] Log in to SendGrid: https://app.sendgrid.com/
- [ ] Go to Settings > Sender Authentication
- [ ] Click "Verify a Single Sender"
- [ ] Complete the form with PickMeTrend information
- [ ] Check support@pickmetrend.com inbox for verification email
- [ ] Click the verification link to complete the process
- [ ] Confirm sender is verified in SendGrid dashboard

## Production Environment Setup

- [ ] For better security, set up environment variable for API key:
  ```
  SENDGRID_API_KEY=YOUR_SENDGRID_API_KEY
  ```
- [ ] Update settings.py to use environment variable (if desired)
- [ ] Ensure DEBUG=False in production settings
- [ ] Update SITE_URL to your production domain

## Post-Deployment Testing

- [ ] Submit a test support ticket
- [ ] Verify notification email is received
- [ ] Place a test order
- [ ] Verify order confirmation email is received
- [ ] Check email formatting and branding

## SendGrid Dashboard Setup

- [ ] Set up domain authentication (optional but recommended)
- [ ] Configure event tracking (optional)
- [ ] Set up IP access restrictions (optional security measure)
- [ ] Create email templates in SendGrid (optional)

## Common Deployment Issues

- [ ] **Sender not verified**: Emails will fail until sender verification is complete
- [ ] **API key issues**: Ensure the API key has "Mail Send" permissions
- [ ] **Environment variables**: Check that environment variables are correctly set
- [ ] **Firewall issues**: Ensure outbound connections to smtp.sendgrid.net:587 are allowed

## Long-Term Maintenance

- [ ] Monitor email sending limits (100/day on free tier)
- [ ] Check SendGrid dashboard for bounces and spam reports
- [ ] Rotate API key periodically for security
- [ ] Keep SendGrid account in good standing

## Support Resources

- SendGrid Documentation: https://docs.sendgrid.com/
- SendGrid Support: https://support.sendgrid.com/
- SendGrid Status Page: https://status.sendgrid.com/
