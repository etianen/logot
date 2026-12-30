from __future__ import annotations

from collections.abc import Callable

import anyio
import pytest

from logot import AsyncWaiter, Captured, Logot, logged
from logot.anyio import create_anyio_waiter
from tests import capture_soon, lines

pytestmark = pytest.mark.anyio


@pytest.fixture(scope="session")
def logot_async_waiter() -> Callable[[], AsyncWaiter]:
    return create_anyio_waiter


async def test_await_for_from_task(logot: Logot) -> None:
    async def report() -> None:
        logot.capture(Captured("INFO", "ready"))

    async with anyio.create_task_group() as tasks:
        tasks.start_soon(report)
        await logot.await_for(logged.info("ready"))


async def test_await_for_from_thread(logot: Logot) -> None:
    capture_soon(logot, Captured("INFO", "ready"))
    await logot.await_for(logged.info("ready"))


async def test_timeout_and_reuse(logot: Logot) -> None:
    with pytest.raises(AssertionError) as ex:
        await logot.await_for(logged.info("missing"), timeout=0.01)
    assert str(ex.value) == lines("Not logged:", "", "[INFO] missing")
    logot.capture(Captured("INFO", "ready"))
    await logot.await_for(logged.info("ready"))


async def test_cancellation(logot: Logot) -> None:
    with anyio.move_on_after(0) as scope:
        await logot.await_for(logged.info("missing"))
    assert scope.cancel_called
    logot.capture(Captured("INFO", "ready"))
    await logot.await_for(logged.info("ready"))
