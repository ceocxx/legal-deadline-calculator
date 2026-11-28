"""
Business Analytics Dashboard — Agentic business intelligence.

Real-time metrics for the legal docketing business:
- Traffic: page views, unique visitors, bounce rate
- Acquisition: signups, email captures, conversion rate
- Revenue: MRR, churn, LTV, CAC
- Product: calculations run, deadlines generated, most common case types
- Engagement: return visitors, time on site, feature usage

All data comes from SQLite (zero cost). Exposed via /dashboard endpoint.
"""

from datetime import datetime, timedelta
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path
import sqlite3
import json

router = APIRouter()
templates = Jinja2Templates(directory=str(Path(__file__).parent.parent / "templates"))

DB_PATH = Path(__file__).parent.parent.parent / "docket.db"


def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def get_metrics() -> dict:
    """Compute all business metrics."""
    conn = get_db()
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    week_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d")
    month_ago = (now - timedelta(days=30)).strftime("%Y-%m-%d")

    # Calculations
    total_calcs = conn.execute("SELECT COUNT(*) FROM calculations").fetchone()[0]
    calcs_today = conn.execute(
        "SELECT COUNT(*) FROM calculations WHERE created_at >= ?", (today,)
    ).fetchone()[0]
    calcs_week = conn.execute(
        "SELECT COUNT(*) FROM calculations WHERE created_at >= ?", (week_ago,)
    ).fetchone()[0]
    calcs_month = conn.execute(
        "SELECT COUNT(*) FROM calculations WHERE created_at >= ?", (month_ago,)
    ).fetchone()[0]

    # Unique emails
    total_emails = conn.execute("SELECT COUNT(*) FROM email_captures").fetchone()[0]
    emails_week = conn.execute(
        "SELECT COUNT(*) FROM email_captures WHERE created_at >= ?", (week_ago,)
    ).fetchone()[0]

    # Conversion rate (calculations → email capture)
    conversion_rate = (total_emails / total_calcs * 100) if total_calcs > 0 else 0

    # Most common defendant types
    defendant_types = conn.execute(
        "SELECT defendant_type, COUNT(*) as cnt FROM calculations GROUP BY defendant_type ORDER BY cnt DESC"
    ).fetchall()

    # Daily calculation trend (last 14 days)
    daily_trend = conn.execute("""
        SELECT DATE(created_at) as day, COUNT(*) as cnt
        FROM calculations
        WHERE created_at >= ?
        GROUP BY DATE(created_at)
        ORDER BY day
    """, (month_ago,)).fetchall()

    # Prospects
    prospects_file = Path(__file__).parent.parent.parent / "prospects.json"
    total_prospects = 0
    contacted = 0
    if prospects_file.exists():
        prospects = json.loads(prospects_file.read_text())
        total_prospects = len(prospects)
        contacted = sum(1 for p in prospects if p["status"] == "contacted")

    conn.close()

    return {
        "calculations": {
            "total": total_calcs,
            "today": calcs_today,
            "week": calcs_week,
            "month": calcs_month,
        },
        "emails": {
            "total": total_emails,
            "week": emails_week,
        },
        "conversion_rate": round(conversion_rate, 1),
        "defendant_types": [dict(r) for r in defendant_types],
        "daily_trend": [dict(r) for r in daily_trend],
        "prospects": {
            "total": total_prospects,
            "contacted": contacted,
        },
        "revenue": {
            "mrr": 0,  # Phase 2: will track paid subscriptions
            "target_mrr": 10000,
            "progress_pct": 0,
        },
    }


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    metrics = get_metrics()
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "metrics": metrics,
    })


@router.get("/api/metrics")
async def api_metrics():
    """JSON API for metrics (for external dashboards/agents)."""
    return get_metrics()
