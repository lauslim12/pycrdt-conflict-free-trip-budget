"""
This is for my demonstration. It'll do two real browser windows and one demo step per `Resume` click.

    uv run stage.py team-trip          # headed; click Resume in the Playwright Inspector for each step
    uv run stage.py team-trip --check  # headless, no pauses, asserts every step (rehearsal check)

Needs `fastapi dev main.py` and `validator.py team-trip` running.

We may also need to run `uv run playwright install chromium`, especially if it's the first run.
"""

import argparse
import os

from models import Room
from playwright.sync_api import Page, expect, sync_playwright
from pydantic import TypeAdapter

parser = argparse.ArgumentParser(description="Runs the demo in two browser windows.")
parser.add_argument("room", help="the same room the validator joined")
parser.add_argument(
    "--check", action="store_true", help="headless, no pauses, assert every step"
)
args = parser.parse_args()


# the validator must join the same room: uv run validator.py team-trip
ROOM = TypeAdapter(Room).validate_python(args.room)
CHECK = args.check
PORT = os.environ.get("PORT", "8000")
URL = f"http://localhost:{PORT}/rooms/{ROOM}"


def open_window(playwright, x: int) -> Page:
    browser = playwright.chromium.launch(
        headless=CHECK, args=[f"--window-position={x},0", "--window-size=720,800"]
    )
    page = browser.new_context(no_viewport=True).new_page()
    page.goto(URL)
    expect(page.get_by_test_id("status")).to_have_text("connected")
    return page


def log(page: Page, message: str):
    """Print to the terminal and show it in the Playwright Inspector's log (as a trace group)."""
    print(message, flush=True)
    with page.context.tracing.group(message):
        pass


def step(page: Page, title: str):
    log(page, f"▶ {title}")
    if not CHECK:
        page.pause()


def type_slowly(page: Page, field: str, text: str):
    box = page.get_by_test_id(field)
    box.clear()
    box.press_sequentially(text, delay=0 if CHECK else 80)


def toggle(page: Page, status: str):
    page.get_by_test_id("toggle").click()
    expect(page.get_by_test_id("status")).to_have_text(status)


def expect_valid(page: Page):
    expect(page.get_by_test_id("form-error")).to_be_hidden()
    expect(page.locator("[aria-invalid=true]")).to_have_count(0)


def add_expense(page: Page, label: str, amount: str):
    type_slowly(page, "new-label", label)
    page.get_by_test_id("new-amount").fill(amount)
    page.get_by_test_id("add").click()


def expect_total(page: Page, text: str):
    expect(page.get_by_test_id("total")).to_have_text(text)


with sync_playwright() as playwright:
    a = open_window(playwright, 0)
    b = open_window(playwright, 730)

    # The server keeps the document between runs, so start from an empty budget.
    a.get_by_test_id("reset").click()
    expect(b.get_by_test_id("expense")).to_have_count(0)
    for page in (a, b):
        expect(page.get_by_test_id("room")).to_have_text(ROOM)
        # Two windows and the validator.
        expect(page.get_by_test_id("people")).to_have_text("3 connections")

    step(a, "A sets up the budget and adds the hotel; B follows along")
    type_slowly(a, "title", "Team trip")
    type_slowly(a, "limit", "100000")
    add_expense(a, "Hotel", "60000")
    expect_total(b, "Total ¥60,000 of ¥100,000")
    expect_valid(b)

    step(a, "Who wins? Both go offline and rename the budget")
    toggle(a, "offline")
    toggle(b, "offline")
    type_slowly(a, "title", "Trip A")
    type_slowly(b, "title", "Trip B")

    step(a, "Both reconnect: one title wins everywhere")
    toggle(a, "connected")
    toggle(b, "connected")
    for _ in range(50):
        titles = {page.get_by_test_id("title").input_value() for page in (a, b)}
        if len(titles) == 1:
            break
        a.wait_for_timeout(100)
    assert len(titles) == 1, f"tabs never converged: {titles}"
    log(a, f"Winner: {titles.pop()}")
    for page in (a, b):
        expect(page.get_by_test_id("people")).to_have_text("3 connections")

    step(a, "B goes offline")
    toggle(b, "offline")
    expect(a.get_by_test_id("people")).to_have_text("2 connections")

    step(a, "B adds dinner (¥90,000 on B's copy: within the limit)")
    add_expense(b, "Dinner", "30000")
    expect_total(b, "Total ¥90,000 of ¥100,000")
    expect_valid(b)

    step(a, "A adds the train (¥85,000 on A's copy: within the limit)")
    add_expense(a, "Train", "25000")
    expect_total(a, "Total ¥85,000 of ¥100,000")
    expect_valid(a)

    step(a, "B reconnects: every expense survives, and the total is over the limit")
    toggle(b, "connected")
    for page in (a, b):
        expect(page.get_by_test_id("people")).to_have_text("3 connections")
        expect(page.get_by_test_id("expense")).to_have_count(3)
        expect_total(page, "Total ¥115,000 of ¥100,000")
        expect(page.get_by_test_id("form-error")).to_contain_text(
            "total 115000 is over the limit of 100000"
        )

    step(a, "B closes the budget: the API rejects it (422)")
    b.get_by_test_id("submit").click()
    expect(b.get_by_test_id("commit-result")).to_contain_text(
        "Rejected by the API (422)"
    )
    expect(b.get_by_test_id("commit-result")).to_contain_text("over the limit")

    step(
        a,
        "A deletes the train (the merge itself can't be undone, only fixed with a new edit)",
    )
    a.get_by_role("button", name="Delete Train").click()
    for page in (a, b):
        expect_total(page, "Total ¥90,000 of ¥100,000")
        expect_valid(page)

    step(a, "B closes the budget again: saved")
    b.get_by_test_id("submit").click()
    expect(b.get_by_test_id("commit-result")).to_contain_text("Saved as budget #")

    step(a, "Done (Resume closes the windows)")
    print("\n✅ all steps passed" if CHECK else "", flush=True)
