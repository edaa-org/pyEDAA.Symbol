.. _ARITHMETIC:

Arithmetic Symbols
##################

Module :mod:`pyEDAA.Symbol.Arithmetic` holds the arithmetic symbols: operands ``a`` and ``b`` on the west side, the
result ``y`` on the east side, carries on the north (in) and south (out) side. A carry port is of kind
:attr:`PortKind.Carry <pyEDAA.Symbol.PortKind.Carry>`, its direction names it ``CI`` or ``CO``.

:class:`~pyEDAA.Symbol.Arithmetic.Adder` and :class:`~pyEDAA.Symbol.Arithmetic.Subtractor`
  |rarr| optional carry input ``ci`` and carry output ``co``.
:class:`~pyEDAA.Symbol.Arithmetic.Multiplier`
  |rarr| a result twice as wide as the operands, or of a given number of bits.
:class:`~pyEDAA.Symbol.Arithmetic.Comparator`
  |rarr| a one-bit result of a comparison (:class:`~pyEDAA.Symbol.Arithmetic.ComparisonOperation`).
:class:`~pyEDAA.Symbol.Arithmetic.ALU`
  |rarr| an operation select ``op``, optional carries and zero flag.
:class:`~pyEDAA.Symbol.Arithmetic.Shifter`
  |rarr| data ``a`` shifted or rotated by amount ``b`` (:class:`~pyEDAA.Symbol.Arithmetic.ShiftOperation`).

.. pytooling:canvas::
   :caption: An adder with carries, a multiplier, a comparator and an ALU.
   :margin:  4

   from pyEDAA.Symbol.Arithmetic import Adder, Multiplier, Comparator, ALU, ComparisonOperation
   from pyEDAA.Symbol.Style      import IEEE91Style, IEC60617Style

   canvas =  Canvas2D(YAxisDirection.Down)
   symbols = (
     Adder(8, carryIn=True, carryOut=True),
     Multiplier(8),
     Comparator(8, operation=ComparisonOperation.LessThan),
     ALU(16, carryIn=True, carryOut=True, zeroFlag=True)
   )
   for y, style in ((0, IEEE91Style()), (110, IEC60617Style())):
     x = 0.0
     for symbol in symbols:
       canvas.AddChild(symbol.Draw(style, x, y))
       x += symbol.Width + 40
