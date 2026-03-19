"""
Example: sending the built email via SMTP.

Uses Python's built-in smtplib and email modules.
Configure SMTP settings below.

For ESP-specific sending, consider:
  - SendGrid: pip install sendgrid
  - Amazon SES: pip install boto3
  - Postmark: pip install postmarker
  - Mailgun: pip install requests (use REST API)
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

with open("dist/welcome-merged.html") as f:
    html = f.read()
with open("dist/welcome.txt") as f:
    text = f.read()

# Configure your SMTP server
SMTP_HOST = "smtp.example.com"
SMTP_PORT = 587
SMTP_USER = "your-username"
SMTP_PASS = "your-password"
FROM_ADDR = "noreply@example.com"
TO_ADDR = "alice@example.com"

msg = MIMEMultipart("alternative")
msg["Subject"] = "Welcome!"
msg["From"] = FROM_ADDR
msg["To"] = TO_ADDR
msg.attach(MIMEText(text, "plain"))
msg.attach(MIMEText(html, "html"))

# Uncomment to send:
# with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
#     server.starttls()
#     server.login(SMTP_USER, SMTP_PASS)
#     server.sendmail(FROM_ADDR, TO_ADDR, msg.as_string())
#     print("sent")

print("SMTP config not set — edit send.py with your credentials.")
print(f"HTML length: {len(html)} bytes")
print(f"Text length: {len(text)} bytes")
