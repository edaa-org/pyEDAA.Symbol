.. _SEQUENTIAL:

Sequential Symbols
##################

Module :mod:`pyEDAA.Symbol.Sequential` holds the clocked symbols, triggered by the clock's edge or by its level. An
edge-triggered clock input ``clk`` has a dynamic input indicator (a wedge), and a bubble for the falling edge
(:class:`~pyEDAA.Symbol.Sequential.ClockEdge`). A reset ``rst`` is on the south side, a preset ``set`` on the north
side; both are asynchronous or synchronous (:class:`~pyEDAA.Symbol.Sequential.ResetKind`).

Each control input - reset, preset, clock enable and a latch's gate - is high-active or low-active on its own
(:class:`~pyEDAA.Symbol.Activity`), so any mixture is possible. A low-active input has a bubble.


.. _SEQUENTIAL/FlipFlops:

Flip-Flops, Latches and Registers
*********************************

:class:`~pyEDAA.Symbol.Sequential.DFlipFlop`, :class:`~pyEDAA.Symbol.Sequential.TFlipFlop` and
:class:`~pyEDAA.Symbol.Sequential.JKFlipFlop` differ in their data inputs. Each has an optional clock enable ``ce``, an
optional inverted output ``qn``, an optional reset and preset. A :class:`~pyEDAA.Symbol.Sequential.Register` is a D
flip-flop of a given number of bits, a :class:`~pyEDAA.Symbol.Sequential.Latch` has a gate ``g`` instead of a clock.

Flip-flops and latches are storage elements (:class:`~pyEDAA.Symbol.Sequential.StorageElement`): data inputs, a clock,
the output ``q``, an optional inverted output ``qn``, an optional reset and preset. A
:class:`~pyEDAA.Symbol.Sequential.FlipFlop` is triggered by the clock's edge
(:class:`~pyEDAA.Symbol.Sequential.EdgeTriggeredMixin`: clock edge and clock enable), a latch by the clock's level
(:attr:`~pyEDAA.Symbol.Sequential.Latch.GateActivity`). So a latch is a storage element, but no flip-flop.

.. inheritance-diagram:: pyEDAA.Symbol.Sequential.Register pyEDAA.Symbol.Sequential.TFlipFlop
                         pyEDAA.Symbol.Sequential.JKFlipFlop pyEDAA.Symbol.Sequential.Latch
   :parts: 1

.. pytooling:canvas::
   :caption: D flip-flops with asynchronous active-low reset and with every option, a JK flip-flop and a latch.
   :margin:  4

   from pyEDAA.Symbol            import Activity
   from pyEDAA.Symbol.Sequential import DFlipFlop, JKFlipFlop, Latch, ResetKind, ClockEdge
   from pyEDAA.Symbol.Style      import IEEE91Style, IEC60617Style

   canvas =  Canvas2D(YAxisDirection.Down)
   symbols = (
     DFlipFlop(reset=ResetKind.Asynchronous, resetActivity=Activity.LowActive),
     DFlipFlop(8, clockEdge=ClockEdge.Falling, clockEnable=True, preset=ResetKind.Synchronous,
               reset=ResetKind.Synchronous, invertedOutput=True),
     JKFlipFlop(),
     Latch()
   )
   for y, style in ((0, IEEE91Style()), (120, IEC60617Style())):
     x = 0.0
     for symbol in symbols:
       canvas.AddChild(symbol.Draw(style, x, y))
       x += symbol.Width + 40
