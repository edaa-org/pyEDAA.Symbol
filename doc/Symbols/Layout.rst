.. _LAYOUT:

Layout and Drawing
##################

Module :mod:`pyEDAA.Symbol.Layout` connects symbols to the graph layouts of :mod:`pyTooling.Graph.Layout`. A
:class:`~pyEDAA.Symbol.Layout.LayoutAdapter` lays out a vertex, whose value is a symbol, as the symbol's box with the
symbol's ports at fixed positions; an edge names the ports it connects by its key-value pairs ``sourcePort`` and
``destinationPort`` (other keys are parameters of the adapter). The adapter's methods are the layout's callbacks:

:meth:`LayoutAdapter.Label <pyEDAA.Symbol.Layout.LayoutAdapter.Label>`
  |rarr| for parameter ``label``: no label for a symbol, which draws its own texts.
:meth:`LayoutAdapter.Size <pyEDAA.Symbol.Layout.LayoutAdapter.Size>`
  |rarr| for parameter ``size``: the symbol's box (:meth:`Symbol.LayoutSize <pyEDAA.Symbol.Symbol.LayoutSize>`).
:meth:`LayoutAdapter.Ports <pyEDAA.Symbol.Layout.LayoutAdapter.Ports>`
  |rarr| for parameter ``ports``: the symbol's ports (:meth:`Symbol.LayoutPorts <pyEDAA.Symbol.Symbol.LayoutPorts>`).
:meth:`LayoutAdapter.EdgePort <pyEDAA.Symbol.Layout.LayoutAdapter.EdgePort>`
  |rarr| for parameter ``edgePort``: the port an edge connects at a vertex.

A derived adapter overrides a method to change it, e.g. :meth:`~pyEDAA.Symbol.Layout.LayoutAdapter.Label`. A
:class:`~pyEDAA.Symbol.Layout.SymbolCanvasBuilder` draws each symbol's vertex in a style, at the place the layout gave
it.

.. pytooling:canvas::
   :caption: An accumulator laid out by LayeredLayout and drawn in the IEEE Std 91 style.
   :margin:  4

   from pyTooling.Graph                import Graph, Vertex
   from pyTooling.Graph.Layout         import LayoutDirection
   from pyTooling.Graph.Layout.Layered import LayeredLayout
   from pyEDAA.Symbol.Arithmetic       import Adder
   from pyEDAA.Symbol.Combinational    import Multiplexer, AndGate
   from pyEDAA.Symbol.Sequential       import Register, ResetKind
   from pyEDAA.Symbol.Layout           import LayoutAdapter, SymbolCanvasBuilder
   from pyEDAA.Symbol.Style            import IEEE91Style

   graph = Graph()
   mux =   Vertex(vertexID="u_mux", value=Multiplexer(2, bits=8), graph=graph)
   add =   Vertex(vertexID="u_add", value=Adder(8, carryOut=True), graph=graph)
   acc =   Vertex(vertexID="u_acc", value=Register(8, clockEnable=True, reset=ResetKind.Asynchronous), graph=graph)
   en =    Vertex(vertexID="u_en", value=AndGate(), graph=graph)
   mux.EdgeToVertex(add, keyValuePairs={"sourcePort": "y", "destinationPort": "a"})
   add.EdgeToVertex(acc, keyValuePairs={"sourcePort": "y", "destinationPort": "d"})
   en.EdgeToVertex(acc, keyValuePairs={"sourcePort": "y", "destinationPort": "ce"})

   adapter = LayoutAdapter()
   layout =  LayeredLayout(
     direction=LayoutDirection.LeftToRight,
     label=adapter.Label, size=adapter.Size, ports=adapter.Ports, edgePort=adapter.EdgePort
   ).Compute(graph)
   canvas = SymbolCanvasBuilder(IEEE91Style(), margin=16).Build(layout)
