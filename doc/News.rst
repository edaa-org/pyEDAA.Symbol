.. _NEWS:

News
####

See :gh:`pyEDAA.Symbol Release Pages <edaa-org/pyEDAA.Symbol/releases>` for detail release notes on every release.


Version 0.x (2026)
******************

.. topic:: :gh:`v0.1.0 - unreleased <edaa-org/pyEDAA.Symbol/releases/v0.1.0>`

   .. rubric:: New Features

   * The package ``pyEDAA.Symbol``, a namespace package of :gh:`EDA² <edaa-org>`: Python 3.11 to 3.15 and pyTooling
     10.10 are required.
   * Schematic symbols (:ref:`SYMBOL`): a :class:`~pyEDAA.Symbol.Symbol` computes its box, its body and its ports
     (:class:`~pyEDAA.Symbol.SymbolPort`) from its parameters. Box and ports don't depend on the drawing style.
   * Buses and single-bit pins: parameter ``bits`` and property :attr:`~pyEDAA.Symbol.SymbolPort.Bits` of ports and
     symbols give the number of bits (``None`` = single-bit pin); ``Width`` and ``Height`` are the box' size.
   * Port kinds (:class:`~pyEDAA.Symbol.PortKind`): one flat enumeration of signal kinds, flags and interfaces
     (``Stream``, ``ConfigurationBus``, ``MemoryBus``); the direction is a separate attribute, a ``Carry`` port is
     labelled ``CI`` or ``CO`` by its direction.
   * Drawing styles (:ref:`STYLE`): :class:`~pyEDAA.Symbol.Style.IEEE91Style` (distinctive shapes of IEEE Std 91) and
     :class:`~pyEDAA.Symbol.Style.IEC60617Style` (rectangular shapes of IEC 60617-12) draw a symbol as a
     :class:`~pyTooling.Cartesian2D.Groups.Group2D` with its leads, bubbles, clock wedges, bus slashes and labels.
   * Catalogue: gates, tristate and bidirectional buffers, multiplexers, demultiplexers, decoders and encoders
     (:mod:`~pyEDAA.Symbol.Combinational`), flip-flops, latches, registers, counters and shift registers
     (:mod:`~pyEDAA.Symbol.Sequential`), adders, subtractors, multipliers, comparators, ALUs and shifters
     (:mod:`~pyEDAA.Symbol.Arithmetic`), RAMs, ROMs, FIFOs and register files (:mod:`~pyEDAA.Symbol.Memory`).
   * Layout (:ref:`LAYOUT`): :class:`~pyEDAA.Symbol.Layout.LayoutAdapter`, whose methods are the callbacks of
     :class:`~pyTooling.Graph.Layout.Layered.LayeredLayout`, and :class:`~pyEDAA.Symbol.Layout.SymbolCanvasBuilder`,
     which draws the laid out symbols in a style.

   .. rubric:: Documentation

   * The documentation is built with pyTooling.Sphinx: badges, dependency tables, and report pages of the unit tests,
     the code coverage and the documentation coverage.
