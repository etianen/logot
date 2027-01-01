from __future__ import annotations

from collections.abc import Callable

import anyio
import pytest

from logot import Captured, Logot, logged
from logot.anyio import AnyioWaiter
from tests import capture_soon, lines

pytestmark = pytest.mark.anyio


@pytest.fixture(scope="session")
def logot_async_waiter() -> Callable[[], AnyioWaiter]:
    return AnyioWaiter


async def test_await_for_pass_immediate(logot: Logot) -> None:
    logot.capture(Captured("INFO", "foo bar"))
    await logot.await_for(logged.info("foo bar"))


async def test_await_for_pass_soon(logot: Logot) -> None:
    capture_soon(logot, Captured("INFO", "foo bar"))
    await logot.await_for(logged.info("foo bar"))


async def test_await_for_fail(logot: Logot) -> None:
    logot.capture(Captured("INFO", "boom!"))
    with pytest.raises(AssertionError) as ex:
        await logot.await_for(logged.info("foo bar"), timeout=0.1)
    assert str(ex.value) == lines(
        "Not logged:",
        "",
        "[INFO] foo bar",
    )


async def test_await_for_cancel(logot: Logot) -> None:
    with anyio.move_on_after(0.1) as cancel_scope:
        await logot.await_for(logged.info("foo bar"))
    assert cancel_scope.cancelled_caught
