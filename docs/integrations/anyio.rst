Using with :mod:`anyio`
=======================

.. currentmodule:: logot

Use :meth:`Logot.await_for` to pause your test until the expected logs arrive or the ``timeout`` expires:

.. code:: python

   import logging

   import anyio
   import pytest

   from logot import Logot, logged

   async def start() -> None:
      logging.info("App started")

   @pytest.mark.anyio
   async def test_app(logot: Logot) -> None:
      async with anyio.create_task_group() as tasks:
         tasks.start_soon(start)
         await logot.await_for(logged.info("App started"))

:class:`logot.anyio.AnyioWaiter` selects the native waiter for the active :mod:`anyio` backend, so the same test can
run on both :mod:`asyncio` and :mod:`trio`.

.. note::

   Use the ``timeout`` argument to :meth:`Logot.await_for` to configure how long to wait before the test fails. This can
   be configured globally with the ``timeout`` argument to :class:`Logot`, defaulting to :attr:`Logot.DEFAULT_TIMEOUT`.

.. seealso::

   See :doc:`/log-pattern-matching` for examples of how to wait for logs that may arrive in an unpredictable order.


Installing
----------

Ensure :mod:`logot` is installed alongside a compatible :mod:`anyio` version by adding the ``anyio`` extra:

.. code:: bash

   pip install 'logot[anyio]'

To test both backends, also install a compatible :mod:`trio` version:

.. code:: bash

   pip install 'logot[anyio,trio]' 'anyio[trio]'

.. seealso::

   See :ref:`installing-extras` usage guide.


Enabling for :mod:`pytest`
--------------------------

Enable :mod:`anyio` support in your :external+pytest:doc:`pytest configuration <reference/customize>`:

.. code:: ini

   # pytest.ini or .pytest.ini
   [pytest]
   logot_async_waiter = logot.anyio.AnyioWaiter

.. code:: toml

   # pyproject.toml
   [tool.pytest.ini_options]
   logot_async_waiter = "logot.anyio.AnyioWaiter"

.. seealso::

   See :doc:`/using-pytest` usage guide.


Enabling for :mod:`unittest`
----------------------------

Enable :mod:`anyio` support in your :class:`logot.unittest.LogotTestCase`:

.. code:: python

   from logot.anyio import AnyioWaiter
   from logot.unittest import LogotTestCase

   class MyAppTest(LogotTestCase):
      logot_async_waiter = AnyioWaiter

.. seealso::

   See :doc:`/using-unittest` usage guide.


Enabling manually
-----------------

Enable :mod:`anyio` support for your :class:`Logot` instance:

.. code:: python

   from logot import Logot
   from logot.anyio import AnyioWaiter

   logot = Logot(async_waiter=AnyioWaiter)

Enable :mod:`anyio` support for a single :meth:`Logot.await_for` call:

.. code:: python

   await logot.await_for(logged.info("App started"), async_waiter=AnyioWaiter)

.. seealso::

   See :class:`Logot` and :meth:`Logot.await_for` API reference.
