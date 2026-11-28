"""Tests for the FRCP deadline calculation engine."""

import pytest
from datetime import date
from app.rules.engine import DeadlineCalculator


@pytest.fixture
def calc():
    return DeadlineCalculator()


class TestBasicDeadlines:
    def test_answer_deadline_private_defendant(self, calc):
        """Private defendant gets 21 days to answer."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
            defendant_type="private",
        )
        answer = [d for d in deadlines if d.name == "Answer Deadline"][0]
        assert answer.date == date(2026, 1, 26)  # 21 days later
        assert answer.rule == "FRCP 12(a)(1)(A)"

    def test_answer_deadline_us_government(self, calc):
        """US government gets 60 days to answer."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
            defendant_type="us_gov",
        )
        answer = [d for d in deadlines if d.name == "Answer Deadline"][0]
        assert answer.date == date(2026, 3, 6)  # 60 days later
        assert answer.rule == "FRCP 12(a)(2)"

    def test_service_of_process_deadline(self, calc):
        """Service must be completed within 90 days of filing."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
            filing_date=date(2026, 1, 1),
        )
        sop = [d for d in deadlines if d.name == "Service of Process Deadline"][0]
        assert sop.date == date(2026, 4, 1)  # 90 days from filing
        assert sop.is_critical is True

    def test_motion_to_dismiss_concurrent_with_answer(self, calc):
        """Motion to dismiss deadline matches answer deadline."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
        )
        answer = [d for d in deadlines if d.name == "Answer Deadline"][0]
        mtd = [d for d in deadlines if d.name == "Motion to Dismiss Deadline"][0]
        assert answer.date == mtd.date


class TestPostJudgmentDeadlines:
    def test_post_judgment_deadlines(self, calc):
        """Judgment triggers 28-day and 30-day deadlines."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
            judgment_date=date(2026, 6, 15),
        )
        names = [d.name for d in deadlines]
        assert "Renewed Motion for Judgment as a Matter of Law" in names
        assert "Motion for New Trial" in names
        assert "Notice of Appeal Deadline" in names

        jmols = [d for d in deadlines if d.name == "Renewed Motion for Judgment as a Matter of Law"][0]
        assert jmols.date == date(2026, 7, 13)  # 28 days after June 15

        appeal = [d for d in deadlines if d.name == "Notice of Appeal Deadline"][0]
        assert appeal.date == date(2026, 7, 15)  # 30 days after June 15

    def test_appeal_deadline_is_jurisdictional(self, calc):
        """Appeal deadline should be flagged as critical."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
            judgment_date=date(2026, 6, 15),
        )
        appeal = [d for d in deadlines if d.name == "Notice of Appeal Deadline"][0]
        assert appeal.is_critical is True


class TestTrialDeadlines:
    def test_pretrial_disclosures(self, calc):
        """Pretrial disclosures 30 days before trial."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
            trial_date=date(2026, 9, 1),
        )
        pretrial = [d for d in deadlines if d.name == "Pretrial Disclosures"][0]
        assert pretrial.date == date(2026, 8, 3)  # 30 days before Sep 1, adjusted for weekend (Aug 2 is Sunday)
        assert pretrial.is_critical is True

    def test_summary_judgment(self, calc):
        """Summary judgment 30 days after discovery close."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
            discovery_close_date=date(2026, 6, 1),
        )
        sj = [d for d in deadlines if d.name == "Summary Judgment Motion Deadline"][0]
        assert sj.date == date(2026, 7, 1)  # 30 days after June 1


class TestUrgency:
    def test_urgency_overdue(self, calc):
        """Past deadlines should be 'overdue'."""
        # Use a date far in the past
        deadlines = calc.calculate_federal_civil(
            service_date=date(2020, 1, 1),
        )
        answer = [d for d in deadlines if d.name == "Answer Deadline"][0]
        assert calc.urgency_level(answer.date) == "overdue"

    def test_days_until(self, calc):
        """Days until should return negative for past dates."""
        past = date(2020, 1, 1)
        assert calc.days_until(past) < 0


class TestSorting:
    def test_deadlines_sorted_by_date(self, calc):
        """Deadlines should be sorted chronologically."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
            filing_date=date(2026, 1, 1),
            discovery_close_date=date(2026, 6, 1),
            trial_date=date(2026, 9, 1),
            judgment_date=date(2026, 10, 1),
        )
        dates = [d.date for d in deadlines]
        assert dates == sorted(dates)

    def test_minimum_deadlines_without_optional_dates(self, calc):
        """Should return at least answer + motion to dismiss + amend pleadings."""
        deadlines = calc.calculate_federal_civil(
            service_date=date(2026, 1, 5),
        )
        assert len(deadlines) >= 3
        names = [d.name for d in deadlines]
        assert "Answer Deadline" in names
        assert "Motion to Dismiss Deadline" in names
        assert "Amend Pleadings (as of right)" in names
