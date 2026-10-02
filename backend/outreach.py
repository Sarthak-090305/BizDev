"""Sends an already-drafted email via Gmail SMTP. Deliberately NOT a CrewAI
agent: sending a finished email is a deterministic action with no reasoning
involved. See PROJECT_BRIEF.md for why this stays plain code.
"""

import os
import smtplib
from email.mime.text import MIMEText

from dotenv import load_dotenv

from models import Lead

load_dotenv()

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587


def _parse_subject_body(email_draft: str) -> tuple[str, str]:
    """The Personalization agent returns 'Subject: ...\\n\\n<body>'. Splits
    that into separate subject/body fields for the MIME message.
    """
    lines = email_draft.strip().splitlines()
    if lines and lines[0].lower().startswith("subject:"):
        subject = lines[0].split(":", 1)[1].strip()
        body = "\n".join(lines[1:]).strip()
        return subject, body
    return "Following up", email_draft


def send_email(lead: Lead, recipient_email: str) -> bool:
    if not lead.email_draft:
        raise ValueError("Lead has no email_draft to send.")

    sender = os.getenv("GMAIL_ADDRESS")
    password = os.getenv("GMAIL_APP_PASSWORD")
    if not sender or not password:
        raise RuntimeError("GMAIL_ADDRESS / GMAIL_APP_PASSWORD not set in .env")

    subject, body = _parse_subject_body(lead.email_draft)

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient_email

    with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
        server.starttls()
        server.login(sender, password)
        server.sendmail(sender, [recipient_email], msg.as_string())

    return True
