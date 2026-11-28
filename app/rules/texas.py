"""
Texas state court deadline rules.

Implements Texas Rules of Civil Procedure (TRCP) deadlines.
Texas has unique rules including:
- TRCP 99: Service (various)
- TRCP 93: Motion to dismiss (various)
- TRCP 166a: Summary judgment (21 days)
- TRCP 329b: New trial motion (30 days)
- TRCP 26.1: Appeal (30 days)
- TRCP 190: Discovery
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class TexasCaseType(Enum):
    CIVIL = "civil"
    FAMILY = "family"
    PROBATE = "probate"
    CRIMINAL = "criminal"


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
    case_type: TexasCaseType
    service_date: date
    filing_date: Optional[date] = None
    discovery_close_date: Optional[date] = None
    trial_date: Optional[date] = None
    judgment_date: Optional[date] = None


class TexasDeadlineEngine:
    """Texas Rules of Civil Procedure deadline calculator."""

    TEXAS_HOLIDAYS_2026 = {
        date(2026, 1, 1), date(2026, 1, 19), date(2026, 2, 16),
        date(2026, 3, 2), date(2026, 5, 25), date(2026, 6, 19),
        date(2026, 7, 3), date(2026, 9, 7), date(2026, 11, 26),
        date(2026, 11, 27), date(2026, 12, 24), date(2026, 12, 25),
    }

    def calculate(self, case: CaseInput) -> list[Deadline]:
        deadlines = []

        # TRCP 99: Service of process (varies, typically 30 days)
        if case.filing_date:
            service_deadline = case.filing_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Service of Process Deadline",
                date=service_deadline,
                rule="TRCP 99",
                description="Plaintiff must serve defendant. Court may set deadline.",
                is_critical=True,
                notes="Court may extend for good cause.",
            ))

        # TRCP 93: Motion to dismiss (special exceptions) - 30 days
        mtd_date = case.service_date + timedelta(days=30)
        deadlines.append(Deadline(
            name="Special Exceptions / Motion to Dismiss",
            date=mtd_date,
            rule="TRCP 93",
            description="Special exceptions and motion to dismiss must be filed before answer.",
            is_critical=True,
        ))

        # TRCP 99: Answer (Monday after 20 days)
        answer_date = case.service_date + timedelta(days=20)
        while answer_date.weekday() != 0:  # Monday
            answer_date += timedelta(days=1)
        deadlines.append(Deadline(
            name="Answer Deadline",
            date=answer_date,
            rule="TRCP 99",
            description="Defendant must answer by 10:00 AM on the Monday after 20 days from service.",
            is_critical=True,
            notes="Texas rule: Monday following 20th day.",
        ))

        # TRCP 44: Amendment of pleadings (6 days before trial)
        if case.trial_date:
            amend_date = case.trial_date - timedelta(days=6)
            deadlines.append(Deadline(
                name="Amend Pleadings Deadline",
                date=amend_date,
                rule="TRCP 44",
                description="Amended pleadings must be filed 6 days before trial.",
                is_critical=True,
                notes="After this, leave of court required.",
            ))

        # TRCP 166a: Summary judgment (21 days before hearing)
        if case.discovery_close_date:
            sj_date = case.discovery_close_date + timedelta(days=21)
            deadlines.append(Deadline(
                name="Summary Judgment Motion Deadline",
                date=sj_date,
                rule="TRCP 166a(c)",
                description="Motion for summary judgment must be filed 21 days before hearing.",
                is_critical=False,
                notes="Response due 7 days before hearing.",
            ))

        # TRCP 190: Discovery deadlines
        if case.trial_date:
            discovery_cutoff = case.trial_date - timedelta(days=30)
            deadlines.append(Deadline(
                name="Discovery Cutoff",
                date=discovery_cutoff,
                rule="TRCP 190.4",
                description="All discovery must be completed 30 days before trial.",
                is_critical=True,
            ))

            # Pretrial: various
            pretrial_date = case.trial_date - timedelta(days=30)
            deadlines.append(Deadline(
                name="Pretrial Conference",
                date=pretrial_date,
                rule="TRCP 166",
                description="Pretrial conference before trial.",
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
            # TRCP 329b: Motion for new trial (30 days)
            new_trial_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Motion for New Trial",
                date=new_trial_date,
                rule="TRCP 329b(a)",
                description="Motion for new trial must be filed within 30 days after judgment.",
                is_critical=True,
                notes="Strict deadline.",
            ))

            # TRCP 329b: Motion to modify judgment (30 days)
            modify_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Motion to Modify Judgment",
                date=modify_date,
                rule="TRCP 329b(g)",
                description="Motion to modify judgment must be filed within 30 days.",
                is_critical=True,
            ))

            # TRAP 26.1: Appeal (30 days)
            appeal_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Notice of Appeal Deadline",
                date=appeal_date,
                rule="TRAP 26.1",
                description="Notice of appeal must be filed within 30 days after judgment.",
                is_critical=True,
                notes="This deadline is jurisdictional.",
            ))

            # TRCP 329b: Plenary power expires (30 days + 75 days for new trial motions)
            plenary_date = case.judgment_date + timedelta(days=105)
            deadlines.append(Deadline(
                name="Plenary Power Expires",
                date=plenary_date,
                rule="TRCP 329b(e)",
                description="Court's plenary power expires 105 days after judgment (if new trial motion filed).",
                is_critical=False,
                notes="Without new trial motion, plenary power expires in 30 days.",
            ))

        deadlines.sort(key=lambda d: d.date)
        return deadlines

    def _adjust_for_weekend(self, d: date) -> date:
        while d.weekday() >= 5:
            d += timedelta(days=1)
        return d

    def _adjust_for_holiday(self, d: date) -> date:
        while d in self.TEXAS_HOLIDAYS_2026:
            d += timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
        return d
