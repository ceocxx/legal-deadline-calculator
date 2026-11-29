"""
Email Alert System — Automated deadline notifications.

Sends email alerts when deadlines are approaching.
Runs on a schedule (cron) to check upcoming deadlines.

Features:
- 7-day warning
- 3-day warning
- 1-day warning
- Overdue notification
- Weekly digest

Zero budget: Gmail SMTP (free, 500 emails/day) or Resend free tier.
"""

import os
import smtplib
import sqlite3
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta, date
from pathlib import Path
from typing import Optional
import json

DB_PATH = Path(__file__).parent.parent.parent / "docket.db"
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASS = os.getenv("SMTP_PASS", "")

def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def send_email(to: str, subject: str, body: str) -> bool:
    if not SMTP_USER or not SMTP_PASS:
        print(f"[DRY RUN] Would send to {to}: {subject}")
        return True
    msg = MIMEMultipart()
    msg["From"] = f"CaseGuard Alerts <{SMTP_USER}>"
    msg["To"] = to
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "html"))
    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Failed to send to {to}: {e}")
        return False

def check_upcoming_deadlines():
    """Check all stored calculations for upcoming deadlines and send alerts."""
    conn = get_db()
    calculations = conn.execute("SELECT * FROM calculations WHERE email IS NOT NULL").fetchall()
    conn.close()
    
    today = date.today()
    alerts_sent = 0
    
    for calc in calculations:
        try:
            deadlines = json.loads(calc["result_json"])
        except (json.JSONDecodeError, TypeError):
            continue
        
        email = calc["email"]
        if not email:
            continue
        
        for d in deadlines:
            deadline_date = datetime.strptime(d["date"], "%Y-%m-%d").date()
            days_until = (deadline_date - today).days
            
            if days_until in (7, 3, 1):
                urgency = "7 days" if days_until == 7 else "3 days" if days_until == 3 else "TOMORROW"
                subject = f"⏰ Deadline Alert: {d['name']} — {urgency}"
                body = f"""
                <html>
                <body style="font-family: -apple-system, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background: #1a365d; color: white; padding: 1rem; text-align: center;">
                        <h2 style="margin: 0;">Deadline Alert</h2>
                    </div>
                    <div style="padding: 1.5rem;">
                        <p><strong>{d['name']}</strong></p>
                        <p>Due: <strong>{deadline_date.strftime('%B %d, %Y')}</strong></p>
                        <p>Days remaining: <strong>{days_until}</strong></p>
                        <p>Rule: {d['rule']}</p>
                        <p style="color: #c53030; font-weight: bold;">This deadline is {urgency.lower()}.</p>
                        <hr>
                        <p style="font-size: 0.85rem; color: #718096;">
                            This is an automated alert from CaseGuard. Always verify deadlines with your court's local rules.
                        </p>
                    </div>
                </body>
                </html>
                """
                if send_email(email, subject, body):
                    alerts_sent += 1
            elif days_until < 0 and days_until > -3:
                # Overdue (within last 3 days)
                subject = f"🔴 OVERDUE: {d['name']}"
                body = f"""
                <html>
                <body style="font-family: -apple-system, sans-serif; max-width: 600px; margin: 0 auto;">
                    <div style="background: #c53030; color: white; padding: 1rem; text-align: center;">
                        <h2 style="margin: 0;">OVERDUE Deadline</h2>
                    </div>
                    <div style="padding: 1.5rem;">
                        <p><strong>{d['name']}</strong></p>
                        <p>Was due: <strong>{deadline_date.strftime('%B %d, %Y')}</strong></p>
                        <p>Days overdue: <strong>{abs(days_until)}</strong></p>
                        <p>Rule: {d['rule']}</p>
                        <p style="color: #c53030; font-weight: bold;">This deadline has passed. Take immediate action.</p>
                        <hr>
                        <p style="font-size: 0.85rem; color: #718096;">
                            This is an automated alert from CaseGuard. Always verify deadlines with your court's local rules.
                        </p>
                    </div>
                </body>
                </html>
                """
                if send_email(email, subject, body):
                    alerts_sent += 1
    
    print(f"Sent {alerts_sent} deadline alerts.")
    return alerts_sent

def send_weekly_digest():
    """Send weekly digest of upcoming deadlines to all users."""
    conn = get_db()
    calculations = conn.execute("SELECT * FROM calculations WHERE email IS NOT NULL").fetchall()
    conn.close()
    
    today = date.today()
    week_end = today + timedelta(days=7)
    
    # Group by email
    by_email = {}
    for calc in calculations:
        email = calc["email"]
        if not email:
            continue
        try:
            deadlines = json.loads(calc["result_json"])
        except (json.JSONDecodeError, TypeError):
            continue
        for d in deadlines:
            deadline_date = datetime.strptime(d["date"], "%Y-%m-%d").date()
            if today <= deadline_date <= week_end:
                by_email.setdefault(email, []).append((d, deadline_date))
    
    digests_sent = 0
    for email, items in by_email.items():
        if not items:
            continue
        items.sort(key=lambda x: x[1])
        rows = ""
        for d, dd in items:
            rows += f"<tr><td>{d['name']}</td><td>{dd.strftime('%b %d')}</td><td>{d['rule']}</td></tr>"
        
        subject = f"📋 Weekly Deadline Digest — {len(items)} upcoming deadlines"
        body = f"""
        <html>
        <body style="font-family: -apple-system, sans-serif; max-width: 600px; margin: 0 auto;">
            <div style="background: #1a365d; color: white; padding: 1rem; text-align: center;">
                <h2 style="margin: 0;">Weekly Deadline Digest</h2>
                <p style="margin: 0.5rem 0 0; opacity: 0.9;">{today.strftime('%B %d, %Y')} — {week_end.strftime('%B %d, %Y')}</p>
            </div>
            <div style="padding: 1.5rem;">
                <p>You have <strong>{len(items)}</strong> deadlines in the next 7 days:</p>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr style="background: #f7fafc;">
                        <th style="padding: 0.5rem; text-align: left;">Deadline</th>
                        <th style="padding: 0.5rem; text-align: left;">Date</th>
                        <th style="padding: 0.5rem; text-align: left;">Rule</th>
                    </tr>
                    {rows}
                </table>
                <hr>
                <p style="font-size: 0.85rem; color: #718096;">
                    This is an automated digest from CaseGuard. Always verify deadlines with your court's local rules.
                </p>
            </div>
        </body>
        </html>
        """
        if send_email(email, subject, body):
            digests_sent += 1
    
    print(f"Sent {digests_sent} weekly digests.")
    return digests_sent

if __name__ == "__main__":
    check_upcoming_deadlines()
    send_weekly_digest()
