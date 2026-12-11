---
theme: supa11y
title: Conflict-Free Isn't Error-Free
titleTemplate: "%s"
favicon: ./assets/favicon.svg
author: Nicholas Dwiarto
keywords: Python, CRDT, pycrdt, Pydantic, PyCon Mini Tokyo 2026
info: |
  ## Conflict-Free Isn't Error-Free

  CRDTs in Python, Validated with Pydantic
seoMeta:
  ogDescription: CRDTs in Python, validated with Pydantic. PyCon Mini Tokyo 2026.
  twitterCard: summary
exportFilename: conflict-free-isnt-error-free
drawings:
  persist: false
comark: true
duration: 30min
canvasWidth: 1200
---

# Conflict-Free Isn't Error-Free

Conflict-Free Replicated Data Types (CRDT) in Python, Validated with Pydantic

Nicholas Dwiarto • Technical Lead • HENNGE

PyCon Mini Tokyo 2026 • Shibuya, Tokyo

---
title: Nicholas
---

## Nicholas

Here's a bit of a trivia about me!

- Originally from Indonesia, have been living in Japan for around 4 years.
- Working on cloud security software in HENNGE.
- Professional interests are mainly in the tech world (web development and software engineering) and in the finance world (financial markets).
- I speak English, Bahasa Indonesia, and Japanese (日本語能力試験 N4).
- I have visited `31/47` prefectures in Japan.

Recently, I've also been interested in researching Artificial Intelligence for simplifying my daily life (Claude Duet, OpenAI Dot, Grok Bot, Hermes), but I think my life is simple enough to not need those complex things which may be good 🤔

---

## Slides with JavaScript

As a fan of JavaScript, let me give you a small trivia before we start: these slides are actually not made by a proprietary slides application, but made with ==Slidev==, so technically they are a web page written in Markdown and Vue.

- They aim for ==WCAG AAA==, the highest level of the web accessibility guidelines
- Being a web page makes that easier: screen readers can follow the slides, and dark mode and reduced motion follow your own device settings
- Like any website, every slide is checked with ==axe-core==, an automated accessibility checker

---

## Outline

| #   | Part                                                  | Time  |
| --- | ----------------------------------------------------- | ----- |
| 1   | Introduction                                          | 2 min |
| 2   | Conflict-Free Replicated Data Types                   | 8 min |
| 3   | Collaborative Application: Trip Budgeting Application | 5 min |
| 4   | Validation of Conflict-Free Replicated Data Types     | 5 min |
| 5   | Conclusion                                            | 3 min |
| 6   | Q&A                                                   | 7 min |

---
layout: section
---

## Introduction

Motivation and the reasoning behind why this talk was created.

---

## Background

Why did I decide to make this talk?

It actually comes from many of my business trip and personal trip experiences. Several people pay for things, sometimes offline. After the trip is over, people make spreadsheets, download applications, and try to merge the total expenses so we can all pay our dues. I was quite curious about this, so I thought: is there a data structure for this?

Then another thought came to mind: How do Google Docs and Figma let everyone edit at one time? How does it technically work?

This session is a sharing session about my learnings. I learn the best by building applications and learning the concepts from there.

> I am not a CRDT researcher. I learned this by building the demo that you'll see, so this is what I found, including what surprised me. If I get something wrong, please tell me afterwards. I'd love to learn from other people!

---

## Usual Client-Server Flow

Usually, in our applications, we do a request-response cycle where the server has the real data. Every edit is a request, and the server has two options:

- `OK`, which means that the server will accept your edit
- `NG`, which means that the server will not accept your edit for any reason, it could be `400 Bad Request`, `401 Unauthorized`, `422 Unprocessable Entity`, `500 Internal Server Error`, or others

This works and is what we expect. But then, there's an expected trade-off:

- For every edit, you need to wait for a round-trip network
- If you are offline, you would not be able to edit

What if I told you that every copy of the data could be edited, even offline?

---
layout: section
---

## Conflict-Free Replicated Data Types

What is this? How does this work? Where to apply this?

<!-- Part 2 - 8 min - starts around 2:00 -->

---
layout: quote
author: Rob Pike, Rob Pike's 5 Rules of Programming
---

