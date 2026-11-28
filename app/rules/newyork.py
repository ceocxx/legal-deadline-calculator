"""
New York State court deadline rules.

Implements CPLR (Civil Practice Law and Rules) deadlines for NY Supreme Court.
NY has unique rules including:
- CPLR 3012: Service of complaint (120 days)
- CPLR 3211: Motion to dismiss (various)
- CPLR 3212: Summary judgment (120 days after note of issue)
- CPLR 5513: Appeal (30 days)
- CPLR 2103: Service extensions (5 days mail, 1 day fax)
- CPLR 3025: Amendment of pleadings (as of right)
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class NewYorkCaseType(Enum):
    CIVIL = "civil"
    COMMERCIAL = "commercial"
    MATRIMONIAL = "matrimonial"
    REAL_PROPERTY = "real_property"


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
    case_type: NewYorkCaseType
    service_date: date
    filing_date: Optional[date] = None
    note_of_issue_date: Optional[date] = None
    discovery_close_date: Optional[date] = None
    trial_date: Optional[date] = None
    judgment_date: Optional[date] = None


class NewYorkDeadlineEngine:
    """New York CPLR deadline calculator."""

    NY_HOLIDAYS_2026 = {
        date(2026, 1, 1), date(2026, 1, 19), date(2026, 2, 12),
        date(2026, 2, 16), date(2026, 5, 25), date(2026, 6, 19),
        date(2026, 7, 3), date(2026, 9, 7), date(2026, 10, 12),
        date(2026, 11, 3), date(2026, 11, 11), date(2026, 11, 26),
        date(2026, 12, 25),
    }

    def calculate(self, case: CaseInput) -> list[Deadline]:
        deadlines = []

        # CPLR 3012: Service of complaint (120 days)
        if case.filing_date:
            service_deadline = case.filing_date + timedelta(days=120)
            deadlines.append(Deadline(
                name="Service of Complaint",
                date=service_deadline,
                rule="CPLR 3012",
                description="Plaintiff must serve complaint within 120 days of filing.",
                is_critical=True,
                notes="Court may extend for good cause.",
            ))

        # CPLR 3211: Motion to dismiss (various, typically before answer)
        mtd_date = case.service_date + timedelta(days=30)
        deadlines.append(Deadline(
            name="Motion to Dismiss Deadline",
            date=mtd_date,
            rule="CPLR 3211",
            description="Motion to dismiss must be served with or before answer.",
            is_critical=True,
        ))

        # CPLR 3012: Answer (20 days for in-state, 30 days for out-of-state)
        answer_date = case.service_date + timedelta(days=20)
        deadlines.append(Deadline(
            name="Answer Deadline",
            date=answer_date,
            rule="CPLR 3012",
            description="Defendant must answer within 20 days (30 days if served outside NY).",
            is_critical=True,
            notes="Extended to 30 days for out-of-state service.",
        ))

        # CPLR 3025: Amendment of pleadings (as of right, 20 days)
        amend_date = answer_date + timedelta(days=20)
        deadlines.append(Deadline(
            name="Amend Pleadings (as of right)",
            date=amend_date,
            rule="CPLR 3025",
            description="Party may amend once as of right within 20 days after service of responsive pleading.",
            is_critical=False,
            notes="After this, leave of court required.",
        ))

        # CPLR 3212: Summary judgment (120 days after note of issue)
        if case.note_of_issue_date:
            sj_date = case.note_of_issue_date + timedelta(days=120)
            deadlines.append(Deadline(
                name="Summary Judgment Motion Deadline",
                date=sj_date,
                rule="CPLR 3212(a)",
                description="Motion for summary judgment must be made within 120 days after note of issue.",
                is_critical=False,
                notes="Court may set different deadline.",
            ))

        # Pretrial: various
        if case.trial_date:
            pretrial_date = case.trial_date - timedelta(days=30)
            deadlines.append(Deadline(
                name="Pretrial Conference",
                date=pretrial_date,
                rule="CPLR 3401",
                description="Pretrial conference must be held before trial.",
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
            # CPLR 4404: Motion to set aside verdict (15 days)
            vacate_date = case.judgment_date + timedelta(days=15)
            deadlines.append(Deadline(
                name="Motion to Set Aside Verdict",
                date=vacate_date,
                rule="CPLR 4404",
                description="Motion to set aside verdict must be made within 15 days.",
                is_critical=True,
            ))

            # CPLR 5513: Appeal (30 days)
            appeal_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Notice of Appeal Deadline",
                date=appeal_date,
                rule="CPLR 5513",
                description="Notice of appeal must be filed within 30 days after service of judgment.",
                is_critical=True,
                notes="This deadline is jurisdictional.",
            ))

            # CPLR 5015: Motion to vacate (1 year)
            vacate_judgment = case.judgment_date + timedelta(days=365)
            deadlines.append(Deadline(
                name="Motion to Vacate Judgment",
                date=vacate_judgment,
                rule="CPLR 5015",
                description="Motion to vacate judgment may be made within 1 year.",
                is_critical=False,
            ))

        deadlines.sort(key=lambda d: d.date)
        return deadlines

    def _adjust_for_weekend(self, d: date) -> date:
        while d.weekday() >= 5:
            d += timedelta(days=1)
        return d

    def _adjust_for_holiday(self, d: date) -> date:
        while d in self.NY_HOLIDAYS_2026:
            d += timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
        return d
