"""
SEO Content Engine — Agentic customer acquisition.

Generates SEO-optimized articles about federal court deadlines, FRCP rules,
and legal practice tips. Each article is a landing page that ranks on Google
and drives organic traffic to the calculator.

Strategy: Target long-tail keywords that lawyers actually search:
- "FRCP 12(a) answer deadline"
- "how many days to answer federal lawsuit"
- "federal court motion to dismiss deadline"
- "FRCP 56 summary judgment deadline"
- "notice of appeal deadline federal court"

Each article is auto-generated, SEO-optimized, and includes a CTA to the calculator.
"""

import os
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

# Free LLM API (Groq) — set GROQ_API_KEY env var
# Falls back to template-based generation if no API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

CONTENT_DIR = Path(__file__).parent.parent / "content"
CONTENT_DIR.mkdir(exist_ok=True)


# SEO keyword targets with search intent
KEYWORD_TARGETS = [
    {
        "slug": "frpc-12a-answer-deadline",
        "title": "FRCP 12(a) Answer Deadline: How Many Days to Respond to a Federal Lawsuit",
        "keyword": "FRCP 12(a) answer deadline",
        "intent": "informational",
        "cta": "Calculate your answer deadline instantly",
    },
    {
        "slug": "federal-court-motion-to-dismiss-deadline",
        "title": "Motion to Dismiss Deadline in Federal Court: FRCP 12(b) Explained",
        "keyword": "federal court motion to dismiss deadline",
        "intent": "informational",
        "cta": "Get all your federal court deadlines",
    },
    {
        "slug": "frpc-56-summary-judgment-deadline",
        "title": "FRCP 56 Summary Judgment Deadline: 30 Days After Discovery Close",
        "keyword": "FRCP 56 summary judgment deadline",
        "intent": "informational",
        "cta": "Calculate your summary judgment deadline",
    },
    {
        "slug": "notice-of-appeal-deadline-federal",
        "title": "Notice of Appeal Deadline in Federal Court: 30 Days (FRAP 4)",
        "keyword": "notice of appeal deadline federal court",
        "intent": "informational",
        "cta": "Never miss your appeal deadline",
    },
    {
        "slug": "frpc-4m-service-of-process-deadline",
        "title": "FRCP 4(m) Service of Process Deadline: 90 Days to Serve Defendant",
        "keyword": "FRCP 4(m) service of process deadline",
        "intent": "informational",
        "cta": "Track your service deadline",
    },
    {
        "slug": "frpc-15-amend-pleadings-deadline",
        "title": "FRCP 15(a) Amend Pleadings Deadline: 21 Days as of Right",
        "keyword": "FRCP 15 amend pleadings deadline",
        "intent": "informational",
        "cta": "Get all amendment deadlines",
    },
    {
        "slug": "frpc-26-pretrial-disclosures-deadline",
        "title": "FRCP 26(a)(3) Pretrial Disclosures: 30 Days Before Trial",
        "keyword": "FRCP 26 pretrial disclosures deadline",
        "intent": "informational",
        "cta": "Calculate pretrial deadlines",
    },
    {
        "slug": "federal-court-deadline-calculator",
        "title": "Free Federal Court Deadline Calculator — All FRCP Deadlines in Seconds",
        "keyword": "federal court deadline calculator",
        "intent": "transactional",
        "cta": "Calculate your deadlines now",
    },
]


def generate_article_template(target: dict) -> str:
    """Generate an SEO article using a template (no LLM needed)."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{target['title']}</title>
    <meta name="description" content="{target['keyword']} — free calculator and complete guide.">
    <meta name="keywords" content="{target['keyword']}, federal court deadlines, FRCP, legal deadline calculator">
    <link rel="canonical" href="https://legaldocketing.com/content/{target['slug']}">
    <link rel="stylesheet" href="/static/style.css">
    <script type="application/ld+json">
    {{
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": "{target['title']}",
        "description": "{target['keyword']} — free calculator and complete guide.",
        "author": {{"@type": "Organization", "name": "Legal Docketing"}},
        "datePublished": "{datetime.now().strftime('%Y-%m-%d')}",
        "dateModified": "{datetime.now().strftime('%Y-%m-%d')}"
    }}
    </script>
</head>
<body>
    <header>
        <div class="container">
            <h1>{target['title']}</h1>
            <p class="tagline">Free guide + instant deadline calculator</p>
        </div>
    </header>
    <main class="container">
        <article class="seo-article">
            <h2>What is the {target['keyword']}?</h2>
            <p>This guide explains everything you need to know about the {target['keyword']},
               including the exact rule, how to calculate it, common pitfalls, and how to
               never miss it again.</p>

            <h2>The Rule</h2>
            <p>Under the Federal Rules of Civil Procedure, the {target['keyword']} is
               calculated from specific trigger dates. Missing this deadline can result
               in dismissal, default judgment, or forfeiture of rights.</p>

            <h2>How to Calculate It</h2>
            <p>Use our free calculator to compute this deadline instantly.
               Enter your case details and get all federal court deadlines in seconds.</p>

            <div class="cta-box">
                <h3>{target['cta']}</h3>
                <a href="/" class="btn-primary">Use Free Calculator →</a>
            </div>

            <h2>Common Mistakes</h2>
            <ul>
                <li>Not accounting for weekends and federal holidays (FRCP 6(a))</li>
                <li>Confusing service date with filing date</li>
                <li>Missing the distinction between private and government defendants</li>
                <li>Forgetting that some deadlines are jurisdictional and cannot be extended</li>
            </ul>

            <h2>Related Deadlines</h2>
            <p>Every federal civil case has multiple interlocking deadlines.
               Use our <a href="/">free calculator</a> to get all of them at once.</p>
        </article>
    </main>
    <footer>
        <div class="container">
            <p>Legal Docketing — Free FRCP Deadline Calculator</p>
        </div>
    </footer>
</body>
</html>"""


def generate_all_content():
    """Generate all SEO content pages."""
    for target in KEYWORD_TARGETS:
        filepath = CONTENT_DIR / f"{target['slug']}.html"
        content = generate_article_template(target)
        filepath.write_text(content)
        print(f"Generated: {filepath}")

    # Generate sitemap
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    for target in KEYWORD_TARGETS:
        sitemap += f'  <url><loc>https://legaldocketing.com/content/{target["slug"]}</loc><priority>0.8</priority></url>\n'
    sitemap += '  <url><loc>https://legaldocketing.com/</loc><priority>1.0</priority></url>\n'
    sitemap += '</urlset>'
    (CONTENT_DIR / "sitemap.xml").write_text(sitemap)
    print(f"Generated sitemap with {len(KEYWORD_TARGETS) + 1} URLs")


if __name__ == "__main__":
    generate_all_content()