"Data dominates. If you've chosen the right data structures and organized things well, the algorithms will almost always be self-evident. Data structures, not algorithms, are central to programming."

---

## What

A distributed data structure that allows independent, concurrent updates across multiple replicas without coordination, mathematically guaranteeing all copies merge into the exact same state.

I'm not going to dive too deeply into the theories of CRDT, but here are the key points:

- Replicas update locally and offline without waiting for locks
- Concurrent edits resolve automatically using mathematical rules (commutativity, associativity, idempotency)
- Replicas receiving the same set of updates always converge to an identical state, regardless of message order

The important keyword is **Strong Eventual Consistency (SEC), not Securities and Exchange Commission 😁**

> Source: Shapiro, Preguiça, Baquero, & Zawirski, "Conflict-Free Replicated Data Types" (SSS 2011).

---
layout: two-cols-header
layoutClass: "!grid-cols-[1fr_2fr] gap-x-8"
---

## Analogy

:: left ::

Imagine that Nicholas, Taro, and Hanako go on a trip to Hokkaido 🏔️

- Everyone writes what they paid in ==their own notebook==
- Every entry has an ID, like `nicholas-1`
- When two of them meet, they ==copy what they're missing==

:: right ::

<NotebookTimeline />

<!-- There's no "main source of truth". Nobody is like "Which notebook is the right one?" -->

---

## Why Does This Always Work?

What if they had met in a different way? It doesn't matter, the notebooks still end up the same:

| What if...                                     | Do the notebooks change?                  | Called            |
| ---------------------------------------------- | ----------------------------------------- | ----------------- |
| Nicholas meets Hanako first, instead of Taro   | No, ==the order== doesn't matter          | Commutativity     |
| Taro and Hanako meet first, then meet Nicholas | No, ==who meets together== doesn't matter | Associativity     |
| Taro copies Nicholas's notebook twice          | No, `nicholas-1` is ==already there==     | Idempotency       |

If copying works like this, everyone ends up with the same notebook, ==no matter how they meet==.

---

## CRDT Implementation Types

How does CRDT sync? In our example, at dinner, how do they catch up?

| <span class="sr-only">Aspect</span> | State-based                                  | Operation-based                                      |
| ----------------------------------- | -------------------------------------------- | ---------------------------------------------------- |
| You send                            | Your ==whole notebook== 📒                   | Only ==what's new==: "I paid ¥1,200 for ramen"       |
| The upside                          | Late, twice, in any order: ==still fine==    | Small messages                                       |
| The downside                        | Big messages                                 | Each one must arrive ==exactly once==, and in order  |

In practice, Yjs sends ==small updates== that are still OK if it's late, sent twice, or scrambled order: the best of both types.

Fun fact: our notebook example is a state-based CRDT, and its merge is just `a | b` on Python sets!

<!-- From Shapiro's paper: state-based is CvRDT (convergent) while operation-based is CmRDT (commutative) -->

---

## CRDT Data Structures

What do CRDTs look like? Each type has its own rule for edits made at the same time.

| Type                | When two people edit at the same time                       | Good for                   |
| ------------------- | ----------------------------------------------------------- | -------------------------- |
| **Counter**         | All the increments add up                                   | Likes, view counts         |
| **Register**        | ==One value wins== (or it keeps both and you pick)          | A title, a status          |
| **Set**             | Adds and removes both merge; an add usually wins            | Tags, members              |
| **Map**             | Each key merges on its own                                  | Settings, a JSON document  |
| **Sequence / Text** | ==Every insert survives==, in the same order everywhere     | Lists, shared text editing |

Choosing a data type is ==choosing how concurrent edits merge==. We'll see this again in the demo!

> Source: Shapiro et al., "A Comprehensive Study of Convergent and Commutative Replicated Data Types" (INRIA, 2011).

---

## CRDT in Python

How about counting? Let's say we count how many receipts each person collected 🧾

