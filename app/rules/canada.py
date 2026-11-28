"""
Canadian Federal Court deadline rules.

Implements the Federal Courts Rules (SOR/98-106) for the Federal Court
and Federal Court of Appeal of Canada.

Rules implemented:
- Rule 147: Service of originating document (30 days for personal service)
- Rule 204: Response to application (30 days)
- Rule 208: Motion for summary judgment
- Rule 337: Appeal (30 days from judgment)
- Rule 400: Costs
- Rule 68: Amendment of pleadings
- Rule 369: Motion deadlines
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class CanadianCaseType(Enum):
    CIVIL = "civil"
    IMMIGRATION = "immigration"
    JUDICIAL_REVIEW = "judicial_review"
    INTELLECTUAL_PROPERTY = "intellectual_property"
    ADMIRALTY = "admiralty"


class DefendantType(Enum):
    PRIVATE = "private"
    CROWN = "crown"          # Government of Canada (60 days)
    ATTORNEY_GENERAL = "ag"  # Attorney General (60 days)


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
    case_type: CanadianCaseType
    defendant_type: DefendantType
    service_date: date
    filing_date: Optional[date] = None
    discovery_close_date: Optional[date] = None
    trial_date: Optional[date] = None
    judgment_date: Optional[date] = None


class CanadaFederalDeadlineEngine:
    """
    Federal Courts Rules (SOR/98-106) deadline calculator.
    Covers Federal Court and Federal Court of Appeal.
    """

    # Canadian federal holidays
    CANADIAN_HOLIDAYS_2026 = {
        date(2026, 1, 1),   # New Year's Day
        date(2026, 4, 3),   # Good Friday
        date(2026, 5, 18),  # Victoria Day
        date(2026, 7, 1),   # Canada Day
        date(2026, 8, 3),   # Civic Holiday
        date(2026, 9, 7),   # Labour Day
        date(2026, 10, 12), # Thanksgiving
        date(2026, 11, 11), # Remembrance Day
        date(2026, 12, 25), # Christmas Day
        date(2026, 12, 26), # Boxing Day
    }

    def calculate(self, case: CaseInput) -> list[Deadline]:
        deadlines = []

        # Rule 147: Service of originating document
        # 30 days for personal service, 60 days for Crown
        if case.filing_date:
            if case.defendant_type in (DefendantType.CROWN, DefendantType.ATTORNEY_GENERAL):
                service_days = 60
            else:
                service_days = 30
            service_deadline = case.filing_date + timedelta(days=service_days)
            deadlines.append(Deadline(
                name="Service of Originating Document",
                date=service_deadline,
                rule="FCR 147",
                description=f"Plaintiff must serve defendant within {service_days} days of filing.",
                is_critical=True,
                notes="Court may extend for special circumstances.",
            ))

        # Rule 204: Response to application
        # 30 days for private defendants, 60 days for Crown/AG
        if case.defendant_type in (DefendantType.CROWN, DefendantType.ATTORNEY_GENERAL):
            response_days = 60
            rule = "FCR 204(2)"
        else:
            response_days = 30
            rule = "FCR 204(1)"

        response_date = case.service_date + timedelta(days=response_days)
        deadlines.append(Deadline(
            name="Response to Application",
            date=response_date,
            rule=rule,
            description=f"Defendant must file response within {response_days} days of service.",
            is_critical=True,
            notes="Failure to respond may result in default judgment.",
        ))

        # Rule 68: Amendment of pleadings - 30 days after service of response
        amend_date = response_date + timedelta(days=30)
        deadlines.append(Deadline(
            name="Amend Pleadings (as of right)",
            date=amend_date,
            rule="FCR 68",
            description="Party may amend once as of right within 30 days after service of response.",
            is_critical=False,
            notes="After this deadline, leave of court required.",
        ))

        # Rule 208: Motion for summary judgment
        if case.discovery_close_date:
            sj_date = case.discovery_close_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Summary Judgment Motion Deadline",
                date=sj_date,
                rule="FCR 208",
                description="Motion for summary judgment may be filed until 30 days after close of discovery.",
                is_critical=False,
                notes="Court may set different deadline in scheduling order.",
            ))

        # Rule 208: Cross-motion response
        if case.discovery_close_date:
            cross_date = case.discovery_close_date + timedelta(days=45)
            deadlines.append(Deadline(
                name="Cross-Motion Response Deadline",
                date=cross_date,
                rule="FCR 208(3)",
                description="Response to cross-motion for summary judgment.",
                is_critical=False,
            ))

        # Pretrial: 30 days before trial
        if case.trial_date:
            pretrial_date = case.trial_date - timedelta(days=30)
            deadlines.append(Deadline(
                name="Pretrial Conference",
                date=pretrial_date,
                rule="FCR 263",
                description="Pretrial conference must be held at least 30 days before trial.",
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
            # Rule 337: Appeal - 30 days
            appeal_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Notice of Appeal Deadline",
                date=appeal_date,
                rule="FCR 337",
                description="Notice of appeal must be filed within 30 days after judgment.",
                is_critical=True,
                notes="This deadline is jurisdictional and cannot be extended.",
            ))

            # Rule 400: Motion for reconsideration - 10 days
            reconsider_date = case.judgment_date + timedelta(days=10)
            deadlines.append(Deadline(
                name="Motion for Reconsideration",
                date=reconsider_date,
                rule="FCR 400",
                description="Motion for reconsideration must be filed within 10 days after judgment.",
                is_critical=True,
                notes="Strict deadline.",
            ))

            # Rule 400: Bill of costs - 30 days
            costs_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Bill of Costs Deadline",
                date=costs_date,
                rule="FCR 400(3)",
                description="Bill of costs must be filed within 30 days after judgment.",
                is_critical=False,
            ))

        deadlines.sort(key=lambda d: d.date)
        return deadlines

    def _adjust_for_weekend(self, d: date) -> date:
        while d.weekday() >= 5:
            d += timedelta(days=1)
        return d

    def _adjust_for_holiday(self, d: date) -> date:
        while d in self.CANADIAN_HOLIDAYS_2026:
            d += timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
        return d
