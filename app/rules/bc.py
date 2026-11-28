"""
British Columbia (Canada) court deadline rules.

Implements BC Supreme Court Civil Rules (BC Reg 168/2009) deadlines.
BC has unique rules including:
- Rule 3-1: Service (various)
- Rule 3-3: Response (21 days)
- Rule 9-6: Summary judgment (various)
- Rule 14: Amendment of pleadings
- Rule 64: Appeal (30 days)
- Rule 12-1: Discovery
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class BCCaseType(Enum):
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
    case_type: BCCaseType
    service_date: date
    filing_date: Optional[date] = None
    discovery_close_date: Optional[date] = None
    trial_date: Optional[date] = None
    judgment_date: Optional[date] = None


class BCDeadlineEngine:
    """BC Supreme Court Civil Rules deadline calculator."""

    BC_HOLIDAYS_2026 = {
        date(2026, 1, 1), date(2026, 4, 3), date(2026, 5, 18),
        date(2026, 7, 1), date(2026, 8, 3), date(2026, 9, 7),
        date(2026, 10, 12), date(2026, 11, 11), date(2026, 12, 25),
        date(2026, 12, 26),
    }

    def calculate(self, case: CaseInput) -> list[Deadline]:
        deadlines = []

        # Rule 3-1: Service (various, typically 21 days for response)
        if case.filing_date:
            service_deadline = case.filing_date + timedelta(days=21)
            deadlines.append(Deadline(
                name="Service of Notice of Civil Claim",
                date=service_deadline,
                rule="BCSCR 3-1",
                description="Plaintiff must serve notice of civil claim.",
                is_critical=True,
                notes="Court may extend for good cause.",
            ))

        # Rule 3-3: Response to civil claim (21 days)
        response_date = case.service_date + timedelta(days=21)
        deadlines.append(Deadline(
            name="Response to Civil Claim",
            date=response_date,
            rule="BCSCR 3-3",
            description="Defendant must file response within 21 days of service.",
            is_critical=True,
            notes="Failure to respond may result in default judgment.",
        ))

        # Rule 3-4: Counterclaim (21 days)
        counterclaim_date = case.service_date + timedelta(days=21)
        deadlines.append(Deadline(
            name="Counterclaim Deadline",
            date=counterclaim_date,
            rule="BCSCR 3-4",
            description="Defendant must file counterclaim within 21 days.",
            is_critical=False,
        ))

        # Rule 14: Amendment of pleadings (as of right, 28 days)
        amend_date = response_date + timedelta(days=28)
        deadlines.append(Deadline(
            name="Amend Pleadings (as of right)",
            date=amend_date,
            rule="BCSCR 14",
            description="Party may amend once as of right within 28 days after service of response.",
            is_critical=False,
            notes="After this, leave of court required.",
        ))

        # Rule 9-6: Summary judgment (various)
        if case.discovery_close_date:
            sj_date = case.discovery_close_date + timedelta(days=28)
            deadlines.append(Deadline(
                name="Summary Judgment Application",
                date=sj_date,
                rule="BCSCR 9-6",
                description="Application for summary judgment may be made after close of discovery.",
                is_critical=False,
                notes="Court may set different deadline.",
            ))

        # Discovery cutoff
        if case.trial_date:
            discovery_cutoff = case.trial_date - timedelta(days=28)
            deadlines.append(Deadline(
                name="Discovery Cutoff",
                date=discovery_cutoff,
                rule="BCSCR 7-1",
                description="All discovery must be completed before trial management conference.",
                is_critical=True,
            ))

            # Trial management conference (28 days before trial)
            tmc_date = case.trial_date - timedelta(days=28)
            deadlines.append(Deadline(
                name="Trial Management Conference",
                date=tmc_date,
                rule="BCSCR 12-1",
                description="Trial management conference at least 28 days before trial.",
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
            # Rule 64: Appeal (30 days)
            appeal_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Notice of Appeal Deadline",
                date=appeal_date,
                rule="BCSCR 64",
                description="Notice of appeal must be filed within 30 days after judgment.",
                is_critical=True,
                notes="This deadline is jurisdictional.",
            ))

            # Rule 15-1: Motion for new trial (various)
            new_trial_date = case.judgment_date + timedelta(days=14)
            deadlines.append(Deadline(
                name="Motion for New Trial",
                date=new_trial_date,
                rule="BCSCR 15-1",
                description="Motion for new trial within 14 days after judgment.",
                is_critical=True,
                notes="Strict deadline.",
            ))

        deadlines.sort(key=lambda d: d.date)
        return deadlines

    def _adjust_for_weekend(self, d: date) -> date:
        while d.weekday() >= 5:
            d += timedelta(days=1)
        return d

    def _adjust_for_holiday(self, d: date) -> date:
        while d in self.BC_HOLIDAYS_2026:
            d += timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
        return d
