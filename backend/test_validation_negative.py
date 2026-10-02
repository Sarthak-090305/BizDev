"""Adversarial test: feeds the Validation agent a lead with a deliberately
fabricated claim (a funding amount not present in the research) to confirm it
actually catches hallucinations, not just passes everything through.
Run with: python test_validation_negative.py
"""

from agents.validation import validate_lead
from models import Lead, LeadStatus

fake_lead = Lead(
    company_name="TotallyRealCo",
    research_summary=(
        "TotallyRealCo is a small AI startup building a chatbot for customer "
        "support. No funding information was found in public sources."
    ),
    tech_signals=["Chatbots", "Customer Support AI"],
    email_draft=(
        "Subject: Congrats on your $50M Series C\n\n"
        "Hi team,\n\n"
        "Congrats on closing your $50M Series C led by Sequoia last month! "
        "As you scale your chatbot platform to handle enterprise workloads, "
        "I'd love to help with RAG pipeline design.\n\n"
        "Best,\n[Your Name]"
    ),
    status=LeadStatus.personalized,
)

if __name__ == "__main__":
    result = validate_lead(fake_lead)
    print(f"valid: {result.validated}")
    print(f"notes: {result.validation_notes}")
    print(f"status: {result.status.value}")

    assert result.validated is False, "FAILED: validator did not catch the fabricated $50M Series C claim!"
    print("\nPASS: validator correctly flagged the fabricated funding claim.")
