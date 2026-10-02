"""Isolated SMTP smoke test — confirms Gmail App Password auth + sending
works before wiring it into the full pipeline. Run with: python test_send_smoke.py
"""

from models import Lead, LeadStatus
from outreach import send_email

test_lead = Lead(
    company_name="Test Co",
    email_draft=(
        "Subject: AI BizDev Agent — SMTP smoke test\n\n"
        "This is a test email confirming the Outreach step of the AI BizDev "
        "Agent pipeline can send real email via Gmail SMTP.\n\n"
        "If you're reading this, sending works."
    ),
    status=LeadStatus.personalized,
)

if __name__ == "__main__":
    result = send_email(test_lead, "bhupendradave098@gmail.com")
    print(f"sent: {result}")
