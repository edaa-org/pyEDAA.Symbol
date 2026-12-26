.. _SYMBOL:

Symbols
#######

A :class:`~pyEDAA.Symbol.Symbol` is a schematic symbol computed from its parameters: an AND gate from its number of
inputs, a multiplexer from its number of data inputs and its number of bits, a flip-flop from its clock edge, enable,
reset and preset. It has:

* a **box** (:attr:`~pyEDAA.Symbol.Symbol.Width`, :attr:`~pyEDAA.Symbol.Symbol.Height`): what a layout places;
* **ports** on the box' sides (:attr:`~pyEDAA.Symbol.Symbol.Ports`): what connections attach to;
* a **body** (:attr:`~pyEDAA.Symbol.Symbol.Body`): the area of the box, a drawing style draws the outline in. Between
  the body and the box are the ports' leads and bubbles.

Box, ports and body follow from the parameters only. A drawing style (:ref:`STYLE`) draws the shape into the box, so a
symbol laid out once can be drawn in any style.

.. pytooling:canvas::
   :caption: A 3-input AND gate with an inverted input: box (dashed), body (dotted) and ports.
   :margin:  4

   from pyEDAA.Symbol.Combinational import AndGate
   from pyEDAA.Symbol.Style         import IEEE91Style

   canvas = Canvas2D(YAxisDirection.Down)
   gate =   AndGate(3, invertedInputs=[1])
   body =   gate.Body
   Rectangle(Point2D(0, 0), Point2D(gate.Width, 0), Point2D(gate.Width, gate.Height), Point2D(0, gate.Height),
     stroke=Stroke(0.5, RGBAColor(0, 120, 215), LineStyle.Dashed), parent=canvas)
   Rectangle(Point2D(body.MinX, body.MinY), Point2D(body.MaxX, body.MinY), Point2D(body.MaxX, body.MaxY),
     Point2D(body.MinX, body.MaxY), stroke=Stroke(0.5, RGBAColor(200, 60, 60), LineStyle.Dotted), parent=canvas)
   canvas.AddChild(gate.Draw(IEEE91Style()))
   for port in gate:
     Circle(port.Position(), 1.5, fill=Fill(RGBAColor(0, 120, 215)), parent=canvas)


.. _SYMBOL/Ports:

Ports
*****

A :class:`~pyEDAA.Symbol.SymbolPort` has a name, a direction (:class:`~pyEDAA.Symbol.PortDirection`: ``In``, ``Out``
or the bidirectional ``InOut``; listed by :attr:`~pyEDAA.Symbol.Symbol.InputPorts`,
:attr:`~pyEDAA.Symbol.Symbol.OutputPorts` and :attr:`~pyEDAA.Symbol.Symbol.InOutPorts`), a side of the box
(:class:`~pyTooling.Graph.Layout.PortSide`) and an offset from the side's first corner, like a
:class:`pyTooling.Graph.Layout.Port` at a fixed position. Its kind (:class:`~pyEDAA.Symbol.PortKind`), e.g. a clock or a
reset, and its decorations are drawn by the style:

* an inverted port has a bubble;
* a clock input has a dynamic input indicator (a wedge), and a bubble, if it is triggered by the falling edge;
* a bus (a port with a number of bits, :attr:`~pyEDAA.Symbol.SymbolPort.Bits`, ``1`` .. ``N``) has a slash with its
  number of bits, written once per number; a single-bit pin (``bits=None``, the default) has none;
* a label is written inside the body next to the port.

.. code-block:: Python

   from pyEDAA.Symbol            import Activity
   from pyEDAA.Symbol.Sequential import DFlipFlop, ResetKind

   flipflop = DFlipFlop(8, reset=ResetKind.Asynchronous, resetActivity=Activity.LowActive)
   for port in flipflop:
     print(port)                     # <SymbolPort d[7:0] In West@12>, <SymbolPort clk In West@24>, ...

   print(flipflop["rst"].Inverted)   # True


.. _SYMBOL/Ports/Kinds:

Port kinds
==========

