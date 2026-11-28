"""
Singapore Rules of Court deadline rules.

Implements the Rules of Court 2021 (ROC 2021) for the Supreme Court
and State Courts of Singapore.

Rules implemented:
- Order 6 Rule 7: Service of documents
- Order 18 Rule 2: Defence (14 days)
- Order 14 Rule 1: Summary judgment
- Order 57 Rule 4: Appeal (28 days)
- Order 59: Costs
- Order 20 Rule 5: Amendment of pleadings
- Order 34: Pre-trial conference
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class SingaporeCaseType(Enum):
    CIVIL = "civil"
    COMMERCIAL = "commercial"
    FAMILY = "family"
    EMPLOYMENT = "employment"
    INTELLECTUAL_PROPERTY = "intellectual_property"


class DefendantType(Enum):
    PRIVATE = "private"
    GOVERNMENT = "government"  # Government of Singapore (extended deadlines)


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
    case_type: SingaporeCaseType
    defendant_type: DefendantType
    service_date: date
    filing_date: Optional[date] = None
    discovery_close_date: Optional[date] = None
    trial_date: Optional[date] = None
    judgment_date: Optional[date] = None


class SingaporeDeadlineEngine:
    """
    Rules of Court 2021 (ROC 2021) deadline calculator.
    Covers Supreme Court and State Courts of Singapore.
    """

    # Singapore public holidays
    SINGAPORE_HOLIDAYS_2026 = {
        date(2026, 1, 1),   # New Year's Day
        date(2026, 2, 17),  # Chinese New Year
        date(2026, 2, 18),  # Chinese New Year
        date(2026, 4, 3),   # Good Friday
        date(2026, 5, 1),   # Labour Day
        date(2026, 5, 26),  # Hari Raya Puasa
        date(2026, 5, 31),  # Vesak Day
        date(2026, 6, 1),   # Vesak Day (observed)
        date(2026, 8, 9),   # National Day
        date(2026, 8, 10),  # National Day (observed)
        date(2026, 10, 27), # Deepavali
        date(2026, 12, 25), # Christmas Day
    }

    def calculate(self, case: CaseInput) -> list[Deadline]:
        deadlines = []

        # Order 6 Rule 7: Service of originating process
        # 14 days for personal service (within Singapore)
        if case.filing_date:
            service_deadline = case.filing_date + timedelta(days=14)
            deadlines.append(Deadline(
                name="Service of Originating Process",
                date=service_deadline,
                rule="ROC 2021 O6 r7",
                description="Plaintiff must serve defendant within 14 days of filing.",
                is_critical=True,
                notes="Court may extend for good reason. Service outside Singapore requires leave.",
            ))

        # Order 18 Rule 2: Defence
        # 14 days after service of statement of claim
        if case.defendant_type == DefendantType.GOVERNMENT:
            defence_days = 28
            rule = "ROC 2021 O18 r2(2)"
        else:
            defence_days = 14
            rule = "ROC 2021 O18 r2(1)"

        defence_date = case.service_date + timedelta(days=defence_days)
        deadlines.append(Deadline(
            name="Defence Filing Deadline",
            date=defence_date,
            rule=rule,
            description=f"Defendant must file defence within {defence_days} days of service.",
            is_critical=True,
            notes="Failure to file defence may result in default judgment.",
        ))

        # Order 18 Rule 2: Reply
        # 14 days after service of defence
        reply_date = defence_date + timedelta(days=14)
        deadlines.append(Deadline(
            name="Reply Filing Deadline",
            date=reply_date,
            rule="ROC 2021 O18 r3",
            description="Plaintiff must file reply within 14 days of service of defence.",
            is_critical=False,
        ))

        # Order 20 Rule 5: Amendment of pleadings
        # 14 days after service of defence (as of right)
        amend_date = defence_date + timedelta(days=14)
        deadlines.append(Deadline(
            name="Amend Pleadings (as of right)",
            date=amend_date,
            rule="ROC 2021 O20 r5",
            description="Party may amend once as of right within 14 days after service of defence.",
            is_critical=False,
            notes="After this deadline, leave of court required.",
        ))

        # Order 14 Rule 1: Summary judgment
        if case.discovery_close_date:
            sj_date = case.discovery_close_date + timedelta(days=14)
            deadlines.append(Deadline(
                name="Summary Judgment Application",
                date=sj_date,
                rule="ROC 2021 O14 r1",
                description="Application for summary judgment may be made until 14 days after close of discovery.",
                is_critical=False,
                notes="Court may set different deadline.",
            ))

        # Order 34: Pre-trial conference
        if case.trial_date:
            ptc_date = case.trial_date - timedelta(days=14)
            deadlines.append(Deadline(
                name="Pre-Trial Conference",
                date=ptc_date,
                rule="ROC 2021 O34",
                description="Pre-trial conference must be held at least 14 days before trial.",
                is_critical=True,
            ))

            deadlines.append(Deadline(
                name="Trial Date",
                date=case.trial_date,
                rule="Court Scheduling Order",
                description="Scheduled trial date.",
                is_critical=True,
            ))

        # Post-judgment deadlines
        if case.judgment_date:
            # Order 57 Rule 4: Appeal - 28 days
            appeal_date = case.judgment_date + timedelta(days=28)
            deadlines.append(Deadline(
                name="Notice of Appeal Deadline",
                date=appeal_date,
                rule="ROC 2021 O57 r4",
                description="Notice of appeal must be filed within 28 days after judgment.",
                is_critical=True,
                notes="This deadline is jurisdictional and cannot be extended.",
            ))

            # Order 59: Bill of costs - 14 days
            costs_date = case.judgment_date + timedelta(days=14)
            deadlines.append(Deadline(
                name="Bill of Costs Deadline",
                date=costs_date,
                rule="ROC 2021 O59 r19",
                description="Bill of costs must be filed within 14 days after judgment.",
                is_critical=False,
            ))

            # Order 59: Taxation of costs - 14 days
            taxation_date = case.judgment_date + timedelta(days=14)
            deadlines.append(Deadline(
                name="Taxation of Costs",
                date=taxation_date,
                rule="ROC 2021 O59 r27",
                description="Application for taxation of costs within 14 days.",
                is_critical=False,
            ))

        deadlines.sort(key=lambda d: d.date)
        return deadlines

    def _adjust_for_weekend(self, d: date) -> date:
        while d.weekday() >= 5:
            d += timedelta(days=1)
        return d

    def _adjust_for_holiday(self, d: date) -> date:
        while d in self.SINGAPORE_HOLIDAYS_2026:
            d += timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
        return d
