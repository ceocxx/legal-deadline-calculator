"""
Deadline calculation engine.

Wraps the FRCP rules and provides a clean interface for the web app.
Handles date adjustments (weekends, holidays) and stores results.
"""

from datetime import date, timedelta
from typing import Optional
from .frpc import FRCPDeadlineEngine, CaseInput, CaseType, DefendantType, Deadline


class DeadlineCalculator:
    """Main entry point for deadline calculations."""

    def __init__(self):
        self.engine = FRCPDeadlineEngine()

    def calculate_federal_civil(
        self,
        service_date: date,
        defendant_type: str = "private",
        filing_date: Optional[date] = None,
        discovery_close_date: Optional[date] = None,
        trial_date: Optional[date] = None,
        judgment_date: Optional[date] = None,
    ) -> list[Deadline]:
        """Calculate all federal civil deadlines."""

        # Map string to enum
        dt_map = {
            "private": DefendantType.PRIVATE,
            "us_gov": DefendantType.US_GOVERNMENT,
            "officer": DefendantType.OFFICER_AGENT,
        }
        defendant = dt_map.get(defendant_type, DefendantType.PRIVATE)

        case = CaseInput(
            case_type=CaseType.CIVIL,
            defendant_type=defendant,
            service_date=service_date,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
        )

        deadlines = self.engine.calculate(case)

        # Apply weekend/holiday adjustments
        for d in deadlines:
            d.date = self.engine._adjust_for_weekend(d.date)
            d.date = self.engine._adjust_for_holiday(d.date)

        return deadlines

    def days_until(self, deadline_date: date) -> int:
        """Days from today until deadline. Negative = past due."""
        return (deadline_date - date.today()).days

    def urgency_level(self, deadline_date: date) -> str:
        """Return urgency level for UI coloring."""
        days = self.days_until(deadline_date)
        if days < 0:
            return "overdue"
        elif days <= 7:
            return "critical"
        elif days <= 30:
            return "warning"
        else:
            return "normal"
