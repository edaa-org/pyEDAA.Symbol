.. _LAYOUT:

Layout and Drawing
##################

Module :mod:`pyEDAA.Symbol.Layout` connects symbols to the graph layouts of :mod:`pyTooling.Graph.Layout`. A vertex,
whose value is a symbol, is laid out as the symbol's box with the symbol's ports at fixed positions; an edge names the
ports it connects by its key-value pairs ``sourcePort`` and ``destinationPort``.

:func:`~pyEDAA.Symbol.Layout.layoutLabel`
  |rarr| for parameter ``label``: no label for a symbol, which draws its own texts.
:func:`~pyEDAA.Symbol.Layout.layoutSize`
  |rarr| for parameter ``size``: the symbol's box (:meth:`Symbol.LayoutSize <pyEDAA.Symbol.Symbol.LayoutSize>`).
:func:`~pyEDAA.Symbol.Layout.layoutPorts`
  |rarr| for parameter ``ports``: the symbol's ports (:meth:`Symbol.LayoutPorts <pyEDAA.Symbol.Symbol.LayoutPorts>`).
:func:`~pyEDAA.Symbol.Layout.layoutEdgePort`
  |rarr| for parameter ``edgePort``: the port an edge connects at a vertex.
:class:`~pyEDAA.Symbol.Layout.SymbolCanvasBuilder`
  |rarr| draws each symbol's vertex in a style, at the place the layout gave it.

.. pytooling:canvas::
   :caption: A multiplexer, a register and an AND gate laid out by LayeredLayout and drawn in the IEEE Std 91 style.
   :margin:  4

   from pyTooling.Graph                import Graph, Vertex
   from pyTooling.Graph.Layout         import LayoutDirection
   from pyTooling.Graph.Layout.Layered import LayeredLayout
   from pyEDAA.Symbol.Combinational    import Multiplexer, AndGate
   from pyEDAA.Symbol.Sequential       import Register, ResetKind
   from pyEDAA.Symbol.Layout           import layoutLabel, layoutSize, layoutPorts, layoutEdgePort, SymbolCanvasBuilder
   from pyEDAA.Symbol.Style            import IEEE91Style

   graph = Graph()
   mux =   Vertex(vertexID="u_mux", value=Multiplexer(2, width=8), graph=graph)
   acc =   Vertex(vertexID="u_acc", value=Register(8, enable=True, reset=ResetKind.Asynchronous), graph=graph)
   en =    Vertex(vertexID="u_en", value=AndGate(), graph=graph)
   mux.EdgeToVertex(acc, keyValuePairs={"sourcePort": "y", "destinationPort": "d"})
   en.EdgeToVertex(acc, keyValuePairs={"sourcePort": "y", "destinationPort": "en"})

   layout = LayeredLayout(
     direction=LayoutDirection.LeftToRight,
     label=layoutLabel, size=layoutSize, ports=layoutPorts, edgePort=layoutEdgePort
   ).Compute(graph)
   canvas = SymbolCanvasBuilder(IEEE91Style(), margin=16).Build(layout)
