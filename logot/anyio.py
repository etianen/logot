"""
Integration API for AnyIO.

.. seealso::

    See :doc:`/integrations/anyio` usage guide.
"""

from __future__ import annotations

from sniffio import current_async_library

from logot._asyncio import AsyncioWaiter
from logot._wait import AsyncWaiter


def create_anyio_waiter() -> AsyncWaiter:
    """
    Create a thread-safe waiter for the active AnyIO backend.

    The same configuration can be used for tests running on both asyncio and Trio.
    """
    if current_async_library() == "trio":
        from logot._trio import TrioWaiter

        return TrioWaiter()
    return AsyncioWaiter()
