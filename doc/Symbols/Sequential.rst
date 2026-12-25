.. _SEQUENTIAL:

Sequential Symbols
##################

Module :mod:`pyEDAA.Symbol.Sequential` holds the clocked symbols. Their clock input ``clk`` has a dynamic input
indicator (a wedge), and a bubble for the falling edge (:class:`~pyEDAA.Symbol.Sequential.ClockEdge`). A reset ``rst``
is on the south side, a preset ``set`` on the north side; both are asynchronous or synchronous
(:class:`~pyEDAA.Symbol.Sequential.ResetKind`), active high or active low.


.. _SEQUENTIAL/FlipFlops:

Flip-Flops, Latches and Registers
*********************************

:class:`~pyEDAA.Symbol.Sequential.DFlipFlop`, :class:`~pyEDAA.Symbol.Sequential.TFlipFlop` and
:class:`~pyEDAA.Symbol.Sequential.JKFlipFlop` differ in their data inputs. Each has an optional clock enable ``en``, an
optional inverted output ``qn``, an optional reset and preset. A :class:`~pyEDAA.Symbol.Sequential.Register` is a D
flip-flop of several bits, a :class:`~pyEDAA.Symbol.Sequential.Latch` has a gate ``g`` instead of a clock.

.. pytooling:canvas::
   :caption: D flip-flops with asynchronous active-low reset and with every option, a JK flip-flop and a latch.
   :margin:  4

   from pyEDAA.Symbol.Sequential import DFlipFlop, JKFlipFlop, Latch, ResetKind, ClockEdge
   from pyEDAA.Symbol.Style      import IEEE91Style, IEC60617Style

   canvas =  Canvas2D(YAxisDirection.Down)
   symbols = (
     DFlipFlop(reset=ResetKind.Asynchronous, activeLow=True),
     DFlipFlop(8, clockEdge=ClockEdge.Falling, enable=True, preset=ResetKind.Synchronous,
               reset=ResetKind.Synchronous, invertedOutput=True),
     JKFlipFlop(),
     Latch()
   )
   for y, style in ((0, IEEE91Style()), (120, IEC60617Style())):
     x = 0.0
     for symbol in symbols:
       canvas.AddChild(symbol.Draw(style, x, y))
       x += symbol.Width + 40
