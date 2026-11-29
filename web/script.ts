// The budget page: one Yjs replica of the room, like a browser version of validator.py.
//
// The data only flows one way: edits write to the shared document (section 4), and render()
// redraws the whole page from the document (section 5). Own edits and other people's edits
// take the same path, so the page can never disagree with the document.
//
//   1. Schemas                  what arrives from peers and the API is checked, never assumed
//   2. Join the room            the Y.Doc, the websocket provider, and the three shared types
//   3. Page elements, helpers   lookups and small functions used below
//   4. Edits → document         typing, adding, and resetting only write to the document
//   5. Document → page          render() redraws everything after every update
//   6. Top bar                  the room name, online/offline, and the connection count
//   7. Close the budget         the commit: the one place the server can say NG (422)

import "@fontsource-variable/instrument-sans/wdth.css";
import "./style.css";
import * as v from "valibot";
import { WebsocketProvider } from "y-websocket";
import * as Y from "yjs";

// ─── 1. Schemas ──────────────────────────────────────────────────────────────────────────────

// What peers and the API send is checked against these, never assumed.
const Expense = v.object({
  id: v.string(),
  label: v.string(),
  amount: v.string(),
});

const Count = v.object({ count: v.number() });

const Saved = v.object({ id: v.number() });

// FastAPI's 422 body
const Rejected = v.object({
  detail: v.array(
    v.object({
      loc: v.array(v.union([v.string(), v.number()])),
      msg: v.string(),
    }),
  ),
});

// ─── 2. Join the room ────────────────────────────────────────────────────────────────────────

// The server only serves this page at /rooms/<room>, and has already checked <room> (422 if not).
const room = location.pathname.split("/")[2];
if (room === undefined) {
  throw new Error(`Not a room URL: ${location.pathname}`);
}

const doc = new Y.Doc();
const scheme = location.protocol === "https:" ? "wss" : "ws";
const provider = new WebsocketProvider(
  `${scheme}://${location.host}/ws`,
  room,
  doc,
);

// A map field keeps one value, so concurrent edits pick a winner; a list keeps every insert.
// Since any peer can write any value, so what's read back should be validated and not assumed.
const budget = doc.getMap<unknown>("budget");
const expenses = doc.getArray<unknown>("expenses");
const errors = doc.getMap<unknown>("errors");

// ─── 3. Page elements, helpers ───────────────────────────────────────────────────────────────

// Finds an element and checks its type, so a renamed id in index.html fails loudly at load.
function byId<T extends HTMLElement>(id: string, type: new () => T): T {
  const element = document.getElementById(id);
  if (!(element instanceof type)) throw new Error(`#${id} is missing`);
  return element;
}

// The same check inside a row cloned from a <template>, whose parts have no ids.
function inside<T extends Element>(
  root: ParentNode,
  selector: string,
  type: new () => T,
): T {
  const element = root.querySelector(selector);
  if (!(element instanceof type)) throw new Error(`${selector} is missing`);
  return element;
}

const fields = [
  byId("title", HTMLInputElement),
  byId("limit", HTMLInputElement),
];
const expenseList = byId("expenses", HTMLUListElement);
const expenseRow = byId("expense-row", HTMLTemplateElement);
const noExpenses = byId("no-expenses", HTMLParagraphElement);
const expenseCount = byId("expense-count", HTMLSpanElement);
const addForm = byId("add-expense", HTMLFormElement);
const newLabel = byId("new-label", HTMLInputElement);
const newAmount = byId("new-amount", HTMLInputElement);
const spending = byId("spending", HTMLElement);
const totalAmount = byId("total-amount", HTMLElement);
const totalLimit = byId("total-limit", HTMLSpanElement);
const totalEmpty = byId("total-empty", HTMLParagraphElement);
const meter = byId("meter", HTMLDivElement);
const remaining = byId("remaining", HTMLParagraphElement);
const roomName = byId("room", HTMLElement);
const status = byId("status", HTMLSpanElement);
const people = byId("people", HTMLSpanElement);
const toggle = byId("toggle", HTMLButtonElement);
const reset = byId("reset", HTMLButtonElement);
const formError = byId("form-error", HTMLParagraphElement);
const submit = byId("submit", HTMLButtonElement);
const closeHint = byId("close-hint", HTMLParagraphElement);
const commitResult = byId("commit-result", HTMLParagraphElement);
const documentView = byId("state", HTMLPreElement);

const yen = new Intl.NumberFormat("en", { style: "currency", currency: "JPY" });

