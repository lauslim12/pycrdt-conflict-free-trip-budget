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

# Open http://localhost:8080/rooms/team-trip in two windows
# At the moment, I'm using the default port by FastAPI which is 8080.

# Terminal 3 (optional): the demo, as a script
uv run stage.py           # two windows, one step per Resume click
uv run stage.py --check   # headless, asserting every step

# Tests, in case you want to experience my learning process
uv run pytest
```

I will explain the packages one by one.

### `server`

This is a FastAPI server that acts as the Budget Server and the demonstration. It also contains tests and a Validator Worker to showcase one of my strategies to validate CRDTs, which is by having a "member" joining a room and then validating it.

## Inspiration

The presentation itself is mostly inspired by my personal experience of sharing budgeting through trips, being curious of how realtime collaborative applications (like Google Workspace or Figma) works, and me looking through [`y-crdt/pycrdt-websocket`](https://github.com/y-crdt/pycrdt-websocket) repository to learn how Websockets work integrated with CRDT.

## License

The license of this project is MIT. Feel free to share with your friends and hopefully it helps you to learn CRDT too!