```python {all|1-3|8-10|12-15}
# Each person only ever increases their own entry: {"nicholas": 3, "taro": 5}
def merge(a: dict[str, int], b: dict[str, int]) -> dict[str, int]:
    return {person: max(a.get(person, 0), b.get(person, 0)) for person in a.keys() | b.keys()}

def value(counter: dict[str, int]) -> int:
    return sum(counter.values())

nicholas = {"nicholas": 3}
taro = {"taro": 5}
hanako = {"hanako": 2, "taro": 4}  # Hanako still has an older copy of Taro's count

assert merge(nicholas, taro) == merge(taro, nicholas)                                # commutative
assert merge(merge(nicholas, taro), hanako) == merge(nicholas, merge(taro, hanako))  # associative
assert merge(taro, taro) == taro                                                     # idempotent
assert value(merge(merge(nicholas, taro), hanako)) == 10
```

This is a ==Grow-Only Counter (G-Counter)== data structure. Why `max` and not `+`? Adding is commutative and associative, but ==not idempotent==: receiving Taro's count twice would count his receipts twice!

---

## Where Is It Used?

You might have used one already!

- **JupyterLab** (`jupyter-collaboration`): real-time collaborative notebooks, built on ==Yjs and pycrdt==, the same libraries that we'll use today
- **Zed**: the code editor's multiplayer editing runs on its own CRDT
- **Redis Enterprise** (Active-Active): one database across several regions, where every region accepts writes

What about Google Docs and Figma from the background slide? I was surprised here 🤔

- **Google Docs** uses ==Operational Transformation (OT)==, a different technique where a central server transforms concurrent edits
- **Figma** says that its multiplayer is ==inspired by CRDTs==, but its server stays the central authority

CRDT is best used when the copies have to work ==without asking a server==. Like on a trip ✈️

---

## Conflict-Free ≠ No Conflicts

"Conflict-free" doesn't mean that two people can't change the same thing at the same time. They still can! It means:

- The data type settles every conflict ==by itself, with a fixed rule==
- There is no prompt about "what version do you want to use?" in case of a conflict

So, when should we not use CRDTs?

- If ==every edit== needs an `OK` or `NG` (a bank transfer, booking the last seat on a Shinkansen 🚄), stick with the usual client-server flow
- If only the ==final result== needs an `OK` or `NG`, CRDTs are a great fit. A trip budget is exactly like that, so let's build one!

---
layout: section
---

## Collaborative Application: Trip Budgeting Application

A shared trip budget that everyone can edit at once, even offline.

<!-- Part 3 - 5 min - starts around 10:00 -->

---

## Trip Budgeting Application

We're going to be building a shared budget for a group trip, so we don't need that spreadsheet after the trip anymore.

- A ==trip name==, a ==spending limit==, and a ==list of expenses==
- Everyone opens the same room and sees every edit live. Anyone can go offline and keep editing
- Rules, like ==the total must not exceed the limit==, written once with Pydantic
- When everyone is done, someone ==closes the budget==, and it's saved for the 割り勘

---

## Budgeting Rules, Modeled in Pydantic

````md magic-move
```python
Money = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]

class Expense(BaseModel):
    id: str
    label: Annotated[str, Field(min_length=1, max_length=30)]
    amount: Money  # about one expense
```

```python
Money = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]

class Expense(BaseModel):
    id: str
    label: Annotated[str, Field(min_length=1, max_length=30)]
    amount: Money  # about one expense

class Budget(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=40)]  # about one field
    limit: Money
    expenses: list[Expense]
```

```python
Money = Annotated[Decimal, Field(gt=0, max_digits=12, decimal_places=2)]

class Expense(BaseModel):
    id: str
    label: Annotated[str, Field(min_length=1, max_length=30)]
    amount: Money  # about one expense

class Budget(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=40)]  # about one field
    limit: Money
    expenses: list[Expense]

    @model_validator(mode="after")
    def within_limit(self) -> Self:  # about everything together
        total = sum((expense.amount for expense in self.expenses), Decimal(0))
        if total > self.limit:
            raise ValueError(f"total {total} is over the limit of {self.limit}")
        return self
```
````

<v-click at="2">

Field rules check ==one thing==, while the `model_validator` checks ==everything together==.

</v-click>

---
layout: two-cols-header
---

## Architecture

:: left ::

