"""
AI Support Chatbot — Agentic customer support.

In-app chatbot that answers questions about:
- Federal court deadlines (FRCP rules)
- How to use the calculator
- Legal procedure questions (informational only)
- Product features and roadmap

Uses free LLM (Groq) for responses. Falls back to rule-based answers.

Zero budget: Groq free tier (14,400 requests/day) or local Ollama.
"""

import os
from typing import Optional
from pathlib import Path

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Knowledge base for rule-based fallback
KNOWLEDGE_BASE = {
    "answer_deadline": "Under FRCP 12(a)(1)(A), a defendant has 21 days after service to file an answer. If the defendant is the US government or a US officer/employee, the deadline is 60 days (FRCP 12(a)(2)). If the defendant waives service, the deadline extends to 60 days.",
    "motion_to_dismiss": "Under FRCP 12(b), a motion to dismiss must be filed before or with the answer. The deadline is the same as the answer deadline (21 days for private defendants, 60 days for US government).",
    "summary_judgment": "Under FRCP 56(b), a motion for summary judgment may be filed until 30 days after the close of all discovery. The court may set a different deadline in its scheduling order.",
    "appeal": "Under FRAP 4(a)(1)(A), the notice of appeal must be filed within 30 days after entry of judgment. This deadline is jurisdictional and cannot be extended by the court.",
    "service_of_process": "Under FRCP 4(m), the plaintiff must serve the defendant within 90 days of filing the complaint. The court must dismiss without prejudice if service is not completed in time, but may extend for good cause.",
    "amend_pleadings": "Under FRCP 15(a)(1), a party may amend its pleading once as of right within 21 days after serving it, or 21 days after service of a responsive pleading or motion.",
    "pretrial_disclosures": "Under FRCP 26(a)(3), parties must disclose witness and exhibit lists at least 30 days before trial.",
    "new_trial": "Under FRCP 59(b), a motion for new trial must be filed within 28 days after entry of judgment.",
    "renewed_jmol": "Under FRCP 50(b), a renewed motion for judgment as a matter of law must be filed within 28 days after entry of judgment.",
    "weekend_holiday": "Under FRCP 6(a), if a deadline falls on a Saturday, Sunday, or legal holiday, the period continues to run until the end of the next day that is not a Saturday, Sunday, or legal holiday.",
}


def get_rule_based_answer(question: str) -> Optional[str]:
    """Check if question matches a known topic and return canned answer."""
    q = question.lower()
    for key, answer in KNOWLEDGE_BASE.items():
        keywords = key.replace("_", " ").split()
        if any(kw in q for kw in keywords):
            return answer
    return None


def get_llm_answer(question: str) -> Optional[str]:
    """Get answer from LLM (Groq free tier)."""
    if not GROQ_API_KEY:
        return None

    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        response = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": """You are a legal information assistant for Legal Docketing,
a free federal court deadline calculator. Answer questions about FRCP deadlines,
federal court procedure, and how to use the calculator.

IMPORTANT: You are NOT a lawyer. Always include a disclaimer that this is
informational only and not legal advice. Never give specific legal advice
about a user's case. Be helpful but cautious.

If asked about a specific deadline, provide the rule number, the time period,
and any important exceptions or notes."""},
                {"role": "user", "content": question},
            ],
            max_tokens=500,
            temperature=0.3,
        )
        return response.choices[0].message.content
    except Exception as e:
        return None


def answer_question(question: str) -> str:
    """Answer a user question using rule-based first, then LLM."""
    # Try rule-based first (instant, no API call)
    rule_answer = get_rule_based_answer(question)
    if rule_answer:
        return rule_answer + "\n\n*This is informational only and not legal advice. Always verify with your court's local rules.*"

    # Try LLM
    llm_answer = get_llm_answer(question)
    if llm_answer:
        return llm_answer

    # Fallback
    return ("I can help with questions about federal court deadlines (FRCP rules). "
            "Try asking about: answer deadlines, motion to dismiss, summary judgment, "
            "appeals, service of process, or how to use the calculator.\n\n"
            "*This is informational only and not legal advice.*")
