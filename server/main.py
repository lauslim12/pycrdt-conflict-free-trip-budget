from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from models import Budget, Room, values_of
from pycrdt.websocket import ASGIServer, WebsocketServer
from pydantic import ValidationError

STATIC = Path(__file__).parent / "static"

# An in-memory database to store all of the committed data.
database: list[Budget] = []

websocket_server = WebsocketServer()


# Quite important code actually, mounted apps get no lifespan events, so the `WebsocketServer` starts and stops with the FastAPI app here.
@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None]:
    async with websocket_server:
        yield


app = FastAPI(lifespan=lifespan)

app.mount("/ws", ASGIServer(websocket_server))
app.mount("/static", StaticFiles(directory=STATIC))


@app.post("/api/rooms/{room}/close", status_code=201)
async def close_room_budget(room: Room) -> dict[str, int]:
    found = websocket_server.rooms.get(f"/ws/{room}")
    if found is None:
        raise HTTPException(404, "Nobody is in the room.")

    # Validate the server's own copy, not a copy a browser sends, it holds every edit that reached the room.
    values = values_of(found.ydoc)
    try:
        budget = Budget.model_validate(values)
    except ValidationError as error:
        raise RequestValidationError(error.errors()) from None

    database.append(budget)
    return {"id": len(database)}


@app.get("/api/rooms/{room}/connections")
async def connections(room: Room) -> dict[str, int]:
    found = websocket_server.rooms.get(f"/ws/{room}")
    return {"count": 0 if found is None else len(found.clients)}


@app.get("/api/budgets")
async def budgets() -> list[Budget]:
    return database


@app.get("/rooms/{room}")
async def room(room: Room) -> FileResponse:
    return FileResponse(STATIC / "index.html")


@app.get("/health")
async def health() -> str:
    return "OK"
