"""
State court rules — California (CCP).

Implements California Code of Civil Procedure deadlines.
California has unique rules including:
- CCP 412.20: Service of process (60 days)
- CCP 430.40: Motion to dismiss (30 days)
- CCP 437c: Summary judgment (various)
- CCP 1005: Motion deadlines (16 court days)
- CCP 904.1: Appeal (60 days)
- CCP 1013: Service extensions (5 days mail, 2 days electronic)
- CCP 2016.060: Discovery cutoff (rolls toward trial)
"""

from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum
from typing import Optional


class CaliforniaCaseType(Enum):
    CIVIL = "civil"
    UNLIMITED = "unlimited"
    LIMITED = "limited"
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
    case_type: CaliforniaCaseType
    service_date: date
    filing_date: Optional[date] = None
    discovery_close_date: Optional[date] = None
    trial_date: Optional[date] = None
    judgment_date: Optional[date] = None
    hearing_date: Optional[date] = None


class CaliforniaDeadlineEngine:
    """California Code of Civil Procedure deadline calculator."""

    CALIFORNIA_HOLIDAYS_2026 = {
        date(2026, 1, 1), date(2026, 2, 16), date(2026, 3, 31),
        date(2026, 5, 25), date(2026, 7, 3), date(2026, 9, 7),
        date(2026, 11, 26), date(2026, 12, 25),
    }

    def calculate(self, case: CaseInput) -> list[Deadline]:
        deadlines = []

        # CCP 412.20: Service of process (60 days from filing)
        if case.filing_date:
            service_deadline = case.filing_date + timedelta(days=60)
            deadlines.append(Deadline(
                name="Service of Process Deadline",
                date=service_deadline,
                rule="CCP 412.20",
                description="Plaintiff must serve defendant within 60 days of filing.",
                is_critical=True,
                notes="Court may extend for good cause.",
            ))

        # CCP 430.40: Motion to dismiss / demurrer (30 days)
        mtd_date = case.service_date + timedelta(days=30)
        deadlines.append(Deadline(
            name="Motion to Dismiss / Demurrer Deadline",
            date=mtd_date,
            rule="CCP 430.40",
            description="Motion to dismiss or demurrer must be filed within 30 days of service.",
            is_critical=True,
            notes="Alternatively, defendant may file answer.",
        ))

        # CCP 432.10: Answer (30 days)
        answer_date = case.service_date + timedelta(days=30)
        deadlines.append(Deadline(
            name="Answer Deadline",
            date=answer_date,
            rule="CCP 432.10",
            description="Defendant must file answer within 30 days of service.",
            is_critical=True,
            notes="If defendant files demurrer, answer due 10 days after ruling.",
        ))

        # CCP 472: Amendment of pleadings (as of right, 30 days)
        amend_date = answer_date + timedelta(days=30)
        deadlines.append(Deadline(
            name="Amend Pleadings (as of right)",
            date=amend_date,
            rule="CCP 472",
            description="Party may amend once as of right within 30 days after answer.",
            is_critical=False,
            notes="After this, leave of court required.",
        ))

        # CCP 437c: Summary judgment (various)
        if case.discovery_close_date:
            sj_date = case.discovery_close_date + timedelta(days=30)
            deadlines.append(Deadline(
                name="Summary Judgment Motion Deadline",
                date=sj_date,
                rule="CCP 437c",
                description="Motion for summary judgment may be filed until 30 days after close of discovery.",
                is_critical=False,
                notes="Court may set different deadline in scheduling order.",
            ))

        # CCP 2016.060: Discovery cutoff (rolls toward trial)
        if case.trial_date:
            discovery_cutoff = case.trial_date - timedelta(days=30)
            deadlines.append(Deadline(
                name="Discovery Cutoff",
                date=discovery_cutoff,
                rule="CCP 2016.060",
                description="All discovery must be completed 30 days before trial.",
                is_critical=True,
                notes="CCP 2016.060 extends to next court day closer to trial if deadline falls on closed day.",
            ))

            # CCP 2034.210: Expert witness disclosure (50 days before trial)
            expert_date = case.trial_date - timedelta(days=50)
            deadlines.append(Deadline(
                name="Expert Witness Disclosure",
                date=expert_date,
                rule="CCP 2034.210",
                description="Expert witness list must be exchanged 50 days before trial.",
                is_critical=True,
            ))

            # Pretrial: 30 days before trial
            pretrial_date = case.trial_date - timedelta(days=30)
            deadlines.append(Deadline(
                name="Pretrial Conference",
                date=pretrial_date,
                rule="CCP 575",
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

        # CCP 1005: Motion deadlines (16 court days before hearing)
        if case.hearing_date:
            motion_date = case.hearing_date - timedelta(days=22)  # 16 court days ≈ 22 calendar days
            deadlines.append(Deadline(
                name="Motion Filing Deadline",
                date=motion_date,
                rule="CCP 1005",
                description="Motion must be filed 16 court days before hearing.",
                is_critical=True,
                notes="Opposition due 9 court days before hearing. Reply due 5 court days before.",
            ))

        # Post-judgment deadlines
        if case.judgment_date:
            # CCP 659: Motion for new trial (15 days)
            new_trial_date = case.judgment_date + timedelta(days=15)
            deadlines.append(Deadline(
                name="Motion for New Trial",
                date=new_trial_date,
                rule="CCP 659",
                description="Motion for new trial must be filed within 15 days after judgment.",
                is_critical=True,
                notes="Strict deadline.",
            ))

            # CCP 663: Motion to vacate judgment (15 days)
            vacate_date = case.judgment_date + timedelta(days=15)
            deadlines.append(Deadline(
                name="Motion to Vacate Judgment",
                date=vacate_date,
                rule="CCP 663",
                description="Motion to vacate judgment must be filed within 15 days.",
                is_critical=True,
            ))

            # Appeal: 60 days (CCP 904.1)
            appeal_date = case.judgment_date + timedelta(days=60)
            deadlines.append(Deadline(
                name="Notice of Appeal Deadline",
                date=appeal_date,
                rule="CCP 904.1",
                description="Notice of appeal must be filed within 60 days after judgment.",
                is_critical=True,
                notes="This deadline is jurisdictional and cannot be extended.",
            ))

        deadlines.sort(key=lambda d: d.date)
        return deadlines

    def _adjust_for_weekend(self, d: date) -> date:
        while d.weekday() >= 5:
            d += timedelta(days=1)
        return d

    def _adjust_for_holiday(self, d: date) -> date:
        while d in self.CALIFORNIA_HOLIDAYS_2026:
            d += timedelta(days=1)
            while d.weekday() >= 5:
                d += timedelta(days=1)
        return d
