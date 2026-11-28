"""
Florida state court deadline rules.

Implements Florida Rules of Civil Procedure (FRCP) deadlines.
Florida has unique rules including:
- FRCP 1.070: Service (120 days)
- FRCP 1.140: Motion to dismiss (20 days)
- FRCP 1.510: Summary judgment (various)
- FRCP 1.530: New trial motion (15 days)
- FRAP 9.110: Appeal (30 days)
- FRCP 1.190: Amendment of pleadings
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class FloridaCaseType(Enum):
    CIVIL = "civil"
    FAMILY = "family"
    PROBATE = "probate"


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
    case_type: FloridaCaseType
    service_date: date
    filing_date: Optional[date] = None
    discovery_close_date: Optional[date] = None
    trial_date: Optional[date] = None
    judgment_date: Optional[date] = None


class FloridaDeadlineEngine:
    """Florida Rules of Civil Procedure deadline calculator."""

    FLORIDA_HOLIDAYS_2026 = {
        date(2026, 1, 1), date(2026, 1, 19), date(2026, 5, 25),
        date(2026, 6, 19), date(2026, 7, 3), date(2026, 9, 7),
        date(2026, 11, 11), date(2026, 11, 26), date(2026, 12, 25),
    }

    def calculate(self, case: CaseInput) -> list[Deadline]:
        deadlines = []

        # FRCP 1.070: Service of process (120 days)
        if case.filing_date:
            service_deadline = case.filing_date + timedelta(days=120)
            deadlines.append(Deadline(
                name="Service of Process Deadline",
                date=service_deadline,
                rule="FRCP 1.070(j)",
                description="Plaintiff must serve defendant within 120 days of filing.",
                is_critical=True,
                notes="Court may extend for good cause.",
            ))

        # FRCP 1.140: Motion to dismiss (20 days)
        mtd_date = case.service_date + timedelta(days=20)
        deadlines.append(Deadline(
            name="Motion to Dismiss Deadline",
            date=mtd_date,
            rule="FRCP 1.140(b)",
            description="Motion to dismiss must be served before or with the answer (20 days).",
            is_critical=True,
        ))

        # FRCP 1.140: Answer (20 days)
        answer_date = case.service_date + timedelta(days=20)
        deadlines.append(Deadline(
            name="Answer Deadline",
            date=answer_date,
            rule="FRCP 1.140(a)",
            description="Defendant must answer within 20 days of service.",
            is_critical=True,
            notes="Extended to 30 days if served outside Florida.",
        ))

        # FRCP 1.190: Amendment of pleadings (as of right, 20 days)
        amend_date = answer_date + timedelta(days=20)
        deadlines.append(Deadline(
            name="Amend Pleadings (as of right)",
            date=amend_date,
            rule="FRCP 1.190(a)",
            description="Party may amend once as of right within 20 days after service of responsive pleading.",
            is_critical=False,
            notes="After this, leave of court required.",
        ))

        # FRCP 1.510: Summary judgment (various)
        if case.discovery_close_date:
            sj_date = case.discovery_close_date + timedelta(days=20)
            deadlines.append(Deadline(
                name="Summary Judgment Motion Deadline",
                date=sj_date,
                rule="FRCP 1.510(c)",
                description="Motion for summary judgment must be filed 20 days before hearing.",
                is_critical=False,
                notes="Response due 5 days before hearing.",
            ))

        # Discovery cutoff
        if case.trial_date:
            discovery_cutoff = case.trial_date - timedelta(days=45)
            deadlines.append(Deadline(
                name="Discovery Cutoff",
                date=discovery_cutoff,
                rule="FRCP 1.200",
                description="All discovery must be completed before pretrial conference.",
                is_critical=True,
            ))

            pretrial_date = case.trial_date - timedelta(days=30)
            deadlines.append(Deadline(
                name="Pretrial Conference",
                date=pretrial_date,
                rule="FRCP 1.200",
                description="Pretrial conference at least 30 days before trial.",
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
            # FRCP 1.530: Motion for new trial (15 days)
            new_trial_date = case.judgment_date + timedelta(days=15)
            deadlines.append(Deadline(
                name="Motion for New Trial",
                date=new_trial_date,
                rule="FRCP 1.530(b)",
                description="Motion for new trial must be filed within 15 days after judgment.",
                is_critical=True,
                notes="Strict deadline.",
            ))

            # FRCP 1.540: Motion to vacate (1 year)
            vacate_date = case.judgment_date + timedelta(days=365)
            deadlines.append(Deadline(
                name="Motion to Vacate Judgment",
                date=vacate_date,
                rule="FRCP 1.540(b)",
                description="Motion to vacate judgment may be made within 1 year.",
                is_critical=False,
            ))

            # FRAP 9.110: Appeal (30 days)
            appeal_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Notice of Appeal Deadline",
                date=appeal_date,
                rule="FRAP 9.110",
                description="Notice of appeal must be filed within 30 days after judgment.",
                is_critical=True,
                notes="This deadline is jurisdictional.",
            ))

        deadlines.sort(key=lambda d: d.date)
        return deadlines

    def _adjust_for_weekend(self, d: date) -> date:
        while d.weekday() >= 5:
            d += timedelta(days=1)
        return d

    def _adjust_for_holiday(self, d: date) -> date:
        while d in self.FLORIDA_HOLIDAYS_2026:
            d += timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
        return d
