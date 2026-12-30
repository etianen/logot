Using with AnyIO
================

.. currentmodule:: logot

Use :func:`logot.anyio.create_anyio_waiter` to run the same :meth:`Logot.await_for`
test on asyncio and Trio. The factory chooses the waiter when a test starts waiting,
so it can follow the active backend even when the configuration is shared.


Installing
----------

Install the ``anyio`` extra for asyncio:

.. code:: bash

   pip install 'logot[anyio]'

To test both backends, also install a compatible Trio version:

.. code:: bash

   pip install 'logot[anyio,trio]' 'anyio[trio]'


Enabling for pytest
-------------------

Set the waiter factory in your pytest configuration:

.. code:: ini

   [pytest]
   logot_async_waiter = logot.anyio.create_anyio_waiter

Use the AnyIO plugin to run an asynchronous test:

.. code:: python

   import logging

   import anyio
   import pytest

   from logot import Logot, logged

   async def start() -> None:
       logging.warning("App started")

   @pytest.mark.anyio
   async def test_start(logot: Logot) -> None:
       async with anyio.create_task_group() as tasks:
           tasks.start_soon(start)
           await logot.await_for(logged.warning("App started"))


Enabling manually
-----------------

Pass the same factory to :class:`Logot` or to a single :meth:`Logot.await_for` call:

.. code:: python

   from logot import Logot
   from logot.anyio import create_anyio_waiter

   logot = Logot(async_waiter=create_anyio_waiter)
