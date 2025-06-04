import smtplib
from email.mime.text import MIMEText
import sys

def test_gmail_smtp(recipient_email=None):
    """
    Test Gmail SMTP connection directly.
    
    Args:
        recipient_email: Email address to send the test email to
    """
    if not recipient_email:
        recipient_email = input("Enter recipient email address: ")
    
    sender = 'support@pickmetrend.com'
    password = 'hqqneflnzggdbmao'  # Your app password
    
    msg = MIMEText('This is a test email from PickMeTrend.')
    msg['Subject'] = 'SMTP Test'
    msg['From'] = f'PickMeTrend <{sender}>'
    msg['To'] = recipient_email
    
    print(f"Attempting to send test email to {recipient_email}...")
    print(f"Using sender: {sender}")
    print("Using Gmail SMTP server (smtp.gmail.com:587)")
    
    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            print("1. Connecting to SMTP server...")
            server.ehlo()
            print("2. Starting TLS encryption...")
            server.starttls()
            server.ehlo()
            print("3. Attempting login...")
            server.login(sender, password)
            print("4. Sending email...")
            server.sendmail(sender, recipient_email, msg.as_string())
            print("✅ Email sent successfully!")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")
        print("\nTroubleshooting tips:")
        print("1. Check if your app password is correct")
        print("2. Verify your Gmail account doesn't have additional security restrictions")
        print("3. Try generating a new app password")
        print("4. Check if your server blocks outgoing SMTP connections")

if __name__ == "__main__":
    recipient = sys.argv[1] if len(sys.argv) > 1 else None
    test_gmail_smtp(recipient)
