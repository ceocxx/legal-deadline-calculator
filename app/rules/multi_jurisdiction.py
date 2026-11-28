"""
Multi-jurisdiction deadline calculation engine.

Routes to the appropriate rules engine based on jurisdiction.
Supports: US (Federal), Canada (Federal), Singapore.
"""

from datetime import date
from typing import Optional, List
from enum import Enum

from app.rules.engine import DeadlineCalculator as USCalculator
from app.rules.canada import CanadaFederalDeadlineEngine, CaseInput as CanadaCaseInput, CanadianCaseType, DefendantType as CanadaDefendantType
from app.rules.singapore import SingaporeDeadlineEngine, CaseInput as SingaporeCaseInput, SingaporeCaseType, DefendantType as SingaporeDefendantType
from app.rules.california import CaliforniaDeadlineEngine, CaseInput as CaliforniaCaseInput, CaliforniaCaseType
from app.rules.newyork import NewYorkDeadlineEngine, CaseInput as NewYorkCaseInput, NewYorkCaseType
from app.rules.texas import TexasDeadlineEngine, CaseInput as TexasCaseInput, TexasCaseType
from app.rules.florida import FloridaDeadlineEngine, CaseInput as FloridaCaseInput, FloridaCaseType
from app.rules.ontario import OntarioDeadlineEngine, CaseInput as OntarioCaseInput, OntarioCaseType
from app.rules.bc import BCDeadlineEngine, CaseInput as BCCaseInput, BCCaseType


class Jurisdiction(Enum):
    US_FEDERAL = "us_federal"
    CANADA_FEDERAL = "canada_federal"
    SINGAPORE = "singapore"
    CALIFORNIA = "california"
    NEW_YORK = "new_york"
    TEXAS = "texas"
    FLORIDA = "florida"
    ONTARIO = "ontario"
    BRITISH_COLUMBIA = "british_columbia"