// Reads an amount the way Pydantic's Decimal does for what people type: full-width digits from a
// Japanese IME count, "5." and ".5" count, and an empty amount is missing, not zero. Rarer forms
// Pydantic also accepts, like 1e5 or 1_000, read as `NaN` here.
function amountOf(text: string): number {
  const normalized = text.normalize("NFKC").trim();
  return /^(\d+\.?\d*|\.\d+)$/.test(normalized)
    ? Number(normalized)
    : Number.NaN;
}

function stringAt(map: Y.Map<unknown>, key: string): string | null {
  const value = map.get(key);
  return typeof value === "string" ? value : null;
}

// ─── 4. Edits → document ─────────────────────────────────────────────────────────────────────

// Edits only write to the shared document, render() reads everything back from it.
for (const field of fields) {
  field.addEventListener("input", () => budget.set(field.name, field.value));
}

addForm.addEventListener("submit", (event) => {
  event.preventDefault();

  expenses.push([
    { id: crypto.randomUUID(), label: newLabel.value, amount: newAmount.value },
  ]);

  newLabel.value = "";
  newAmount.value = "";
  newLabel.focus();
});

reset.addEventListener("click", () => {
  doc.transact(() => {
    budget.clear();
    expenses.delete(0, expenses.length);
  });

  commitResult.textContent = "";
});

// ─── 5. Document → page ──────────────────────────────────────────────────────────────────────

function render() {
  // The trip name and the limit, each with its error from the validator
  for (const field of fields) {
    const value = stringAt(budget, field.name) ?? "";
    // Rewriting an unchanged value would move the caret of whoever is typing.
    if (field.value !== value) field.value = value;

    const message = stringAt(errors, field.name);
    const errorElement = byId(`${field.name}-error`, HTMLSpanElement);

    errorElement.textContent = message ?? "";
    field.setAttribute("aria-invalid", String(message !== null));

    if (message === null) {
      field.removeAttribute("aria-describedby");
    } else {
      field.setAttribute("aria-describedby", errorElement.id);
    }
  }

  // The expense rows, each with its errors from the validator.
  // Rebuilding the rows drops focus, so we need to remember which delete button had it.
  const focused = document.activeElement;
  const focusedId =
    focused instanceof HTMLButtonElement && expenseList.contains(focused)
      ? (focused.dataset.expenseId ?? null)
      : null;

  // Yjs swallows errors thrown in observers, so one malformed item would silently stop this render
  // halfway, in every tab. Anything that isn't an expense is skipped instead.
  const items = expenses.toArray().filter((item) => v.is(Expense, item));
  expenseList.replaceChildren();

  for (const expense of items) {
    const row = document.importNode(expenseRow.content, true);
    inside(row, ".expense-label", HTMLSpanElement).textContent = expense.label;

    const value = amountOf(expense.amount);
    inside(row, ".expense-amount", HTMLSpanElement).textContent =
      Number.isFinite(value) ? yen.format(value) : expense.amount;

    const remove = inside(row, ".remove", HTMLButtonElement);
    remove.dataset.expenseId = expense.id;
    remove.setAttribute("aria-label", `Delete ${expense.label}`);

    // By id, not position: a concurrent edit may have moved the row.
    remove.addEventListener("click", () => {
      const index = expenses
        .toArray()
        .findIndex((item) => v.is(Expense, item) && item.id === expense.id);

      if (index !== -1) {
        expenses.delete(index, 1);
      }
    });

    // The validator keys row errors by expense id (see errors_for in models.py).
    const messages: string[] = [];
    for (const [key, message] of errors.entries()) {
      if (
        typeof message === "string" &&
        key.startsWith(`expenses.${expense.id}.`)
      )
        messages.push(message);
    }

    inside(row, ".error", HTMLSpanElement).textContent = messages.join("; ");
    expenseList.append(row);
  }

  if (focusedId !== null) {
    const button = expenseList.querySelector(
      `[data-expense-id="${CSS.escape(focusedId)}"]`,
    );

    if (button instanceof HTMLButtonElement) {
      button.focus();
    }
  }

  noExpenses.hidden = items.length > 0;
  expenseCount.textContent =
    items.length === 1 ? "1 item" : `${items.length} items`;
  expenseCount.hidden = items.length === 0;

  // The total on this copy of the document, in cents so decimal amounts stay exact.
  const limit = amountOf(stringAt(budget, "limit") ?? "");

  let cents = 0;
  for (const expense of items) {
    cents += Math.round(amountOf(expense.amount) * 100);
  }

  const limitSet = Number.isFinite(limit) && limit > 0;
  const complete = limitSet && Number.isFinite(cents);

  totalEmpty.textContent = limitSet
    ? "Fix the amounts below to see the total."
    : "Set a spending limit to see the total.";

  // CSS shows the total, what's left and the meter only when complete, and colours them when over.
  spending.dataset.complete = String(complete);

  if (complete) {
    const left = Math.round(limit * 100) - cents;
    spending.dataset.over = String(left < 0);
    totalAmount.textContent = yen.format(cents / 100);
    totalLimit.textContent = `of ${yen.format(limit)}`;
    remaining.textContent =
      left < 0
        ? `${yen.format(-left / 100)} over the limit`
        : `${yen.format(left / 100)} left`;
    // The meter works out its widths in CSS from these two numbers.
    meter.style.setProperty("--spent", String(cents / 100));
    meter.style.setProperty("--limit", String(limit));
  }

  // The red line ("over the limit"), and the raw document at the bottom of the page
  const message = stringAt(errors, "form");
  formError.textContent = message ?? "";
  formError.hidden = message === null;
  documentView.textContent = JSON.stringify(
    {
      budget: budget.toJSON(),
      expenses: expenses.toJSON(),
      errors: errors.toJSON(),
    },
    null,
    2,
  );
}

