# Legal Docketing — Phase 1 Wedge: Free FRCP Deadline Calculator

## What we're building
A free web tool: enter case type + jurisdiction + key dates → get all deadlines.
This is the wedge that gets lawyers using it daily, captures data, and
becomes the foundation for the paid product.

## Tech stack (zero budget)
- Python 3.11 + FastAPI (backend)
- SQLite (database — zero cost, no external DB needed)
- Jinja2 templates (frontend — no JS framework needed for MVP)
- Render.com free tier (hosting)
- pdfplumber (future: for court filing PDF parsing)

## Project structure
```
legal-docket/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app
│   ├── models.py            # SQLAlchemy models
│   ├── database.py          # SQLite setup
│   ├── rules/
│   │   ├── __init__.py
│   │   ├── frpc.py          # Federal Rules of Civil Procedure deadlines
│   │   └── engine.py        # Deadline calculation engine
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html       # Landing page + calculator
│   │   └── results.html     # Deadline results
│   └── static/
│       └── style.css
├── tests/
│   └── test_engine.py
├── requirements.txt
└── README.md
```

## Phase 1 scope (build now)
- [x] FRCP deadline rules engine (federal civil cases)
- [x] Web UI: input form (case type, filing date, service date, etc.)
- [x] Results page: list of all deadlines with dates and rule citations
- [x] SQLite: store calculations (builds deadline database = data moat)
- [x] Email capture: "Get deadline alerts" (builds user list for Phase 2)

## Phase 1 does NOT include (yet)
- State court rules (Phase 3+)
- Paid features (Phase 2)
- User accounts / auth (Phase 2)
- Calendar sync (Phase 2)
- Alerts/notifications (Phase 2)

## The FRCP rules we're implementing (federal civil)
1. Answer deadline: 21 days after service (Rule 12(a)(1)(A))
2. Answer deadline (US defendant): 60 days (Rule 12(a)(2))
3. Motion to dismiss: 21 days (Rule 12(b))
4. Discovery deadline: set by court scheduling order
5. Summary judgment: 30 days after close of discovery (Rule 56(b))
6. Pretrial disclosures: 30 days before trial (Rule 26(a)(3))
7. Appeal: 30 days after judgment (Rule 4(a)(1)(A) FRAP)
8. Post-trial motions: 28 days (Rule 50(b), 59(b))
9. Service of process: 90 days (Rule 4(m))
10. Amendment of pleadings: 21 days after service of responsive pleading (Rule 15(a)(1))

## Why FRCP first
- Public, well-documented, no state-by-state variation
- ~200 rules total, but ~30 core deadlines cover 90% of cases
- Federal courts handle ~300K civil cases/year
- Once federal is proven, expand to state courts one at a time (each is a new "product")

## Revenue path
Phase 1 (free) → Phase 2 ($99/mo docketing) → Phase 3 ($299-999/mo enterprise)
See BUSINESS_STRATEGY.md for full enterprise strategy.
