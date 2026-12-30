from __future__ import annotations

from sniffio import current_async_library

from logot._asyncio import AsyncioWaiter
from logot._wait import AsyncWaiter


class AnyioWaiter(AsyncWaiter):
    """
    A :class:`logot.AsyncWaiter` implementation for :mod:`anyio`.
    """

    __slots__ = ("_waiter",)

    def __init__(self) -> None:
        # Delegate to the native waiter for the running `anyio` backend.
        self._waiter: AsyncWaiter
        if current_async_library() == "trio":
            # Import `trio` support lazily, since it's an optional `anyio` backend.
            from logot._trio import TrioWaiter

            self._waiter = TrioWaiter()
        else:
            self._waiter = AsyncioWaiter()

    def release(self) -> None:
        self._waiter.release()

    async def wait(self, *, timeout: float) -> None:
        await self._waiter.wait(timeout=timeout)
