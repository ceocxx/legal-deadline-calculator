"""
FastAPI application for CaseGuard Phase 1.
Free FRCP deadline calculator — the wedge product.
"""

"""
FastAPI application for CaseGuard Phase 1.
Free FRCP deadline calculator — the wedge product.
"""

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from datetime import date, datetime
from pathlib import Path
import sqlite3
import json

from app.rules.multi_jurisdiction import MultiJurisdictionCalculator
from app.acquisition.analytics import router as analytics_router
from app.support.chatbot import answer_question

app = FastAPI(
    title="CaseGuard — Free Federal Court Deadline Calculator",
    description="Federal court deadline calculator. Never miss a deadline.",
    version="0.1.0",
)

# Templates
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))

# Static files
static_dir = Path(__file__).parent / "static"
static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(static_dir)))

# Analytics router
app.include_router(analytics_router)

# Database
DB_PATH = Path(__file__).parent.parent / "docket.db"

def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_date TEXT NOT NULL,
            defendant_type TEXT NOT NULL,
            filing_date TEXT,
            discovery_close_date TEXT,
            trial_date TEXT,
            judgment_date TEXT,
            result_json TEXT NOT NULL,
            email TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS email_captures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            source TEXT DEFAULT 'calculator',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

calc = MultiJurisdictionCalculator()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "today": date.today().isoformat(),
    })


