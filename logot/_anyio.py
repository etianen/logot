from __future__ import annotations

import anyio
from anyio.lowlevel import current_token

from logot._wait import AsyncWaiter


class AnyioWaiter(AsyncWaiter):
    """
    A :class:`logot.AsyncWaiter` implementation for :mod:`anyio`.
    """

    __slots__ = ("_token", "_event")

    def __init__(self) -> None:
        self._token = current_token()
        self._event = anyio.Event()

    def release(self) -> None:
        self._token.try_run_sync_soon(self._event.set)

    async def wait(self, *, timeout: float) -> None:
        with anyio.move_on_after(timeout):
            await self._event.wait()
