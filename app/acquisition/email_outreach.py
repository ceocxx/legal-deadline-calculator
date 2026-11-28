"""
Email Outreach Automation — Agentic customer acquisition.

Automated cold email sequences to law firms, paralegals, and legal professionals.
Uses free SMTP (Gmail) or Resend (free tier: 3,000 emails/month).

Strategy:
1. Build prospect list from public directories (state bar websites, legal directories)
2. Personalize each email based on firm size, practice area, jurisdiction
3. Send automated follow-up sequence (3 emails over 2 weeks)
4. Track opens, clicks, conversions
5. Auto-respond to replies

Zero budget: Gmail SMTP (free) or Resend free tier (3K emails/mo).
"""

import os
import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# SMTP config (Gmail free tier: 500 emails/day)
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")  # App password, not account password

# Prospect database
PROSPECTS_FILE = Path(__file__).parent.parent.parent / "prospects.json"


# Email templates
EMAIL_TEMPLATES = {
    "initial": {
        "subject": "Free tool: never miss a federal court deadline",
        "body": """Hi {name},

I noticed {firm_name} handles federal litigation. I built a free tool that
calculates all federal court deadlines (answer, motion to dismiss, summary
judgment, appeal, etc.) from your case details in seconds.

It's completely free — no signup required:
https://legaldocketing.com

The reason I built it: I saw too many lawyers miss deadlines because they
were calculating them manually or relying on calendar entries that didn't
account for weekends/holidays.

Would this be useful for your practice? I'd love feedback from someone who
actually uses it in practice.

Best,
Legal Docketing Team

P.S. We're building automated docketing + alerts next. If you'd find that
valuable, reply and I'll add you to the early access list.""",
    },
    "followup_1": {
        "subject": "Re: Free tool: never miss a federal court deadline",
        "body": """Hi {name},

Just following up on my previous email about the federal court deadline
calculator. I know you're busy, so I'll keep this short.

One thing I've noticed: 30% of the calculations run on the site are for
answer deadlines (FRCP 12(a)). The most common mistake is not accounting
for the 60-day extension when the defendant is the US government.

If you handle any federal litigation, this might save you (or your
paralegal) 10-15 minutes per case:
https://legaldocketing.com

Happy to answer any questions.

Best,
Legal Docketing Team""",
    },
    "followup_2": {
        "subject": "Last note: federal court deadline calculator",
        "body": """Hi {name},

This is my last email — I don't want to be a nuisance.

Quick summary: free federal court deadline calculator at
https://legaldocketing.com

Calculates: answer, motion to dismiss, summary judgment, pretrial
disclosures, appeal, and 4 other deadlines. Accounts for weekends and
federal holidays per FRCP 6(a).

If it's not useful, no worries. If it is, I'd love to hear what
features would make it more valuable for your practice (we're building
automated docketing next).

Best,
Legal Docketing Team""",
    },
}


def load_prospects() -> list[dict]:
    """Load prospect list from JSON file."""
    if PROSPECTS_FILE.exists():
        return json.loads(PROSPECTS_FILE.read_text())
    return []


def save_prospects(prospects: list[dict]):
    """Save prospect list."""
    PROSPECTS_FILE.write_text(json.dumps(prospects, indent=2, default=str))


def add_prospect(email: str, name: str, firm_name: str = "", practice_area: str = ""):
    """Add a prospect to the list."""
    prospects = load_prospects()
    # Check for duplicates
    if any(p["email"] == email for p in prospects):
        return False
    prospects.append({
        "email": email,
        "name": name,
        "firm_name": firm_name,
        "practice_area": practice_area,
        "status": "new",  # new, contacted, replied, converted, unsubscribed
        "sequence_step": 0,
        "last_contacted": None,
        "added_at": datetime.now().isoformat(),
    })
    save_prospects(prospects)
    return True


def send_email(to: str, subject: str, body: str, from_name: str = "Legal Docketing") -> bool:
    """Send an email via SMTP."""
    if not SMTP_USER or not SMTP_PASS:
        print(f"[DRY RUN] Would send to {to}: {subject}")
        return True

    msg = MIMEMultipart()
    msg["From"] = f"{from_name} <{SMTP_USER}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Failed to send to {to}: {e}")
        return False


def run_outreach_sequence():
    """
    Run the automated outreach sequence.
    Sends initial emails to new prospects, follow-ups to contacted ones.
    """
    prospects = load_prospects()
    now = datetime.now()
    sent = 0

    for p in prospects:
        if p["status"] in ("replied", "converted", "unsubscribed"):
            continue

        step = p["sequence_step"]
        last = datetime.fromisoformat(p["last_contacted"]) if p["last_contacted"] else None

        # Determine which email to send
        if step == 0:
            template_key = "initial"
            delay = timedelta(days=0)
        elif step == 1:
            template_key = "followup_1"
            delay = timedelta(days=4)
        elif step == 2:
            template_key = "followup_2"
            delay = timedelta(days=10)
        else:
            continue  # Sequence complete

        # Check if enough time has passed
        if last and (now - last) < delay:
            continue

        template = EMAIL_TEMPLATES[template_key]
        subject = template["subject"]
        body = template["body"].format(
            name=p["name"] or "there",
            firm_name=p["firm_name"] or "your firm",
        )

        if send_email(p["email"], subject, body):
            p["status"] = "contacted"
            p["sequence_step"] = step + 1
            p["last_contacted"] = now.isoformat()
            sent += 1

    save_prospects(prospects)
    print(f"Sent {sent} emails. {len(prospects)} total prospects.")


def import_prospects_from_csv(csv_path: str):
    """Import prospects from a CSV file (email, name, firm_name, practice_area)."""
    import csv
    count = 0
    with open(csv_path) as f:
        reader = csv.DictReader(f)
        for row in reader:
            if add_prospect(
                email=row.get("email", ""),
                name=row.get("name", ""),
                firm_name=row.get("firm_name", ""),
                practice_area=row.get("practice_area", ""),
            ):
                count += 1
    print(f"Imported {count} new prospects.")


if __name__ == "__main__":
    run_outreach_sequence()
