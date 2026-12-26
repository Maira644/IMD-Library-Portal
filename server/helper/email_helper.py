import json
import os
import smtplib
import urllib.error
import urllib.request

from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()

EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

# When BREVO_API_KEY is set, emails are sent over HTTPS (works on Render's
# free plan). Otherwise the original Gmail SMTP method is used (works locally).
BREVO_API_KEY = os.getenv("BREVO_API_KEY")
SENDER_NAME = os.getenv("EMAIL_SENDER_NAME", "Library Portal")


def _send_email(recipient_email, subject, body):
    if BREVO_API_KEY:
        payload = json.dumps({
            "sender": {"name": SENDER_NAME, "email": EMAIL_ADDRESS},
            "to": [{"email": recipient_email}],
            "subject": subject,
            "textContent": body,
        }).encode("utf-8")

        request = urllib.request.Request(
            "https://api.brevo.com/v3/smtp/email",
            data=payload,
            headers={
                "api-key": BREVO_API_KEY,
                "content-type": "application/json",
                "accept": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=20):
                return
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"Brevo email failed ({e.code}): {detail}")

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = EMAIL_ADDRESS
    msg["To"] = recipient_email
    msg.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        smtp.send_message(msg)


def send_incharge_credentials(
    recipient_email,
    name,
    username,
    password,
    incharge_id
):
    _send_email(
        recipient_email,
        "Library Portal - Your Incharge Account",
        f"""
Dear {name},

Your Library Incharge account has been created successfully.

---------------------------------------

Incharge ID : {incharge_id}

Username : {username}

Temporary Password : {password}

---------------------------------------

Please login using these credentials.

For security reasons, change your password after logging in.

Regards,
Library Portal Administrator
""",
    )


def send_password_reset_link(
    recipient_email,
    name,
    reset_link
):
    _send_email(
        recipient_email,
        "Library Portal - Reset Your Password",
        f"""
Dear {name},

We received a request to reset your Library Portal password.

Click the link below to reset your password:

{reset_link}

This link will expire in 15 minutes.

If you did not request this password reset, you can safely ignore this email.

Regards,
Library Portal Administrator
""",
    )
