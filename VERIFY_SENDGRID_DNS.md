# Verify Your SendGrid DNS Records

We've checked your SendGrid account and found that you've set up domain authentication for **pickmetrend.com**, but the DNS records are not yet validated. Here's how to verify and fix the DNS records in your GoDaddy account.

## Current Status

- Domain: pickmetrend.com
- Verification Status: Not verified
- DNS Records Status: All records showing as Invalid

## Required DNS Records

SendGrid requires three types of DNS records for domain authentication:

1. **CNAME Record** (mail_cname): For tracking links and click handling
2. **DKIM Records** (dkim1 and dkim2): For email authentication and improved deliverability

## Step 1: Verify DNS Records in GoDaddy

1. Log in to your GoDaddy account
2. Go to your domain management page
3. Find pickmetrend.com and click "Manage DNS"
4. Look for the following records:

### CNAME Record
- **Name/Host**: Should be something like `em123.pickmetrend.com` or `mail.pickmetrend.com`
- **Value/Points to**: Should be `u123.wl.sendgrid.net` (numbers will vary)
- **TTL**: 1 hour (or default)

### DKIM Records (2 records)
- **Name/Host**: Should be something like `s1._domainkey.pickmetrend.com`
- **Value/Points to**: Should be a long string ending with `.dkim.sendgrid.net`
- **TTL**: 1 hour (or default)

- **Name/Host**: Should be something like `s2._domainkey.pickmetrend.com`
- **Value/Points to**: Should be a long string ending with `.dkim.sendgrid.net`
- **TTL**: 1 hour (or default)

## Step 2: Common DNS Setup Issues

If your records are showing as invalid, check for these common issues:

1. **Incorrect Record Type**: Make sure you're using CNAME records, not TXT records
2. **Missing Periods**: Some DNS systems require a trailing period (.) at the end of values
3. **Subdomain Format**: Make sure the subdomain format is exactly as specified by SendGrid
4. **Copy/Paste Errors**: Ensure there are no extra spaces or characters in the values

## Step 3: Get the Exact DNS Values from SendGrid

To get the exact DNS values you need to add:

1. Log in to your SendGrid account: https://app.sendgrid.com/
2. Go to Settings > Sender Authentication
3. Click on "Domain Authentication"
4. Find pickmetrend.com and click "View DNS Records"
5. Copy the exact values shown for each record

## Step 4: Update DNS Records in GoDaddy

1. If records already exist but are incorrect:
   - Select each record and click "Edit"
   - Update the values to match exactly what SendGrid shows
   - Save changes

2. If records don't exist:
   - Click "Add" to create new records
   - Select "CNAME" as the record type
   - Enter the Name/Host and Value exactly as shown in SendGrid
   - Save changes

## Step 5: Wait for DNS Propagation

DNS changes can take 24-48 hours to fully propagate. After updating the records:

1. Wait at least a few hours
2. Run our check script again to see if the status has updated:
   ```bash
   python check_sendgrid_domain.py
   ```

## Step 6: Force DNS Validation in SendGrid

If it's been several hours and the records still show as invalid:

1. Log in to your SendGrid account
2. Go to Settings > Sender Authentication
3. Find pickmetrend.com in the list
4. Click on the three dots menu (⋮) next to the domain
5. Select "Validate DNS"
6. SendGrid will check your DNS records again

## Alternative: Use Single Sender Verification

If domain authentication continues to be problematic, you can try single sender verification instead:

1. Log in to your SendGrid account
2. Go to Settings > Sender Authentication
3. Click on "Verify a Single Sender"
4. Enter your information for support@pickmetrend.com
5. Complete the email verification process

## Need Help?

If you're still having trouble with the DNS verification:

1. Contact GoDaddy support for help with adding the correct DNS records
2. Contact SendGrid support for help with domain authentication
3. Share the exact DNS records from SendGrid with your GoDaddy support team

Remember, once the DNS records are properly validated, you'll be able to send emails through SendGrid without issues.
