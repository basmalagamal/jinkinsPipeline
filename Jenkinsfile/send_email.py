
import smtplib
import os
from email.message import EmailMessage

sender = os.environ["GMAIL_USER"]
password = os.environ["GMAIL_APP_PASSWORD"]
receiver = os.environ["EMAIL_RECEIVER"]

msg = EmailMessage()
msg["Subject"] = "Jenkins Pipeline Failed!"
msg["From"] = sender
msg["To"] = receiver

msg.set_content("""
Hello,

Your Jenkins Pipeline has failed or was aborted.

Please check the Jenkins Console Output.

Regards,
Jenkins
""")

with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
    server.login(sender, password)
    server.send_message(msg)

print("Email sent successfully!")