A port's kind (:class:`~pyEDAA.Symbol.PortKind`) is its role; the direction is a separate attribute, so a carry input
and a carry output are both of kind ``Carry``. A style names a carry port without a label by its direction: ``CI`` or
``CO``.

.. list-table::
   :header-rows: 1
   :widths: 25 75

   * - Group
     - Kinds
   * - Signals
     - ``Data``, ``Clock``, ``Enable``, ``Select``, ``Reset``, ``Set``, ``Clear``, ``Load``, ``Carry``, ``Address``,
       ``WriteEnable``, ``ReadEnable``
   * - Status and handshake flags
     - ``Status``, ``Interrupt``, ``Start``, ``Finish``, ``Busy``, ``Full``, ``Empty``, ``Valid``, ``Error``
   * - Interfaces (bundles of signals)
     - ``Stream`` (e.g. AXI4-Stream), ``ConfigurationBus`` (e.g. AXI4-Lite), ``MemoryBus`` (e.g. AXI4); an input is the
       sink or subordinate, an output the source or manager.

``Status`` is the kind of a flag without a more specific kind, e.g. an ALU's zero flag.


.. _SYMBOL/Layers:

Model, layout and drawing
*************************

:class:`~pyEDAA.Symbol.Symbol` and :class:`~pyEDAA.Symbol.SymbolPort` are the model: what a symbol *is* (box, body,
ports with direction, kind, inversion, number of bits and label), independent of a drawing style. The pyTooling ports
are two views derived from each symbol port; the symbol doesn't store them:

* :meth:`SymbolPort.LayoutPort <pyEDAA.Symbol.SymbolPort.LayoutPort>` returns a :class:`pyTooling.Graph.Layout.Port`
  (side, fixed offset) for the graph layout (:ref:`LAYOUT`);
* :meth:`Symbol.Draw <pyEDAA.Symbol.Symbol.Draw>` returns a :class:`~pyTooling.Cartesian2D.Groups.Group2D` with a
  :class:`pyTooling.Cartesian2D.Shapes.Port` (ID, offset, outward direction) per symbol port, where connections attach.

The style also builds the shapes from the model: the outline in the body, per port the lead, bubble, clock wedge, bus
slash and the label texts. As the symbol keeps no shapes, one symbol, laid out once, is drawn in any style
(:ref:`STYLE`).

.. figure:: /_static/SymbolLayers.*
   :alt: An OR gate and a D flip-flop in IEEE Std 91 style, and the same D flip-flop in IEC 60617-12 style, with
         colour-coded layers: box, body and symbol ports of the model, layout ports, and the outline, decoration, text
         and port shapes of the drawing.
   :width: 100%

   The layers of a symbol: dashed blue = :class:`~pyEDAA.Symbol.Symbol` box, green area =
   :attr:`Symbol.Body <pyEDAA.Symbol.Symbol.Body>`, red dots = :class:`~pyEDAA.Symbol.SymbolPort`, orange squares =
   :class:`pyTooling.Graph.Layout.Port`, black = outline shapes, orange lines = lead, bubble, wedge, slash, teal =
   :class:`~pyTooling.Cartesian2D.Drawing.Text` shapes, purple arrows = :class:`pyTooling.Cartesian2D.Shapes.Port` of
   the group. Drawn by :file:`tools/SymbolLayers.py`.


.. _SYMBOL/Families:

Families
********

The symbols are grouped in modules:

:ref:`COMBINATIONAL`
  |rarr| logic gates, tristate buffers, multiplexers and demultiplexers.
:ref:`SEQUENTIAL`
  |rarr| flip-flops, latches and registers.

A symbol drawn as a rectangle with a qualifying symbol, like a flip-flop, is a
:class:`~pyEDAA.Symbol.BlockSymbol`. :data:`pyEDAA.Symbol.Yosys.YOSYS_CELLS` maps the internal cells of Yosys, e.g.
``$adff``, to the symbol classes, and :data:`pyEDAA.Symbol.Yosys.YOSYS_BITS_PARAMETERS` names the cell parameter giving
the symbol's number of bits (``WIDTH`` or ``Y_WIDTH``).