```mermaid {scale: 1.1}
flowchart TB
  A["Window A<br/>Yjs"] <-->|updates| S["FastAPI<br/>pycrdt-websocket"]
  B["Window B<br/>Yjs"] <-->|updates| S
  S <-->|updates| V["Validator<br/>pycrdt + Pydantic"]
```

:: right ::

How does the browser talk to Python?

- ==Yjs==: the CRDT in the browser
- ==pycrdt==: the same CRDT in Python, with ==the same update format==
- ==pycrdt-websocket==: carries the updates for each room. The server is ==just another copy==

Why WebSockets? Since edits are ==bidirectional all of the time== and we always want connectivity, so this is the easiest way to demonstrate CRDT.

The concepts of this talk work for ==any CRDT library==, not just Yjs.

---

## Shared Data

A `Doc` is ==one copy of the room's notebook==. Every consumer will each have their own.

```python
doc = Doc()
budget = doc.get("budget", type=Map)        # title and limit
expenses = doc.get("expenses", type=Array)  # {"id": ..., "label": "Hotel", "amount": "60000"}
errors = doc.get("errors", type=Map)        # written by the validator (later!)
```

A `Doc` can contain different data structures, in this case each shared type merges in its own way:

- `budget` is a ==Map==: when two people change the same key, ==one value wins==
- `expenses` is an ==Array==: ==every insert will be preserved==
- Let's ignore `errors` for now, I'll explain it later during the demo!

---
layout: image
image: /assets/application-illustration.png
fit: contain
alt: "Image of the application"
---

---
layout: image
image: /assets/application-error.png
fit: contain
alt: "Image of the application in case of an error"
---

---

## Demo

Let's try it together! There will be two browser windows, A on the left and B on the right, both in the same room.

1. A sets up the budget: "Team trip", a ¥100,000 limit, and a hotel for ¥60,000
2. Both go offline and rename the trip to "Trip A" and "Trip B". Who wins? 🤔
3. B goes offline and adds a dinner for ¥30,000, while A adds a train for ¥25,000
4. B reconnects

---
layout: two-cols-header
transition: fade-out
---

## What Just Happened?

:: left ::

### Renaming (Map)

- Both edits were made ==without knowing about each other==, so they're ==concurrent==
- Initially I was thinking to use Clocks to mark the CRDT, but laptop clocks can be inaccurate and an offline edit can arrive hours late
- Yjs will use each copy's Client ID to decide who wins the merge, which is ==random per session==
- I can't tell you which one wins, but ==both windows always agree==

:: right ::

### Expenses (Array)

| <span class="sr-only">Expenses</span> | Window B (offline) | Window A      |
| ------------------------------------- | ------------------ | ------------- |
| Edit                                  | Dinner ¥30,000     | Train ¥25,000 |
| Total                                 | `OK` ¥90,000       | `OK` ¥85,000  |

After the merge, both windows show all three expenses: `NG` ==¥115,000 of ¥100,000==.

No edit was lost, nothing conflicted, and the trip is over budget ==in every window==.

---
layout: quote
---

"Everyone agrees, and nobody's right."

---
layout: section
---

## Validation of Conflict-Free Replicated Data Types

Conflict-free isn't error-free. Our Pydantic model can do three jobs:

==Flag== the errors for everyone · ==Guide== while typing · ==Reject== at the end

<!-- Part 4 - 5 min - starts around 15:00 -->

---

## Which Rules Can Merge?

A rule can merge seamlessly if ==two valid copies always merge into a valid copy==. If we have a look at the model's rules against the demo:

| Rule                                 | Window A ✅    | Window B ✅     | After the merge             |
| ------------------------------------ | -------------- | --------------- | --------------------------- |
| Every amount is above zero           | Train ¥25,000  | Dinner ¥30,000  | Both still above zero ✅    |
| The trip name has 1 to 40 characters | "Trip A"       | "Trip B"        | One valid name wins ✅      |
| The total is at most the limit       | ¥85,000        | ¥90,000         | ==¥115,000== ❌             |

Rules about ==one thing== are usually safe. Rules about ==everything together== (totals, "no duplicates", "at most N") can break, even when every edit was valid.

> Source: Bailis et al., "Coordination Avoidance in Database Systems" (VLDB 2015), where this is called ==invariant confluence==.

---

