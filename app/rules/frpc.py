from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class CaseType(Enum):
    CIVIL = "civil"
    EMPLOYMENT = "employment"
    CIVIL_RIGHTS = "civil_rights"
    CONTRACT = "contract"
    TORT = "tort"
    IP = "intellectual_property"


class DefendantType(Enum):
    PRIVATE = "private"          # 21 days to answer
    US_GOVERNMENT = "us_gov"     # 60 days to answer
    OFFICER_AGENT = "officer"    # 60 days to answer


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
    case_type: CaseType
    defendant_type: DefendantType
    service_date: date              # Date defendant was served
    filing_date: Optional[date] = None
    discovery_close_date: Optional[date] = None
    trial_date: Optional[date] = None
    judgment_date: Optional[date] = None


class FRCPDeadlineEngine:
    """
    Federal Rules of Civil Procedure deadline calculator.
    Implements the core deadlines for federal civil cases.

    Rules implemented:
    - Rule 4(m): Service of process (90 days)
    - Rule 12(a)(1)(A): Answer (21 days)
    - Rule 12(a)(2): Answer (US defendant, 60 days)
    - Rule 12(b): Motion to dismiss (21 days, concurrent with answer)
    - Rule 15(a)(1): Amend pleadings (21 days after responsive pleading)
    - Rule 26(a)(3): Pretrial disclosures (30 days before trial)
    - Rule 50(b): Renewed JMOL (28 days after judgment)
    - Rule 56(b): Summary judgment (30 days after close of discovery)
    - Rule 59(b): New trial motion (28 days after judgment)
    - FRAP 4(a)(1)(A): Appeal (30 days after judgment)
    """

    # Federal holidays (approximate — real implementation should use
    # a proper holiday calendar library)
    FEDERAL_HOLIDAYS_2026 = {
        date(2026, 1, 1),   # New Year's Day
        date(2026, 1, 19),  # MLK Day
        date(2026, 2, 16),  # Presidents Day
        date(2026, 5, 25),  # Memorial Day
        date(2026, 6, 19),  # Juneteenth
        date(2026, 7, 3),   # Independence Day (observed)
        date(2026, 9, 7),   # Labor Day
        date(2026, 10, 12), # Columbus Day
        date(2026, 11, 11), # Veterans Day
        date(2026, 11, 26), # Thanksgiving
        date(2026, 12, 25), # Christmas
    }

    def calculate(self, case: CaseInput) -> list[Deadline]:
        deadlines = []

        # Rule 4(m): Service of process — 90 days from filing
        if case.filing_date:
            service_deadline = case.filing_date + timedelta(days=90)
            deadlines.append(Deadline(
                name="Service of Process Deadline",
                date=service_deadline,
                rule="FRCP 4(m)",
                description="Plaintiff must serve defendant within 90 days of filing. "
                            "Failure may result in dismissal without prejudice.",
                is_critical=True,
                notes="Court may extend for good cause shown.",
            ))

        # Rule 12(a): Answer deadline
        if case.defendant_type == DefendantType.US_GOVERNMENT:
            answer_days = 60
            rule = "FRCP 12(a)(2)"
        elif case.defendant_type == DefendantType.OFFICER_AGENT:
            answer_days = 60
            rule = "FRCP 12(a)(2)"
        else:
            answer_days = 21
            rule = "FRCP 12(a)(1)(A)"

        answer_date = case.service_date + timedelta(days=answer_days)
        deadlines.append(Deadline(
            name="Answer Deadline",
            date=answer_date,
            rule=rule,
            description=f"Defendant must file answer within {answer_days} days of service.",
            is_critical=True,
            notes="If defendant waives service, deadline extends to 60 days (Rule 12(a)(1)(A)(ii)).",
        ))

        # Rule 12(b): Motion to dismiss — concurrent with answer
        deadlines.append(Deadline(
            name="Motion to Dismiss Deadline",
            date=answer_date,
            rule="FRCP 12(b)",
            description="Motion to dismiss must be filed before or with the answer. "
                        "Same deadline as answer.",
            is_critical=False,
            notes="Alternatively, defendant may file a pre-answer motion to dismiss.",
        ))

        # Rule 15(a)(1): Amend pleadings — 21 days after responsive pleading
        amend_date = answer_date + timedelta(days=21)
        deadlines.append(Deadline(
            name="Amend Pleadings (as of right)",
            date=amend_date,
            rule="FRCP 15(a)(1)",
            description="Party may amend once as of right within 21 days after serving "
                        "a responsive pleading or motion.",
            is_critical=False,
            notes="After this deadline, leave of court required.",
        ))

        # Rule 56(b): Summary judgment — 30 days after close of discovery
        if case.discovery_close_date:
            sj_date = case.discovery_close_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Summary Judgment Motion Deadline",
                date=sj_date,
                rule="FRCP 56(b)",
                description="Motion for summary judgment may be filed until 30 days "
                            "after close of all discovery.",
                is_critical=False,
                notes="Court may set different deadline in scheduling order.",
            ))

        # Rule 26(a)(3): Pretrial disclosures — 30 days before trial
        if case.trial_date:
            pretrial_date = case.trial_date - timedelta(days=30)
            deadlines.append(Deadline(
                name="Pretrial Disclosures",
                date=pretrial_date,
                rule="FRCP 26(a)(3)",
                description="Parties must disclose witness and exhibit lists "
                            "at least 30 days before trial.",
                is_critical=True,
                notes="Failure to disclose may result in exclusion of evidence.",
            ))

            # Trial date itself
            deadlines.append(Deadline(
                name="Trial Date",
                date=case.trial_date,
                rule="Court Scheduling Order",
                description="Scheduled trial date.",
                is_critical=True,
            ))

        # Post-judgment deadlines
        if case.judgment_date:
            # Rule 50(b): Renewed JMOL — 28 days
            jmols_date = case.judgment_date + timedelta(days=28)
            deadlines.append(Deadline(
                name="Renewed Motion for Judgment as a Matter of Law",
                date=jmols_date,
                rule="FRCP 50(b)",
                description="Motion for renewed JMOL must be filed within 28 days "
                            "after entry of judgment.",
                is_critical=True,
                notes="Strict deadline — no extensions permitted.",
            ))

            # Rule 59(b): Motion for new trial — 28 days
            new_trial_date = case.judgment_date + timedelta(days=28)
            deadlines.append(Deadline(
                name="Motion for New Trial",
                date=new_trial_date,
                rule="FRCP 59(b)",
                description="Motion for new trial must be filed within 28 days "
                            "after entry of judgment.",
                is_critical=True,
                notes="Strict deadline — no extensions permitted.",
            ))

            # FRAP 4(a)(1)(A): Appeal — 30 days
            appeal_date = case.judgment_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Notice of Appeal Deadline",
                date=appeal_date,
                rule="FRAP 4(a)(1)(A)",
                description="Notice of appeal must be filed within 30 days "
                            "after entry of judgment.",
                is_critical=True,
                notes="This deadline is jurisdictional and cannot be extended.",
            ))

        # Sort by date
        deadlines.sort(key=lambda d: d.date)
        return deadlines

    def _adjust_for_weekend(self, d: date) -> date:
        """If deadline falls on weekend, extend to next business day."""
        while d.weekday() >= 5:  # Saturday=5, Sunday=6
            d += timedelta(days=1)
        return d

    def _adjust_for_holiday(self, d: date) -> date:
        """If deadline falls on federal holiday, extend to next business day."""
        while d in self.FEDERAL_HOLIDAYS_2026:
            d += timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
        return d
