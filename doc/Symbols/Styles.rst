.. _STYLE:

Drawing Styles
##############

A drawing style (:class:`~pyEDAA.Symbol.Style.Style`) draws a symbol into the symbol's box:
:meth:`Symbol.Draw(style, x, y, name=...) <pyEDAA.Symbol.Symbol.Draw>` returns a
:class:`~pyTooling.Cartesian2D.Groups.Group2D` of :mod:`pyTooling.Cartesian2D.Drawing` shapes, with a
:class:`~pyTooling.Cartesian2D.Shapes.Port` per symbol port. Any renderer of :mod:`pyTooling.Cartesian2D.Render`
writes it as SVG, TikZ or a matplotlib figure.

:class:`~pyEDAA.Symbol.Style.IEEE91Style`
  |rarr| the *distinctive shapes* of IEEE Std 91 for logic gates; multiplexers and demultiplexers are trapezoids.
:class:`~pyEDAA.Symbol.Style.IEC60617Style`
  |rarr| the *rectangular shapes* of IEC 60617-12 (DIN EN 60617-12): every symbol is a rectangle with a qualifying
  symbol (``&``, ``≥1``, ``=1``, ``1``, ``MUX``, ``Σ``, ...); clocked elements are labelled in the dependency notation
  (``C1``, ``1D``).

The styles are named after their standards. Other names for them are :term:`ANSI symbols` (a style named ``ANSIStyle``)
for the distinctive shapes of IEEE Std 91, and :term:`IEC symbols` (a style named ``DINStyle``) for the rectangular
shapes of IEC 60617-12 and DIN EN 60617-12.

.. pytooling:canvas::
   :caption: AND, OR, XOR, NOT, a D flip-flop and a multiplexer: the same symbols in both styles.
   :margin:  4

   from pyEDAA.Symbol.Combinational import AndGate, OrGate, XorGate, Inverter, Multiplexer
   from pyEDAA.Symbol.Sequential    import DFlipFlop, ResetKind
   from pyEDAA.Symbol.Style         import IEEE91Style, IEC60617Style

   canvas =  Canvas2D(YAxisDirection.Down)
   symbols = (
     AndGate(), OrGate(), XorGate(), Inverter(), DFlipFlop(reset=ResetKind.Asynchronous), Multiplexer(4, width=8)
   )
   for y, style in ((0, IEEE91Style()), (110, IEC60617Style())):
     x = 0.0
     for symbol in symbols:
       canvas.AddChild(symbol.Draw(style, x, y + 12, name=symbol.__class__.__name__))
       x += symbol.Width + 30

The symbols, their boxes and their ports are the same in both styles: a layout computed once can be drawn in either
style.


.. _STYLE/Custom:

User-Defined Styles
*******************

A style derives from :class:`~pyEDAA.Symbol.Style.IEEE91Style` or :class:`~pyEDAA.Symbol.Style.IEC60617Style` and
overrides what it draws differently: a family's body (:meth:`~pyEDAA.Symbol.Style.Style.DrawGate`,
:meth:`~pyEDAA.Symbol.Style.Style.DrawMultiplexer`, :meth:`~pyEDAA.Symbol.Style.Style.DrawDemultiplexer`,
:meth:`~pyEDAA.Symbol.Style.Style.DrawBlock`), a port's label
(:meth:`~pyEDAA.Symbol.Style.Style.Label`) or a block's qualifier (:meth:`~pyEDAA.Symbol.Style.Style.Qualifier`).
Colors, line width and fonts are parameters of every style.

.. pytooling:canvas::
   :caption: A style deriving from IEEE91Style: rectangular multiplexers and blue bodies.
   :margin:  4

   from pyEDAA.Symbol.Combinational import Multiplexer, NandGate
   from pyEDAA.Symbol.Style         import IEEE91Style

   class MyStyle(IEEE91Style):
     def DrawMultiplexer(self, multiplexer):
       body = multiplexer.Body
       return [Rectangle(
         Point2D(body.MinX, body.MinY), Point2D(body.MaxX, body.MinY),
         Point2D(body.MaxX, body.MaxY), Point2D(body.MinX, body.MaxY),
         stroke=self.Stroke, fill=self.Fill
       )]

   style =  MyStyle(fill=Fill(RGBAColor(220, 235, 255)))
   canvas = Canvas2D(YAxisDirection.Down)
   canvas.AddChild(NandGate().Draw(style, 0, 12, name="u_nand"))
   canvas.AddChild(Multiplexer(4).Draw(style, 90, 12, name="u_mux"))