@app.post("/calculate", response_class=HTMLResponse)
async def calculate(
    request: Request,
    jurisdiction: str = Form("us_federal"),
    service_date: str = Form(...),
    defendant_type: str = Form("private"),
    filing_date: str = Form(""),
    discovery_close_date: str = Form(""),
    trial_date: str = Form(""),
    judgment_date: str = Form(""),
    hearing_date: str = Form(""),
    email: str = Form(""),
):
    sd = datetime.strptime(service_date, "%Y-%m-%d").date()
    fd = datetime.strptime(filing_date, "%Y-%m-%d").date() if filing_date else None
    dc = datetime.strptime(discovery_close_date, "%Y-%m-%d").date() if discovery_close_date else None
    td = datetime.strptime(trial_date, "%Y-%m-%d").date() if trial_date else None
    jd = datetime.strptime(judgment_date, "%Y-%m-%d").date() if judgment_date else None
    hd = datetime.strptime(hearing_date, "%Y-%m-%d").date() if hearing_date else None

    deadlines = calc.calculate(
        jurisdiction=jurisdiction,
        service_date=sd,
        defendant_type=defendant_type,
        filing_date=fd,
        discovery_close_date=dc,
        trial_date=td,
        judgment_date=jd,
        hearing_date=hd,
    )

    conn = get_db()
    conn.execute(
        """INSERT INTO calculations
           (service_date, defendant_type, filing_date, discovery_close_date,
            trial_date, judgment_date, result_json, email, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (service_date, defendant_type, filing_date or None,
         discovery_close_date or None, trial_date or None,
         judgment_date or None,
         json.dumps([{"name": d.name, "date": d.date.isoformat(),
                      "rule": d.rule, "description": d.description,
                      "is_critical": d.is_critical} for d in deadlines]),
         email or None, datetime.now().isoformat()),
    )
    conn.commit()

    if email:
        try:
            conn.execute(
                "INSERT OR IGNORE INTO email_captures (email, source, created_at) VALUES (?, ?, ?)",
                (email, "calculator", datetime.now().isoformat()),
            )
            conn.commit()
        except Exception:
            pass
    conn.close()

    enriched = []
    for d in deadlines:
        enriched.append({
            "name": d.name,
            "date": d.date,
            "rule": d.rule,
            "description": d.description,
            "is_critical": d.is_critical,
            "notes": d.notes,
            "days_until": calc.days_until(d.date),
            "urgency": calc.urgency_level(d.date),
        })

    return templates.TemplateResponse("results.html", {
        "request": request,
        "deadlines": enriched,
        "service_date": sd,
        "email": email,
    })


@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}


@app.get("/stats")
async def stats():
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) FROM calculations").fetchone()[0]
    unique_emails = conn.execute("SELECT COUNT(*) FROM email_captures").fetchone()[0]
    conn.close()
    return {"calculations_run": total, "emails_captured": unique_emails}


# SEO content serving
CONTENT_DIR = Path(__file__).parent / "content"

@app.get("/content/{slug}", response_class=HTMLResponse)
async def serve_content(request: Request, slug: str):
    filepath = CONTENT_DIR / f"{slug}.html"
    if filepath.exists():
        return HTMLResponse(content=filepath.read_text())
    return HTMLResponse(content="<h1>Not found</h1>", status_code=404)


@app.get("/sitemap.xml")
async def sitemap():
    filepath = CONTENT_DIR / "sitemap.xml"
    if filepath.exists():
        return HTMLResponse(content=filepath.read_text(), media_type="application/xml")
    return HTMLResponse(content="", status_code=404)


# AI Support Chatbot
@app.post("/api/chat")
async def chat(request: Request):
    body = await request.json()
    question = body.get("question", "")
    answer = answer_question(question)
    return JSONResponse({"answer": answer})


# User Authentication
from app.auth.auth import create_user, authenticate_user, get_current_user, create_token, is_paid

@app.post("/api/auth/register")
async def register(request: Request):
    body = await request.json()
    email = body.get("email", "")
    password = body.get("password", "")
    name = body.get("name", "")
    firm_name = body.get("firm_name", "")
    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password required")
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    user = create_user(email, password, name, firm_name)
    token = create_token(user)
    return JSONResponse({"token": token, "user": {"id": user["id"], "email": user["email"], "plan": user["plan"]}})

@app.post("/api/auth/login")
async def login(request: Request):
    body = await request.json()
    email = body.get("email", "")
    password = body.get("password", "")
    user = authenticate_user(email, password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    token = create_token(user)
    return JSONResponse({"token": token, "user": {"id": user["id"], "email": user["email"], "plan": user["plan"]}})

@app.get("/api/auth/me")
async def me(request: Request):
    user = get_current_user(request.headers.get("authorization"))
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return JSONResponse({"user": {"id": user["id"], "email": user["email"], "name": user["name"], "firm_name": user["firm_name"], "plan": user["plan"]}})
    body = await request.json()
    from app.acquisition.email_outreach import add_prospect
    result = add_prospect(
        email=body.get("email", ""),
        name=body.get("name", ""),
        firm_name=body.get("firm_name", ""),
        practice_area=body.get("practice_area", ""),
    )
    return JSONResponse({"added": result})

# Email Alerts
from app.alerts.email_alerts import check_upcoming_deadlines, send_weekly_digest

@app.post("/api/alerts/check")
async def check_alerts(request: Request):
    count = check_upcoming_deadlines()
    return JSONResponse({"alerts_sent": count})

@app.post("/api/alerts/digest")
async def send_digest(request: Request):
    count = send_weekly_digest()
    return JSONResponse({"digests_sent": count})

def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_date TEXT NOT NULL,
            defendant_type TEXT NOT NULL,
            filing_date TEXT,
            discovery_close_date TEXT,
            trial_date TEXT,
            judgment_date TEXT,
            result_json TEXT NOT NULL,
            email TEXT,
            created_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS email_captures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            source TEXT DEFAULT 'calculator',
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

calc = MultiJurisdictionCalculator()


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "today": date.today().isoformat(),
    })


@app.post("/calculate", response_class=HTMLResponse)
async def calculate(
    request: Request,
    service_date: str = Form(...),
    defendant_type: str = Form("private"),
    filing_date: str = Form(""),
    discovery_close_date: str = Form(""),
    trial_date: str = Form(""),
    judgment_date: str = Form(""),
    email: str = Form(""),
):
    # Parse dates
    sd = datetime.strptime(service_date, "%Y-%m-%d").date()
    fd = datetime.strptime(filing_date, "%Y-%m-%d").date() if filing_date else None
    dc = datetime.strptime(discovery_close_date, "%Y-%m-%d").date() if discovery_close_date else None
    td = datetime.strptime(trial_date, "%Y-%m-%d").date() if trial_date else None
    jd = datetime.strptime(judgment_date, "%Y-%m-%d").date() if judgment_date else None

    deadlines = calc.calculate_federal_civil(
        service_date=sd,
        defendant_type=defendant_type,
        filing_date=fd,
        discovery_close_date=dc,
        trial_date=td,
        judgment_date=jd,
    )

    # Store calculation (data moat)
    conn = get_db()
    conn.execute(
        """INSERT INTO calculations
           (service_date, defendant_type, filing_date, discovery_close_date,
            trial_date, judgment_date, result_json, email, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (service_date, defendant_type, filing_date or None,
         discovery_close_date or None, trial_date or None,
         judgment_date or None,
         json.dumps([{"name": d.name, "date": d.date.isoformat(),
                      "rule": d.rule, "description": d.description,
                      "is_critical": d.is_critical} for d in deadlines]),
         email or None, datetime.now().isoformat()),
    )
    conn.commit()

    # Capture email if provided
    if email:
        try:
            conn.execute(
                "INSERT OR IGNORE INTO email_captures (email, source, created_at) VALUES (?, ?, ?)",
                (email, "calculator", datetime.now().isoformat()),
            )
            conn.commit()
        except Exception:
            pass
    conn.close()

    # Enrich deadlines with urgency
    enriched = []
    for d in deadlines:
        enriched.append({
            "name": d.name,
            "date": d.date,
            "rule": d.rule,
            "description": d.description,
            "is_critical": d.is_critical,
            "notes": d.notes,
            "days_until": calc.days_until(d.date),
            "urgency": calc.urgency_level(d.date),
        })

    return templates.TemplateResponse("results.html", {
        "request": request,
        "deadlines": enriched,
        "service_date": sd,
        "email": email,
    })


@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0"}


@app.get("/stats")
async def stats():
    """Public stats — shows traction for social proof."""
    conn = get_db()
    total = conn.execute("SELECT COUNT(*) FROM calculations").fetchone()[0]
    unique_emails = conn.execute("SELECT COUNT(*) FROM email_captures").fetchone()[0]
    conn.close()
    return {
        "calculations_run": total,
        "emails_captured": unique_emails,
    }