// Once per change to the document, however many of its shared types the change touched.
doc.on("update", render);
render();

// ─── 6. Top bar ──────────────────────────────────────────────────────────────────────────────

roomName.textContent = room;

// Yjs presence ("awareness") is on by default: every tab announces itself to the whole room and
// renews every 15 s, which costs about N² messages per join. The server counts websockets instead.
provider.awareness.setLocalState(null);

async function countConnections() {
  if (!provider.wsconnected) {
    return;
  }

  try {
    // The timeout matches the polling interval, so a slow request can't overlap the next one.
    const response = await fetch(`/api/rooms/${room}/connections`, {
      signal: AbortSignal.timeout(2000),
    });
    if (!response.ok) {
      return;
    }

    const body: unknown = await response.json();
    if (v.is(Count, body)) {
      people.textContent =
        body.count === 1 ? "1 connection" : `${body.count} connections`;
    }
  } catch {
    // Ignore - we don't need this. Keep the last count and wait until the next retry.
  }
}
setInterval(countConnections, 2000);

let committing = false;

// The server closes its own copy of the room. Close budget waits for "synced" (which comes after
// "connected"), so the tab shows that merged copy before anyone can close it.
function renderConnection() {
  const connected = provider.wsconnected;
  const state = connected ? "connected" : "offline";

  status.textContent = state;
  status.dataset.state = state;

  // The toggle follows what the tab wants, not the socket: while it's retrying, it can still go offline.
  toggle.textContent = provider.shouldConnect ? "Go offline" : "Go online";
  submit.disabled = !provider.synced || committing;
  closeHint.hidden = provider.synced;
  people.hidden = !connected;

  if (connected) {
    void countConnections();
  }
}

provider.on("status", renderConnection);
provider.on("sync", renderConnection);

toggle.addEventListener("click", () =>
  provider.shouldConnect ? provider.disconnect() : provider.connect(),
);

// ─── 7. Close the budget ─────────────────────────────────────────────────────────────────────

// The commit is the only place an invalid budget can be rejected.
submit.addEventListener("click", async () => {
  // One request at a time, so a double-click can't save the budget twice.
  committing = true;
  submit.disabled = true;

  let saved = false;
  let text = "Couldn't reach the server. Try again.";
  try {
    // The server checks its own copy of the room, so the request needs no body.
    const response = await fetch(`/api/rooms/${room}/close`, {
      method: "POST",
    });

    if (response.ok) {
      const body: unknown = await response.json();
      saved = true;
      text = v.is(Saved, body) ? `Saved as budget #${body.id}` : "Saved";
    } else if (response.status === 422) {
      const body: unknown = await response.json();
      const detail = v.is(Rejected, body) ? body.detail : [];

      // A model-level error has an empty loc.
      const messages = detail.map((issue) => {
        const where = issue.loc.join(".");
        return where === "" ? issue.msg : `${where}: ${issue.msg}`;
      });
      text = `Rejected by the API (422): ${messages.join("; ")}`;
    } else {
      text = `Couldn't close the budget (HTTP ${response.status}). Try again.`;
    }
  } catch {
    // The text stays "Couldn't reach the server".
  }

  commitResult.dataset.outcome = saved ? "saved" : "rejected";
  commitResult.textContent = text;
  committing = false;
  renderConnection();
});
