import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from agents.crew import DEFAULT_SENDER_CONTEXT, run_pipeline  # noqa: E402
from db import list_leads, save_lead  # noqa: E402

st.set_page_config(page_title="AI BizDev Agent", layout="wide")
st.title("AI Business Development Agent")
st.caption(
    "Prototype — Discovery -> Research -> Qualification -> Personalization -> "
    "Validation -> Outreach"
)

with st.form("run_pipeline_form"):
    goal = st.text_input(
        "Goal",
        value="Find AI startups in India that may need RAG or agentic AI consulting.",
        help=(
            "Describe the kind of company you're looking for — any niche works. "
            "Fit scoring is derived from this goal, not locked to any industry."
        ),
    )
    sender_context = st.text_input(
        "What do you offer? (used to personalize outreach emails)",
        value=DEFAULT_SENDER_CONTEXT,
        help="Describe your own business/offering — this is what gets pitched in each email.",
    )
    max_results = st.slider(
        "Target number of QUALIFIED leads",
        min_value=1,
        max_value=10,
        value=5,
        help=(
            "The pipeline keeps discovering more candidates (up to 3 rounds) "
            "until it finds this many qualified leads, or runs out of new "
            "companies to try."
        ),
    )
    send_emails = st.checkbox("Actually send validated emails (via SMTP)", value=False)
    recipient_email = st.text_input(
        "Recipient email (required if sending)",
        value="",
        help=(
            "No real prospect emails are discovered in this prototype (Hunter.io "
            "is out of scope) — all sends go to this single configured recipient."
        ),
    )
    submitted = st.form_submit_button("Run Pipeline")

if submitted:
    if send_emails and not recipient_email:
        st.error("Recipient email is required when 'Actually send' is checked.")
    else:
        with st.spinner(f"Running pipeline for: {goal!r} ... this takes a few minutes"):
            leads = run_pipeline(
                goal,
                max_results=max_results,
                sender_context=sender_context,
                send_emails=send_emails,
                recipient_email=recipient_email or None,
            )
            for lead in leads:
                save_lead(lead, goal)
        st.success(f"Pipeline complete — {len(leads)} leads processed.")

st.divider()
st.subheader("Lead History")

rows = list_leads(limit=100)
if not rows:
    st.info("No leads yet. Run the pipeline above, or run it via the n8n workflow.")
else:
    table_data = [
        {
            "Company": r["company_name"],
            "Status": r["status"],
            "Score": r["score"],
            "Validated": r.get("validated"),
            "Sent To": r.get("recipient_email") or "—",
            "Goal": r["goal"],
            "Created": r["created_at"],
        }
        for r in rows
    ]
    st.dataframe(table_data, width="stretch", hide_index=True)

    st.subheader("Lead Details")
    company_names = [r["company_name"] for r in rows]
    selected = st.selectbox("Select a company to inspect", company_names)
    lead = next(r for r in rows if r["company_name"] == selected)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Status:** {lead['status']}")
        st.markdown(f"**Score:** {lead['score']}")
        st.markdown(f"**Score reasoning:** {lead['score_reasoning'] or '—'}")
        st.markdown(f"**Source URL:** {lead['source_url'] or '—'}")
        st.markdown(f"**Validated:** {lead.get('validated')}")
        st.markdown(f"**Validation notes:** {lead.get('validation_notes') or '—'}")
        st.markdown(f"**Sent to:** {lead.get('recipient_email') or 'not sent'}")
    with col2:
        st.markdown("**Research summary:**")
        st.write(lead["research_summary"] or "—")
        st.markdown("**Tech signals:**")
        st.write(", ".join(lead["tech_signals"]) if lead["tech_signals"] else "—")

    if lead["email_draft"]:
        st.markdown("**Email draft:**")
        st.text_area("email_draft_view", value=lead["email_draft"], height=200, label_visibility="collapsed")
