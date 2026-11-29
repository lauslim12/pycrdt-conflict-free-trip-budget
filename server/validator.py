import asyncio
import os
import sys

import httpx
from httpx_ws import AsyncWebSocketSession, HTTPXWSException, aconnect_ws
from models import Room, errors_for, values_of
from pycrdt import Doc, Map, Provider
from pycrdt.websocket.websocket import HttpxWebsocket
from pydantic import TypeAdapter

PORT = os.environ.get("PORT", "8000")


class Channel(HttpxWebsocket):
    """Properly sets `closed` when the connection drops, since `Provider` itself just stops silently. Maybe I can fix this upstream?"""

    def __init__(self, websocket: AsyncWebSocketSession, path: str) -> None:
        super().__init__(websocket, path)
        self.closed = asyncio.Event()

    async def __anext__(self) -> bytes:
        try:
            return await super().__anext__()
        except StopAsyncIteration:
            self.closed.set()
            raise


async def validate(room: Room) -> None:
    """Joins the room once, and flags errors until the connection drops."""
    async with aconnect_ws(f"http://localhost:{PORT}/ws/{room}") as websocket:
        doc = Doc()
        channel = Channel(websocket, f"/ws/{room}")

        async with Provider(doc, channel):
            # This Validator Worker reads and writes the `errors` (in addition to `budget` and `expenses` through `values_of`).
            errors = doc.get("errors", type=Map)

            def check() -> None:
                values = values_of(doc)
                new_errors = errors_for(values)
                if new_errors == errors.to_py():
                    return

                # In a single transction, we replace the `errors` with `new_errors`.
                # In case someone were to send a fabricated `form` or any errors it'll be repaired by the validator on the next transaction.
                with doc.transaction():
                    errors.clear()

                    for key, message in new_errors.items():
                        errors[key] = message

            # We need to run the `check` function right after any document change.
            # We use `call_soon` is that so it's scheduled because `pycrdt` observers are read only.
            loop = asyncio.get_running_loop()
            doc.observe(lambda _: loop.call_soon(check))

            # Make sure that our validator stays in the room.
            await channel.closed.wait()


async def main(room: Room) -> None:
    print(f"The Validator Worker (Flag) is running in room '{room}'.")

    # Might look weird, but the `while True` is essential so that it doesn't crash and so we can try to reconnect if necessary.
    while True:
        try:
            await validate(room)
        # the `*` is because `Provider` is running in a `TaskGroup`
        except* (httpx.TransportError, HTTPXWSException):
            pass

        print(
            "Validator Worker lost the connection to the server, reconnecting in 1 second..."
        )
        await asyncio.sleep(1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(
            "usage: uv run validator.py <room> (the room that you want in /rooms/<room>)"
        )

    # Validate the arguments.
    room = TypeAdapter(Room).validate_python(sys.argv[1])
    asyncio.run(main(room))