class MultiJurisdictionCalculator:
    """Routes deadline calculations to the appropriate jurisdiction engine."""

    def __init__(self):
        self.us_calc = USCalculator()
        self.ca_engine = CanadaFederalDeadlineEngine()
        self.sg_engine = SingaporeDeadlineEngine()
        self.ca_state_engine = CaliforniaDeadlineEngine()
        self.ny_engine = NewYorkDeadlineEngine()
        self.tx_engine = TexasDeadlineEngine()
        self.fl_engine = FloridaDeadlineEngine()
        self.on_engine = OntarioDeadlineEngine()
        self.bc_engine = BCDeadlineEngine()

    def calculate(
        self,
        jurisdiction: str,
        service_date: date,
        defendant_type: str = "private",
        filing_date: Optional[date] = None,
        discovery_close_date: Optional[date] = None,
        trial_date: Optional[date] = None,
        judgment_date: Optional[date] = None,
        hearing_date: Optional[date] = None,
    ) -> list:
        """Calculate deadlines for the specified jurisdiction."""

        if jurisdiction == "us_federal":
            return self._calculate_us(service_date, defendant_type, filing_date,
                                     discovery_close_date, trial_date, judgment_date)
        elif jurisdiction == "canada_federal":
            return self._calculate_canada(service_date, defendant_type, filing_date,
                                         discovery_close_date, trial_date, judgment_date)
        elif jurisdiction == "singapore":
            return self._calculate_singapore(service_date, defendant_type, filing_date,
                                            discovery_close_date, trial_date, judgment_date)
        elif jurisdiction == "california":
            return self._calculate_california(service_date, defendant_type, filing_date,
                                             discovery_close_date, trial_date, judgment_date,
                                             hearing_date)
        elif jurisdiction == "new_york":
            return self._calculate_newyork(service_date, defendant_type, filing_date,
                                          discovery_close_date, trial_date, judgment_date)
        elif jurisdiction == "texas":
            return self._calculate_texas(service_date, defendant_type, filing_date,
                                        discovery_close_date, trial_date, judgment_date)
        elif jurisdiction == "florida":
            return self._calculate_florida(service_date, defendant_type, filing_date,
                                          discovery_close_date, trial_date, judgment_date)
        elif jurisdiction == "ontario":
            return self._calculate_ontario(service_date, defendant_type, filing_date,
                                          discovery_close_date, trial_date, judgment_date)
        elif jurisdiction == "british_columbia":
            return self._calculate_bc(service_date, defendant_type, filing_date,
                                      discovery_close_date, trial_date, judgment_date)
        else:
            raise ValueError(f"Unknown jurisdiction: {jurisdiction}")

    def _calculate_us(self, service_date, defendant_type, filing_date,
                      discovery_close_date, trial_date, judgment_date):
        return self.us_calc.calculate_federal_civil(
            service_date=service_date,
            defendant_type=defendant_type,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
        )

    def _calculate_canada(self, service_date, defendant_type, filing_date,
                          discovery_close_date, trial_date, judgment_date):
        dt_map = {
            "private": CanadaDefendantType.PRIVATE,
            "crown": CanadaDefendantType.CROWN,
            "ag": CanadaDefendantType.ATTORNEY_GENERAL,
        }
        defendant = dt_map.get(defendant_type, CanadaDefendantType.PRIVATE)

        case = CanadaCaseInput(
            case_type=CanadianCaseType.CIVIL,
            defendant_type=defendant,
            service_date=service_date,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
        )

        deadlines = self.ca_engine.calculate(case)

        # Apply weekend/holiday adjustments
        for d in deadlines:
            d.date = self.ca_engine._adjust_for_weekend(d.date)
            d.date = self.ca_engine._adjust_for_holiday(d.date)

        return deadlines

    def _calculate_singapore(self, service_date, defendant_type, filing_date,
                             discovery_close_date, trial_date, judgment_date):
        dt_map = {
            "private": SingaporeDefendantType.PRIVATE,
            "government": SingaporeDefendantType.GOVERNMENT,
        }
        defendant = dt_map.get(defendant_type, SingaporeDefendantType.PRIVATE)

        case = SingaporeCaseInput(
            case_type=SingaporeCaseType.CIVIL,
            defendant_type=defendant,
            service_date=service_date,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
        )

        deadlines = self.sg_engine.calculate(case)

        # Apply weekend/holiday adjustments
        for d in deadlines:
            d.date = self.sg_engine._adjust_for_weekend(d.date)
            d.date = self.sg_engine._adjust_for_holiday(d.date)

        return deadlines

    def _calculate_california(self, service_date, defendant_type, filing_date,
                             discovery_close_date, trial_date, judgment_date,
                             hearing_date):
        from app.rules.california import CaliforniaCaseType
        case = CaliforniaCaseInput(
            case_type=CaliforniaCaseType.CIVIL,
            service_date=service_date,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
            hearing_date=hearing_date,
        )
        deadlines = self.ca_state_engine.calculate(case)
        for d in deadlines:
            d.date = self.ca_state_engine._adjust_for_weekend(d.date)
            d.date = self.ca_state_engine._adjust_for_holiday(d.date)
        return deadlines

    def _calculate_newyork(self, service_date, defendant_type, filing_date,
                          discovery_close_date, trial_date, judgment_date):
        from app.rules.newyork import NewYorkCaseType
        case = NewYorkCaseInput(
            case_type=NewYorkCaseType.CIVIL,
            service_date=service_date,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
        )
        deadlines = self.ny_engine.calculate(case)
        for d in deadlines:
            d.date = self.ny_engine._adjust_for_weekend(d.date)
            d.date = self.ny_engine._adjust_for_holiday(d.date)
        return deadlines

    def _calculate_texas(self, service_date, defendant_type, filing_date,
                        discovery_close_date, trial_date, judgment_date):
        from app.rules.texas import TexasCaseType
        case = TexasCaseInput(
            case_type=TexasCaseType.CIVIL,
            service_date=service_date,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
        )
        deadlines = self.tx_engine.calculate(case)
        for d in deadlines:
            d.date = self.tx_engine._adjust_for_weekend(d.date)
            d.date = self.tx_engine._adjust_for_holiday(d.date)
        return deadlines

    def _calculate_florida(self, service_date, defendant_type, filing_date,
                          discovery_close_date, trial_date, judgment_date):
        from app.rules.florida import FloridaCaseType
        case = FloridaCaseInput(
            case_type=FloridaCaseType.CIVIL,
            service_date=service_date,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
        )
        deadlines = self.fl_engine.calculate(case)
        for d in deadlines:
            d.date = self.fl_engine._adjust_for_weekend(d.date)
            d.date = self.fl_engine._adjust_for_holiday(d.date)
        return deadlines

    def _calculate_ontario(self, service_date, defendant_type, filing_date,
                          discovery_close_date, trial_date, judgment_date):
        from app.rules.ontario import OntarioCaseType
        case = OntarioCaseInput(
            case_type=OntarioCaseType.CIVIL,
            service_date=service_date,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
        )
        deadlines = self.on_engine.calculate(case)
        for d in deadlines:
            d.date = self.on_engine._adjust_for_weekend(d.date)
            d.date = self.on_engine._adjust_for_holiday(d.date)
        return deadlines

    def _calculate_bc(self, service_date, defendant_type, filing_date,
                      discovery_close_date, trial_date, judgment_date):
        from app.rules.bc import BCCaseType
        case = BCCaseInput(
            case_type=BCCaseType.CIVIL,
            service_date=service_date,
            filing_date=filing_date,
            discovery_close_date=discovery_close_date,
            trial_date=trial_date,
            judgment_date=judgment_date,
        )
        deadlines = self.bc_engine.calculate(case)
        for d in deadlines:
            d.date = self.bc_engine._adjust_for_weekend(d.date)
            d.date = self.bc_engine._adjust_for_holiday(d.date)
        return deadlines

    def days_until(self, deadline_date: date) -> int:
        return (deadline_date - date.today()).days

    def urgency_level(self, deadline_date: date) -> str:
        days = self.days_until(deadline_date)
        if days < 0:
            return "overdue"
        elif days <= 7:
            return "critical"
        elif days <= 30:
            return "warning"
        else:
            return "normal"