## Can the Server Say `NG`?

If the server were to drop B's dinner for example:

- B ==already has it==: it applied to B's copy the moment B typed it
- If the server drops it, B's copy and the server's copy ==are not the same and will never agree again==
- This breaks CRDT's principle: Strong Eventual Consistency

So in a CRDT, the server is ==a "team member", not a "judge"==. It holds a copy of the room just like everyone else.

So the server can't reject edits. That's why our model needs the three jobs: ==flag==, ==guide==, and ==reject==.

---

## Flag: Validator in the Room

Simplified code: this worker ==joins the room like one more browser tab==!

```python
async with Provider(doc, websocket):  # join the room, like a browser tab
    def check():
        values = budget.to_py()
        values["expenses"] = expenses.to_py()
        new_errors = errors_for(values)  # runs Budget.model_validate
        if new_errors == errors.to_py():
            return  # nothing changed, so don't trigger ourselves again
        with doc.transaction():
            errors.clear()
            for key, message in new_errors.items():
                errors[key] = message

    loop = asyncio.get_running_loop()
    doc.observe(lambda _event: loop.call_soon(check))  # observers are read-only!
    await asyncio.Event().wait()  # stay in the room
```

- The errors are written ==into the shared document==, so every window shows the same red line
- It ==can't say `NG`==: by the time it sees an edit, everyone already has it

---

## Reject: The Commit

Closing the budget is ==not a CRDT edit==. It's one ordinary API call (the usual client-server flow!), so it ==can say `NG`==.

```python {all|3-5|6-9}
@app.post("/api/rooms/{room}/close", status_code=201)
async def close(room: Room) -> dict[str, int]:
    found = websocket_server.rooms[f"/ws/{room}"]  # the server's own copy of the room
    values = found.ydoc.get("budget", type=Map).to_py()
    values["expenses"] = found.ydoc.get("expenses", type=Array).to_py()
    try:
        budget = Budget.model_validate(values)  # the same Pydantic model
    except ValidationError as error:
        raise RequestValidationError(error.errors()) from None  # 422
    database.append(budget)
    return {"id": len(database)}
```

- It checks ==the server's own copy== of the room, not a copy that some browser sends
- To fix the budget, you can't un-merge. You can only ==add a new edit==, which merges like any other

---

## Where Should Validation Happen?

The same Pydantic model can be in three places for three different "activities".

| Where                     | Job                                                     | Can it say `NG`?                   | Cost                                                                           |
| ------------------------- | ------------------------------------------------------- | ---------------------------------- | ------------------------------------------------------------------------------ |
| **Validator in the room** | ==Flag==: everyone sees the merged draft's errors, live | No, the edit has already been done | Offline copies get no feedback until they reconnect                            |
| **In the browser**        | ==Guide==: instant feedback while typing, even offline  | No, it only sees ==your== copy     | Rules in a second "location" (Zod, Valibot, etc), or a big download (Pyodide) |
| **At the commit**         | ==Reject==: nothing invalid is saved                    | ==Yes==, the only place that can   | Errors show up late, at submit time                                            |

**Use the CRDT for drafts, and your validated API for commits.**

---
layout: section
---

## Conclusion

Learnings, key takeaways, and what's next.

<!-- Part 5 - 3 min - starts around 20:00 -->

---
transition: fade-out
---

## Summary and Learnings

- CRDT is the right data structure for your application if your use-case is fully collaborative and needs to guarantee that everyone ends up with the same data
- Choosing the right CRDT data structure is important because it's choosing how it's going to be merged
- Just because the data has converged does not mean it's correct, rules about ==everything together== can break after a merge, even when every edit was valid
- You cannot reject an edit after it has merged (although you can create another edit), so you need to decide where validation happens

Of course, additionally, learning about CRDT has caused me to also contribute to the relevant repositories!

