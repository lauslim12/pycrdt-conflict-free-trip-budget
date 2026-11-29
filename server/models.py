from decimal import Decimal
from typing import Annotated, Self

from pycrdt import Array, Doc, Map
from pydantic import (
    BaseModel,
    Field,
    StringConstraints,
    ValidationError,
    model_validator,
)
from pydantic_core import PydanticCustomError

# `Room` is devised like this so that it doesn't become too long.
Room = Annotated[str, StringConstraints(pattern=r"^[a-z0-9-]{1,40}$")]

# `Money` is coded with `Decimal` so that it behaves like actual money and not floating points.
Money = Annotated[Decimal, Field(gt=0, decimal_places=2, max_digits=12)]


class Expense(BaseModel):
    id: str
    label: Annotated[str, Field(min_length=1, max_length=30)]
    amount: Money


class Budget(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=40)]
    limit: Money
    expenses: list[Expense]

    @model_validator(mode="after")
    def within_limit(self) -> Self:
        total = sum((expense.amount for expense in self.expenses), Decimal(0))
        if total <= self.limit:
            return self

        raise PydanticCustomError(
            "overlimit",
            "total {total} is over the limit of {limit}",
            {"total": str(total), "limit": str(self.limit)},
        )


def values_of(doc: Doc) -> dict[str, object]:
    """Grabs the `budget` and the `expenses` properties from the Doc and make it into a normal dictionary."""
    values = doc.get("budget", type=Map).to_py()
    values["expenses"] = doc.get("expenses", type=Array).to_py()
    return values


def errors_for(values: dict) -> dict[str, str]:
    """Transforms `ValidationError` into flat keys that the page can show next to each field."""
    try:
        Budget.model_validate(values)
    except ValidationError as error:
        errors = {}

        for e in error.errors():
            match e["loc"]:
                # A new room has no title yet, it is a draft and not a mistake.
                case (_,) if e["type"] == "missing":
                    continue

                # A model-level error (over the limit) has no field associated with it except `form`.
                case ():
                    key = "form"

                # A row's error, we key it by the expense's ID, because a concurrent insert shifts positions.
                case ("expenses", int(index), *rest):
                    expense = values["expenses"][index]
                    row = (
                        expense["id"]
                        if isinstance(expense, dict) and "id" in expense
                        else index
                    )

                    key = ".".join(map(str, ("expenses", row, *rest)))

                # Anything else, like "title" or "limit", we just join it.
                case loc:
                    key = ".".join(map(str, loc))

            errors[key] = e["msg"]

        return errors

    return {}
