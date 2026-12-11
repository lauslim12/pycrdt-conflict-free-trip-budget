# Conflict-Free Isn't Error-Free

Conflict-Free Replicated Data Types (CRDT) for Real-Time Collaborative Applications, would be presented in a technical conference.

## About

This is a real-time budgeting application, built with Yjs, FastAPI as the server, Pydantic as the validation layer, and HTML/CSS for the web interface. The purpose of this application is to show that real-time budgeting is possible by utilizing the right data structure and to prove that conflict-free does not mean error free and some strategies to alleviate it.

## Packages

This repository is divided into three parts:

- `server`, that serves as the server of the budgeting application, built with FastAPI and `pycrdt`
- `slides`, the presentation slides
- `web`, the web frontend of the application, built with HTML + CSS + TypeScript (with Yjs)

To run this, we need to run the following commands:

```bash
# Once
cd web && pnpm install && pnpm build && cd ..   # builds the page into server/static/
cd server && uv run playwright install chromium # in case you haven't installed Playwright with the current version

# Terminal 1: the server
uv run fastapi dev main.py

# Terminal 2: the validator, which joins a room like a browser tab, `team-trip` can be any name that you like as long as it follows the constraints.
uv run validator.py team-trip

# Open http://localhost:8000/rooms/team-trip in two windows
# At the moment, I'm using the default port by FastAPI which is 8000.

# Terminal 3 (optional): the demo, as a script, in the same room as the validator
uv run stage.py team-trip           # two windows, one step per Resume click
uv run stage.py team-trip --check   # headless, asserting every step

# Tests, in case you want to experience my learning process
uv run pytest
```

I will explain the packages one by one.

### `server`

This is a FastAPI server that acts as the Budget Server and the demonstration. It also contains tests and a Validator Worker to showcase one of my strategies to validate CRDTs, which is by having a "member" joining a room and then validating it.

### `slides`

The slides, as noted in the presentation, are made with Slidev, an open source software. The slides themselves are in the format of a web application, built with Markdown and Vue. I aim to get them to `WCAG AAA` as much as possible.

To run the slides, you need to go to the `slides` folder and then:

```bash
pnpm install
pnpm dev
```

You can access the presenter mode, overview mode, model context protocol if you are using AI, or even export the slides in various formats.

To check for the accessibility, you need to run `pnpm a11y`.

### `web`

This is the page that people open in the browser: plain HTML, CSS, and one TypeScript file, with Yjs for the shared document. Every browser tab is one replica of the room, just like the validator. Yjs in the browser and `pycrdt` on the server speak the same update format over the websocket, so they merge each other's edits. The data only flows one way and edits only write to the shared document.

Nobody holds the actual document. The server, Validator Worker, and every tab each have their own copy of what they think how the room is supposed to be. The websocket only carries updates between the copies, and the CRDT makes them all end up the same, even after a tab has been offline.

One important thing that you may notice in `index.html` is that I use `data-testid` a lot, it's because I used them for the Playwright in `stage.py`.

The page never validates the budget itself. It shows the errors that the validator writes into the room's `errors` map, and "Close budget" asks the server, which can still reject the budget with a 422. Anything that comes from other peers or from the API is checked with Valibot before the page uses it.

There are two ways to run it, and both need the FastAPI server running on port `8000`:

```bash
pnpm build
pnpm dev
```

When you run `pnpm build`, it'll serve the build in `server`. This is intended to be served by FastAPI.

## Inspiration

The presentation itself is mostly inspired by my personal experience of sharing budgeting through trips, being curious of how realtime collaborative applications (like Google Workspace or Figma) works, and me looking through [`y-crdt/pycrdt-websocket`](https://github.com/y-crdt/pycrdt-websocket) repository to learn how Websockets work integrated with CRDT.

## License

The license of this project is MIT. Feel free to share with your friends and hopefully it helps you to learn CRDT too!
