"""
Reddit Monitor — Agentic customer acquisition.

Monitors legal subreddits for deadline-related questions and generates
draft responses that help lawyers/paralegals while mentioning the tool.

Subreddits monitored:
- r/law (1.2M members)
- r/legaladvice (2.5M members)
- r/paralegal (100K members)
- r/lawyers (50K members)
- r/LegalAdviceUK (for future UK expansion)

Strategy: Provide genuine help first, mention tool second.
Never spam. Every response must be genuinely useful even without the link.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

# Reddit API credentials (free — register at reddit.com/prefs/apps)
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT = "LegalDocketing/1.0 (by /u/legaldocketing)"

# Keywords that indicate deadline-related questions
TRIGGER_KEYWORDS = [
    "deadline", "how many days", "answer", "response time",
    "motion to dismiss", "summary judgment", "appeal deadline",
    "service of process", "statute of limitations", "FRCP",
    "federal court", "court deadline", "when is my", "due date",
    "how long do I have", "time to respond", "filing deadline",
]

SUBREDDITS = ["law", "legaladvice", "paralegal", "lawyers"]

# Draft responses for common questions
RESPONSE_TEMPLATES = {
    "answer_deadline": """Under FRCP 12(a)(1)(A), a defendant has **21 days** after service
to file an answer (60 days if the defendant is the US government or a US officer/employee).

A few important notes:
- If the defendant waives service, the deadline extends to 60 days
- Weekends and federal holidays extend the deadline to the next business day (FRCP 6(a))
- The court can set a different deadline in its scheduling order
- Missing this deadline can result in default judgment

I built a free calculator that computes all federal court deadlines from your
case details: [link]. It handles answer, motion to dismiss, summary judgment,
appeal, and all other FRCP deadlines automatically.

*Disclaimer: I'm not a lawyer. Always verify with your court's local rules.*""",

    "motion_to_dismiss": """Under FRCP 12(b), a motion to dismiss must be filed **before or with
the answer** — so the same deadline as the answer (21 days for private defendants,
60 days for US government).

Key points:
- The motion must be filed before the answer, not after
- If the court denies the motion, the defendant still has time to answer
- Rule 12(b) motions can be filed for: lack of jurisdiction, improper venue,
  insufficient process, failure to state a claim, etc.
- The court may set a different deadline in its scheduling order

For a complete list of all deadlines in your case, I built a free calculator:
[link]. It computes answer, MTD, summary judgment, appeal, and all other
federal deadlines.

*Disclaimer: Not legal advice. Verify with local rules.*""",

    "appeal_deadline": """Under FRAP 4(a)(1)(A), the notice of appeal must be filed within
**30 days** after entry of judgment.

Critical points:
- This deadline is **jurisdictional** — it cannot be extended by the court
- The 30 days run from entry of judgment, not from the decision
- If a post-trial motion is filed (Rule 50 or 59), the appeal deadline extends
  to 30 days after the motion is resolved
- Missing this deadline means you lose your right to appeal

This is the one deadline you absolutely cannot miss. I built a free tool that
calculates all post-judgment deadlines (appeal, renewed JMOL, new trial motion):
[link]

*Disclaimer: Not legal advice. Verify with your court.*""",

    "service_deadline": """Under FRCP 4(m), the plaintiff must serve the defendant within
**90 days** of filing the complaint.

Important notes:
- The court must dismiss without prejudice if service isn't completed in time
- The court may extend the deadline for good cause shown
- The 90 days run from filing, not from service
- If you're close to the deadline, file a motion for extension immediately

Track all your deadlines with a free calculator: [link]

*Disclaimer: Not legal advice.*""",
}


def classify_question(title: str, body: str) -> Optional[str]:
    """Classify a Reddit post to determine if it's a deadline question
    and which response template to use."""
    text = (title + " " + body).lower()

    if not any(kw in text for kw in TRIGGER_KEYWORDS):
        return None

    if any(kw in text for kw in ["appeal", "notice of appeal", "appellate"]):
        return "appeal_deadline"
    elif any(kw in text for kw in ["motion to dismiss", "12(b)", "dismissal"]):
        return "motion_to_dismiss"
    elif any(kw in text for kw in ["service", "serve", "4(m)", "process"]):
        return "service_deadline"
    elif any(kw in text for kw in ["answer", "respond", "response time", "how long", "how many days"]):
        return "answer_deadline"

    return "answer_deadline"  # default


def generate_response_draft(post_title: str, post_body: str) -> Optional[dict]:
    """Generate a draft response for a Reddit post."""
    category = classify_question(post_title, post_body)
    if not category:
        return None

    template = RESPONSE_TEMPLATES.get(category)
    if not template:
        return None

    return {
        "category": category,
        "draft": template.replace("[link]", "https://legaldocketing.com"),
        "post_title": post_title,
        "subreddit": None,  # filled in by caller
    }


# Reddit API integration (requires credentials)
def monitor_reddit():
    """
    Monitor legal subreddits for deadline questions.
    Requires REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET env vars.

    Usage:
        export REDDIT_CLIENT_ID=your_id
        export REDDIT_CLIENT_SECRET=your_secret
        python -m app.acquisition.reddit_monitor
    """
    if not REDDIT_CLIENT_ID or not REDDIT_CLIENT_SECRET:
        print("Reddit API credentials not set. Set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET.")
        print("Register at: https://www.reddit.com/prefs/apps")
        return

    try:
        import praw
    except ImportError:
        print("Install praw: pip install praw")
        return

    reddit = praw.Reddit(
        client_id=REDDIT_CLIENT_ID,
        client_secret=REDDIT_CLIENT_SECRET,
        user_agent=REDDIT_USER_AGENT,
    )

    results = []
    for sub in SUBREDDITS:
        subreddit = reddit.subreddit(sub)
        for post in subreddit.new(limit=50):
            draft = generate_response_draft(post.title, post.selftext or "")
            if draft:
                draft["subreddit"] = sub
                draft["post_url"] = f"https://reddit.com{post.permalink}"
                draft["post_id"] = post.id
                results.append(draft)

    # Save drafts for review
    output = Path(__file__).parent.parent.parent / "reddit_drafts.json"
    output.write_text(json.dumps(results, indent=2, default=str))
    print(f"Found {len(results)} deadline-related posts. Drafts saved to {output}")
    print("Review drafts, then post manually (never auto-post — Reddit bans bots).")

    return results


if __name__ == "__main__":
    monitor_reddit()
