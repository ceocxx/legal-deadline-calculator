"""
Ontario (Canada) court deadline rules.

Implements Ontario Rules of Civil Procedure (R.R.O. 1990, Reg. 194) deadlines.
Ontario has unique rules including:
- Rule 14.03: Service (6 months)
- Rule 18.01: Defence (20 days)
- Rule 20: Summary judgment (various)
- Rule 61.04: Appeal (30 days)
- Rule 26.02: Amendment of pleadings
- Rule 50: Pre-trial conference
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class OntarioCaseType(Enum):
    CIVIL = "civil"
    FAMILY = "family"
    SMALL_CLAIMS = "small_claims"


@dataclass
class Deadline:
    name: str
    date: date
    rule: str
    description: str
    is_critical: bool = False
    notes: Optional[str] = None


@dataclass
class CaseInput:
    case_type: OntarioCaseType
    service_date: date
    filing_date: Optional[date] = None
    discovery_close_date: Optional[date] = None
    trial_date: Optional[date] = None
    judgment_date: Optional[date] = None


class OntarioDeadlineEngine:
    """Ontario Rules of Civil Procedure deadline calculator."""

    ONTARIO_HOLIDAYS_2026 = {
        date(2026, 1, 1), date(2026, 4, 3), date(2026, 5, 18),
        date(2026, 7, 1), date(2026, 8, 3), date(2026, 9, 7),
        date(2026, 10, 12), date(2026, 11, 11), date(2026, 12, 25),
        date(2026, 12, 26),
    }

    def calculate(self, case: CaseInput) -> list[Deadline]:
        deadlines = []

        # Rule 14.03: Service of statement of claim (6 months)
        if case.filing_date:
            service_deadline = case.filing_date + timedelta(days=180)
            deadlines.append(Deadline(
                name="Service of Statement of Claim",
                date=service_deadline,
                rule="RCP 14.03",
                description="Plaintiff must serve statement of claim within 6 months of filing.",
                is_critical=True,
                notes="Court may extend for special circumstances.",
            ))

        # Rule 18.01: Defence (20 days, or 40 days if served outside Ontario)
        defence_date = case.service_date + timedelta(days=20)
        deadlines.append(Deadline(
            name="Statement of Defence",
            date=defence_date,
            rule="RCP 18.01",
            description="Defendant must file defence within 20 days of service (40 days if served outside Ontario).",
            is_critical=True,
            notes="Failure to file defence may result in default judgment.",
        ))

        # Rule 18.02: Reply (10 days)
        reply_date = defence_date + timedelta(days=10)
        deadlines.append(Deadline(
            name="Reply Deadline",
            date=reply_date,
            rule="RCP 18.02",
            description="Plaintiff must file reply within 10 days of service of defence.",
            is_critical=False,
        ))

        # Rule 26.02: Amendment of pleadings (as of right, 30 days)
        amend_date = defence_date + timedelta(days=30)
        deadlines.append(Deadline(
            name="Amend Pleadings (as of right)",
            date=amend_date,
            rule="RCP 26.02",
            description="Party may amend once as of right within 30 days after service of defence.",
            is_critical=False,
            notes="After this, leave of court required.",
        ))

        # Rule 20: Summary judgment (various)
        if case.discovery_close_date:
            sj_date = case.discovery_close_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Summary Judgment Motion Deadline",
                date=sj_date,
                rule="RCP 20.04",
                description="Motion for summary judgment may be filed after close of discovery.",
                is_critical=False,
                notes="Court may set different deadline.",
            ))

        # Discovery cutoff
        if case.trial_date:
            discovery_cutoff = case.trial_date - timedelta(days=90)
            deadlines.append(Deadline(
                name="Discovery Cutoff",
                date=discovery_cutoff,
                rule="RCP 29.1",
                description="All discovery must be completed before pretrial conference.",
                is_critical=True,
            ))

            # Rule 50: Pre-trial conference (60 days before trial)
            pretrial_date = case.trial_date - timedelta(days=60)
            deadlines.append(Deadline(
                name="Pre-Trial Conference",
                date=pretrial_date,
                rule="RCP 50.01",
                description="Pre-trial conference must be held at least 60 days before trial.",
                is_critical=True,
            ))

            deadlines.append(Deadline(
                name="Trial Date",
                date=case.trial_date,
                rule="Court Scheduling Order",
                description="Scheduled trial date.",
                is_critical=True,
            ))

        # Post-judgment
        if case.judgment_date:
            # Rule 59.03: Motion for new trial (15 days)
            new_trial_date = case.judgment_date + timedelta(days=15)
            deadlines.append(Deadline(
                name="Motion for New Trial",
                date=new_trial_date,
                rule="RCP 59.03",
                description="Motion for new trial must be filed within 15 days after judgment.",
                is_critical=True,
                notes="Strict deadline.",
            ))

            # Rule 61.04: Appeal (30 days)
            appeal_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Notice of Appeal Deadline",
                date=appeal_date,
                rule="RCP 61.04",
                description="Notice of appeal must be filed within 30 days after judgment.",
                is_critical=True,
                notes="This deadline is jurisdictional.",
            ))

            # Rule 59.04: Motion to amend judgment (30 days)
            amend_judgment = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Motion to Amend Judgment",
                date=amend_judgment,
                rule="RCP 59.04",
                description="Motion to amend judgment within 30 days.",
                is_critical=False,
            ))

        deadlines.sort(key=lambda d: d.date)
        return deadlines

    def _adjust_for_weekend(self, d: date) -> date:
        while d.weekday() >= 5:
            d += timedelta(days=1)
        return d

    def _adjust_for_holiday(self, d: date) -> date:
        while d in self.ONTARIO_HOLIDAYS_2026:
            d += timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
        return d
