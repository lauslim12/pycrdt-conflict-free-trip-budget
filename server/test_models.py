from decimal import Decimal

import pytest
from models import Budget, errors_for
from pydantic import ValidationError


def test_strings_are_validated_as_decimals() -> None:
    budget = Budget.model_validate(
        {
            "title": "Trip to Jakarta",
            "limit": "1000.00",
            "expenses": [
                {"id": "1", "label": "Flight", "amount": "500.00"},
                {"id": "2", "label": "Hotel", "amount": "400.00"},
            ],
        }
    )
    assert budget.limit == Decimal(1000)
    assert budget.expenses[0].amount == Decimal(500)
    assert budget.expenses[1].amount == Decimal(400)


def test_accurate_decimals_instead_of_floats() -> None:
    # As floats, 0.1 + 0.2 is 0.30000000000000004, which is over the limit (something that I learned)
    Budget.model_validate(
        {
            "title": "Trip to Osaka",
            "limit": "0.30",
            "expenses": [
                {"id": "1", "label": "Candy", "amount": "0.10"},
                {"id": "2", "label": "Gum", "amount": "0.20"},
            ],
        }
    )


def test_within_limit() -> None:
    budget = Budget.model_validate(
        {
            "title": "Trip to Tokyo",
            "limit": 1000,
            "expenses": [
                {"id": "1", "label": "Flight", "amount": 500},
                {"id": "2", "label": "Hotel", "amount": 400},
            ],
        }
    )
    assert budget.title == "Trip to Tokyo"
    assert budget.limit == 1000
    assert len(budget.expenses) == 2


def test_exactly_at_limit() -> None:
    # should not raise
    Budget.model_validate(
        {
            "title": "Niigata Trip",
            "limit": 1000,
            "expenses": [
                {"id": "1", "label": "Shinkansen", "amount": 500},
                {"id": "2", "label": "Hotel", "amount": 500},
            ],
        }
    )


def test_rejects_total_over_limit() -> None:
    with pytest.raises(ValidationError, match="over the limit"):
        Budget.model_validate(
            {
                "title": "Trip to Hokkaido",
                "limit": 1,
                "expenses": [{"id": "1", "label": "Flight", "amount": 100}],
            }
        )


def test_empty_expenses() -> None:
    # should not raise
    Budget.model_validate(
        {
            "title": "Trip to Fukuoka",
            "limit": 1000,
            "expenses": [],
        }
    )


def test_amount_zero_or_negative_fails() -> None:
    with pytest.raises(ValidationError, match="greater than 0"):
        Budget.model_validate(
            {
                "title": "Trip to Fukuoka",
                "limit": 1000,
                "expenses": [{"id": "1", "label": "Flight", "amount": 0}],
            }
        )

    with pytest.raises(ValidationError, match="greater than 0"):
        Budget.model_validate(
            {
                "title": "Trip to Fukuoka",
                "limit": 1000,
                "expenses": [{"id": "1", "label": "Flight", "amount": -100}],
            }
        )


def test_title_empty_or_too_long_fails() -> None:
    with pytest.raises(ValidationError, match="at least 1 character"):
        Budget.model_validate(
            {
                "title": "",
                "limit": 1000,
                "expenses": [{"id": "1", "label": "Flight", "amount": 100}],
            }
        )

    with pytest.raises(ValidationError, match="at most 40 characters"):
        Budget.model_validate(
            {
                "title": "A" * 41,
                "limit": 1000,
                "expenses": [{"id": "1", "label": "Flight", "amount": 100}],
            }
        )


def test_string_parses_to_decimal() -> None:
    # should not raise
    Budget.model_validate(
        {
            "title": "Trip to Singapore",
            "limit": "1000.00",
            "expenses": [
                {"id": "1", "label": "Flight", "amount": "500.00"},
                {"id": "2", "label": "Hotel", "amount": "400.00"},
            ],
        }
    )


def test_broken_row_hides_over_the_limit() -> None:
    with pytest.raises(ValidationError) as error:
        Budget.model_validate(
            {
                "title": "Trip to Jakarta",
                "limit": 1000,
                "expenses": [
                    {"id": "1", "label": "Flight", "amount": 0},
                    {"id": "2", "label": "", "amount": 600},
                ],
            }
        )

    assert "over the limit" not in str(error.value)


def test_errors_for_valid_budget() -> None:
    errors = errors_for(
        {
            "title": "Team trip",
            "limit": "100000",
            "expenses": [{"id": "a-1", "amount": "10000", "label": "Hotel"}],
        }
    )

    assert errors == {}


def test_errors_in_model_level() -> None:
    errors = errors_for(
        {
            "title": "Trip to Hokkaido",
            "limit": "1",
            "expenses": [{"id": "a-1", "label": "Flight", "amount": "100"}],
        }
    )

    # Over the limit is about the whole budget, so it has no field, it goes under "form"
    assert errors == {"form": "total 100 is over the limit of 1"}


def test_errors_for_a_row_are_keyed_by_expense_id() -> None:
    errors = errors_for(
        {
            "title": "Team trip",
            "limit": "100000",
            "expenses": [
                {"id": "hotel", "label": "Hotel", "amount": "60000"},
                {"id": "dinner", "label": "", "amount": "0"},
            ],
        }
    )

    # Pydantic says ("expenses", 1, ...), but a concurrent insert can move the dinner away from row 1
    assert errors == {
        "expenses.dinner.label": "String should have at least 1 character",
        "expenses.dinner.amount": "Input should be greater than 0",
    }


def test_errors_for_an_empty_draft() -> None:
    # A new room has no title or limit yet, that's a draft, not a mistake
    errors = errors_for({"expenses": []})

    assert errors == {}


def test_errors_for_an_empty_title() -> None:
    # Only a missing field is skipped, a title that someone emptied is still flagged
    errors = errors_for({"title": "", "limit": "100000", "expenses": []})

    assert errors == {"title": "String should have at least 1 character"}
