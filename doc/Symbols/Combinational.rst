.. _COMBINATIONAL:

Combinational Symbols
#####################

Module :mod:`pyEDAA.Symbol.Combinational` holds the symbols without state.


.. _COMBINATIONAL/Gates:

Logic Gates
***********

A gate's class names its logic function: :class:`~pyEDAA.Symbol.Combinational.AndGate`,
:class:`~pyEDAA.Symbol.Combinational.NandGate`, :class:`~pyEDAA.Symbol.Combinational.OrGate`,
:class:`~pyEDAA.Symbol.Combinational.NorGate`, :class:`~pyEDAA.Symbol.Combinational.XorGate`,
:class:`~pyEDAA.Symbol.Combinational.XnorGate`, :class:`~pyEDAA.Symbol.Combinational.Buffer` and
:class:`~pyEDAA.Symbol.Combinational.Inverter`. Its parameters are the number of inputs, the inverted inputs and the
number of bits of a bitwise gate. A :class:`~pyEDAA.Symbol.Combinational.TristateBuffer` has an output enable on its
north side. A :class:`~pyEDAA.Symbol.Combinational.BidirectionalBuffer`, e.g. of an I/O pad, drives its
bidirectional port ``io`` (:attr:`PortDirection.InOut <pyEDAA.Symbol.PortDirection.InOut>`) from ``a`` while ``en`` is
active, and returns its value on ``y``.

.. pytooling:canvas::
   :caption: Gates, a 4-bit inverter, a tristate buffer with active-low enable and a bidirectional buffer.
   :margin:  4

   from pyEDAA.Symbol               import Activity
   from pyEDAA.Symbol.Combinational import AndGate, NorGate, XnorGate, Inverter, TristateBuffer, BidirectionalBuffer
   from pyEDAA.Symbol.Style         import IEEE91Style, IEC60617Style

   canvas =  Canvas2D(YAxisDirection.Down)
   symbols = (
     AndGate(3), NorGate(invertedInputs=[0]), XnorGate(), Inverter(4),
     TristateBuffer(enableActivity=Activity.LowActive),
     BidirectionalBuffer()
   )
   for y, style in ((0, IEEE91Style()), (80, IEC60617Style())):
     x = 0.0
     for symbol in symbols:
       canvas.AddChild(symbol.Draw(style, x, y))
       x += symbol.Width + 30


.. _COMBINATIONAL/Multiplexers:

Multiplexers and Coders
***********************

A :class:`~pyEDAA.Symbol.Combinational.Multiplexer` has data inputs ``d0``, ``d1``, ..., a select ``sel`` of
``ceil(log2(n))`` bits on the south side and the output ``y``. A :class:`~pyEDAA.Symbol.Combinational.Demultiplexer` has
the data input ``a``, the select and the data outputs ``y0``, ``y1``, .... Both derive from
:class:`~pyEDAA.Symbol.Combinational.MultiplexerBase`, but neither is the other:

.. code-block:: text

   Symbol
   └── MultiplexerBase      data ports on the wide side, select sel, SelectBits
       ├── Multiplexer      d0 .. dn-1 (west), y (east)
       └── Demultiplexer    a (west), y0 .. yn-1 (east)

A :class:`~pyEDAA.Symbol.Combinational.Decoder` turns an ``n``-bit input into ``2^n`` outputs, an
:class:`~pyEDAA.Symbol.Combinational.Encoder` (priority encoder) the index of its highest active input into a binary
output.

.. pytooling:canvas::
   :caption: A 4:1 multiplexer of 8 bits, a 1:3 demultiplexer, a 2-bit decoder with enable and a 4-input encoder.
   :margin:  4

   from pyEDAA.Symbol.Combinational import Multiplexer, Demultiplexer, Decoder, Encoder
   from pyEDAA.Symbol.Style         import IEEE91Style, IEC60617Style

   canvas =  Canvas2D(YAxisDirection.Down)
   symbols = (Multiplexer(4, bits=8), Demultiplexer(3), Decoder(2, enable=True), Encoder(4))
   for y, style in ((0, IEEE91Style()), (110, IEC60617Style())):
     x = 0.0
     for symbol in symbols:
       canvas.AddChild(symbol.Draw(style, x, y))
       x += symbol.Width + 40