- [`y-crdt/pycrdt-websocket#153`](https://github.com/y-crdt/pycrdt-websocket/pull/153)
- [`y-crdt/pycrdt-websocket#154`](https://github.com/y-crdt/pycrdt-websocket/pull/154)
- [`y-crdt/pycrdt-websocket/GHSA-qfr9-88xj-hqm2`](https://github.com/y-crdt/pycrdt-websocket/security/advisories/GHSA-qfr9-88xj-hqm2)

---

## One More Thing: The Demo Was a Test

Every step today was driven by a Python ==Playwright== script, with a pause before each step 🤫

```python
step(a, "B reconnects: every expense survives, and the total is over the limit")
toggle(b, "connected")
for page in (a, b):
    expect(page.get_by_test_id("expense")).to_have_count(3)
    expect_total(page, "Total ¥115,000 of ¥100,000")
    expect(page.get_by_test_id("form-error")).to_contain_text("over the limit")
```

- `uv run stage.py team-trip --check` runs the same script headless with assertions, so ==the demo is also the test==. I ran it before every change
- The one step I can't predict (who wins the rename) is asserted as the CRDT promise itself, not "one wins", but ==both parties agree==

---
layout: quote
---

"CRDTs guarantee that everyone ends up with the same data, not that the data is correct. So, make the commit the place that can say `NG`."

---

## Future Exploration

- See how big Pyodide is (we can know that offline copies get feedback too)
- Save the rooms with a store like ==pycrdt-store== (SQLite), so that budgets survive server restarts
- Make the limit survive merges by design by giving each person an ==allowance== (bounded counters), so everyone can check their own share offline
- Compare with other CRDT libraries, such as ==Automerge== and ==Loro==
- Look into research that enforces rules like this automatically, such as ==LoRe== (ECOOP 2023)

---
layout: two-cols-header
---

## Supplementary Materials

:: left ::

The slides and the source code of the demo are available in:

https://github.com/lauslim12/pycrdt-conflict-free-trip-budget

:: right ::

<QRCode value="https://github.com/lauslim12/pycrdt-conflict-free-trip-budget" label="QR code to the demo repository on GitHub" />

---
transition: fade-out
---

## References

- Shapiro, Preguiça, Baquero, & Zawirski, "Conflict-Free Replicated Data Types" (SSS 2011)
- Shapiro, Preguiça, Baquero, & Zawirski, "A Comprehensive Study of Convergent and Commutative Replicated Data Types" (INRIA, 2011)
- Roh, Jeon, Kim, & Lee, "Replicated Abstract Data Types: Building Blocks for Collaborative Applications" (JPDC 2011): RGA
- Brown, Cribbs, Meiklejohn, & Elliott, "Riak DT Map: A Composable, Convergent Replicated Dictionary" (PaPEC 2014)
- Nicolaescu, Jahns, Derntl, & Klamma, "Near Real-Time Peer-to-Peer Shared Editing on Extensible Data Types" (GROUP 2016): YATA, the algorithm behind Yjs
- Kleppmann, Wiggins, van Hardenberg, & McGranaghan, "Local-First Software: You Own Your Data, in Spite of the Cloud" (Onward! 2019)
- Bailis et al., "Coordination Avoidance in Database Systems" (VLDB 2015): invariant confluence
- Haas et al., "LoRe: A Programming Model for Verifiably Safe Local-First Software" (ECOOP 2023)
- Wallace, "How Figma's Multiplayer Technology Works" (Figma Blog, 2019)

---

## Credits

Special thanks to all the people who made and released these awesome resources for free:

- Slides made with ==Slidev== and the ==supa11y== theme
- The demo is built with ==Yjs==, ==pycrdt==, ==pycrdt-websocket==, ==FastAPI==, ==Pydantic==, and ==Playwright==

---
layout: cover
---

# Thanks!

Any questions?

You can find me at:

GitHub: **@lauslim12** • StackOverflow: **Nicholas**

---
layout: two-cols-header
---

## HENNGE K.K.

:: left ::

**Company**

A publicly traded (上場企業) cloud security B2B company in Tokyo, Japan that has been in business since 1996.

**Hiring**

We're English first and are hiring for full-time engineering positions and internship positions. Passionate talents are always welcome!

**How To?**

Contact me for further information, or scan the QR code!

:: right ::

<QRCode value="https://challenge.hennge.com/?entry-code=PYCON-MINI-TOKYO-2026" label="QR code to the HENNGE recruitment page" />

https://challenge.hennge.com/?entry-code=PYCON-MINI-TOKYO-2026
