import pytest
from models import Budget, values_of
from pycrdt import Array, Doc, Map
from pydantic import ValidationError


def send(sender: Doc, receiver: Doc) -> None:
    """Receiver gets every edit the sender has that it doesn't. How I read this: `receiver` shows a summary of their state (`get_state`),
    `sender` copies over the entries that `receiver` doesn't have yet (`get_update`), and `receiver` pastes that particular update (`apply_update`)."""
    receiver.apply_update(sender.get_update(receiver.get_state()))


def test_values_of_is_getting_the_right_properties() -> None:
    a = Doc()
    a_budget = a.get("budget", type=Map)
    a_expenses = a.get("expenses", type=Array)
    a_budget["title"] = "My Trip"
    a_budget["limit"] = "500"
    a_expenses.append({"id": "1", "amount": "100", "label": "Thrifting"})

    item = values_of(a)
    assert item["title"] == "My Trip"
    assert item["limit"] == "500"
    assert len(item["expenses"]) == 1
    assert item["expenses"][0] == {"id": "1", "amount": "100", "label": "Thrifting"}


def test_sync() -> None:
    a = Doc()
    b = Doc()
    a_budget = a.get("budget", type=Map)
    a_expenses = a.get("expenses", type=Array)
    b_budget = b.get("budget", type=Map)
    b_expenses = b.get("expenses", type=Array)

    a_budget["title"] = "Trip to Tokyo"
    a_expenses.append({"id": "1", "amount": "1000", "label": "Shinagawa Prince Hotel"})
    send(a, b)

    assert a_budget.to_py() == b_budget.to_py()
    assert a_expenses.to_py() == b_expenses.to_py()


def test_map_later_edit_wins() -> None:
    a = Doc()
    b = Doc()
    a_budget = a.get("budget", type=Map)
    b_budget = b.get("budget", type=Map)

    # B should always see `Trip A`
    a_budget["title"] = "Trip A"
    send(a, b)
    assert b_budget["title"] == "Trip A"

    # B renames it.
    b_budget["title"] = "Trip B"
    send(b, a)
    assert a_budget["title"] == "Trip B"
    assert b_budget["title"] == "Trip B"


def test_map_picks_one_winner() -> None:
    a = Doc()
    b = Doc()
    a_budget = a.get("budget", type=Map)
    b_budget = b.get("budget", type=Map)

    # Shared start: A names the trip, and B syncs, so both have "Team trip".
    a_budget["title"] = "Team trip"
    send(a, b)
    assert b_budget["title"] == "Team trip"

    # Now, both of them are "offline" meaning that each renames without seeing each other.
    a_budget["title"] = "Trip A"
    b_budget["title"] = "Trip B"

    # Both reconnect, the winner is random, but both agree.
    send(a, b)
    send(b, a)

    assert a_budget["title"] == b_budget["title"]
    assert a_budget["title"] in ("Trip A", "Trip B")


def test_array_keeps_every_insert() -> None:
    a = Doc()
    b = Doc()
    a_array = a.get("expenses", type=Array)
    b_array = b.get("expenses", type=Array)

    # We add the items on the list while offline. A adds two while B adds one. After this, both should have 3 expenses in the same order.
    a_array.append({"id": "a-1", "amount": "199", "label": "Train"})
    a_array.append({"id": "a-2", "amount": "160", "label": "Warm Ocha"})
    b_array.append({"id": "b-1", "amount": "460", "label": "Soba in Shinjuku Station"})

    # Sync them.
    send(a, b)
    send(b, a)

    assert a_array.to_py() == b_array.to_py()
    assert {expense["id"] for expense in a_array.to_py()} == {"a-1", "a-2", "b-1"}


def test_converged_is_not_correct() -> None:
    a = Doc()
    b = Doc()
    a_budget = a.get("budget", type=Map)
    a_expenses = a.get("expenses", type=Array)
    b_expenses = b.get("expenses", type=Array)

    # Initialize state, then we sync to B.
    a_budget["title"] = "Team Trip"
    a_budget["limit"] = "100000"
    a_expenses.append({"id": "a-1", "amount": "60000", "label": "Hotel"})
    send(a, b)

    # Offline...
    b_expenses.append(
        {"id": "b-1", "amount": "30000", "label": "Ramen Dinner @ Ichiran"}
    )
    a_expenses.append({"id": "a-2", "amount": "25000", "label": "Saikyo Line"})

    # Each copy is actually valid on its own.
    Budget.model_validate(values_of(a))
    Budget.model_validate(values_of(b))

    # Until we merge them :(
    send(a, b)
    send(b, a)
    assert values_of(a) == values_of(b)
    with pytest.raises(ValidationError, match="over the limit"):
        Budget.model_validate(values_of(a))
