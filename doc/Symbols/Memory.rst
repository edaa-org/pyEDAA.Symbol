.. _MEMORY:

Memory Symbols
##############

Module :mod:`pyEDAA.Symbol.Memory` holds the memories. A memory has a number of words (``depth``) of a number of bits
(``dataWidth``); the address is ``ceil(log2(depth))`` bits wide. The qualifier names the kind and the organization, e.g.
``RAM 256×8``.

:class:`~pyEDAA.Symbol.Memory.RAM`
  |rarr| a single-port RAM: address, data, write enable and clock; data output.
:class:`~pyEDAA.Symbol.Memory.DualPortRAM`
  |rarr| a simple dual-port RAM: a write port and a read port with one clock.
:class:`~pyEDAA.Symbol.Memory.ROM`
  |rarr| a synchronous ROM: address and clock; data output.
:class:`~pyEDAA.Symbol.Memory.FIFO`
  |rarr| a synchronous FIFO: data, write and read enables, clock; data output and the flags full and empty.
:class:`~pyEDAA.Symbol.Memory.RegisterFile`
  |rarr| one write port and several read ports.

.. pytooling:canvas::
   :caption: A RAM, a FIFO and a register file with two read ports.
   :margin:  4

   from pyEDAA.Symbol.Memory import RAM, FIFO, RegisterFile
   from pyEDAA.Symbol.Style  import IEC60617Style

   canvas = Canvas2D(YAxisDirection.Down)
   x =      0.0
   for symbol in (RAM(256, 8), FIFO(16, 8), RegisterFile(32, 32)):
     canvas.AddChild(symbol.Draw(IEC60617Style(), x, 0))
     x += symbol.Width + 40
