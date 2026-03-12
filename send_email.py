#!/usr/bin/env python3
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import argparse
import socket

def get_server_info():
    """Display server connection information"""
    hostname = socket.gethostname()
    ip_address = socket.gethostbyname(hostname)
    print(f"Server Hostname: {hostname}")
    print(f"Server IP: {ip_address}")
    print(f"Using SMTP server: localhost:25 (Postfix)")

def send_email_via_localhost(from_addr, to_addr, subject, body, use_tls=False):
    """
    Send email using local Postfix server
    
    Parameters:
    - from_addr: Sender email (should match your domain)
    - to_addr: Recipient email
    - subject: Email subject
    - body: Email body
    - use_tls: Use TLS on port 587 instead of port 25
    """
    
    # Create message
    msg = MIMEMultipart()
    msg['From'] = from_addr
    msg['To'] = to_addr
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        if use_tls:
            # Use port 587 with TLS (for external clients)
            server = smtplib.SMTP('localhost', 587)
            server.starttls()
        else:
            # Use port 25 (standard SMTP)
            server = smtplib.SMTP('localhost', 25)
        
        # No authentication needed when sending from localhost
        server.sendmail(from_addr, [to_addr], msg.as_string())
        server.quit()
        
        print(f"\n✓ Email sent successfully!")
        print(f"  From: {from_addr}")
        print(f"  To: {to_addr}")
        print(f"  Subject: {subject}")
        print(f"  Body: {body[:50]}...")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Failed to send email: {e}")
        return False

def send_email_external_smtp(smtp_server, smtp_port, username, password, 
                            from_addr, to_addr, subject, body):
    """
    Send email using external SMTP server (e.g., for testing your server's outbound mail)
    """
    msg = MIMEMultipart()
    msg['From'] = from_addr
    msg['To'] = to_addr
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
            server.login(username, password)
            server.sendmail(from_addr, [to_addr], msg.as_string())
        
        print(f"\n✓ Email sent via external SMTP!")
        return True
        
    except Exception as e:
        print(f"\n✗ Failed: {e}")
        return False

def test_email_delivery():
    """Test if emails can be sent from your domain"""
    print("Testing email delivery configuration...")
    
    # Test 1: Send to yourself
    print("\n1. Sending email to yourself...")
    send_email_via_localhost(
        from_addr="test@yourdomain.com",
        to_addr="yourpersonal@gmail.com",  # Change this
        subject="Test from yourdomain.com",
        body="This is a test email sent from your VPS mail server."
    )
    
    # Test 2: Send to external address
    print("\n2. Sending email to external address...")
    send_email_via_localhost(
        from_addr="admin@yourdomain.com",
        to_addr="someexternal@example.com",  # Change this
        subject="SPF/DKIM Test Email",
        body="This email is testing SPF and DKIM configuration for yourdomain.com"
    )

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Send email from your VPS mail server')
    parser.add_argument('--from', dest='from_addr', help='Sender email address')
    parser.add_argument('--to', dest='to_addr', help='Recipient email address')
    parser.add_argument('--subject', default='Test Email', help='Email subject')
    parser.add_argument('--body', default='This is a test email.', help='Email body')
    parser.add_argument('--test', action='store_true', help='Run delivery tests')
    parser.add_argument('--tls', action='store_true', help='Use TLS (port 587)')
    
    args = parser.parse_args()
    
    get_server_info()
    
    if args.test:
        test_email_delivery()
    elif args.from_addr and args.to_addr:
        send_email_via_localhost(
            from_addr=args.from_addr,
            to_addr=args.to_addr,
            subject=args.subject,
            body=args.body,
            use_tls=args.tls
        )
    else:
        print("\nUsage examples:")
        print("  python3 send_email.py --test")
        print("  python3 send_email.py --from sender@yourdomain.com --to recipient@gmail.com --subject 'Test' --body 'Message'")
        print("  python3 send_email.py --from admin@yourdomain.com --to victim@company.com --subject 'SPF Test' --body 'Testing SPF misconfiguration' --tls")
