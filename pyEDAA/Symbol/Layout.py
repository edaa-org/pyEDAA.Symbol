# ==================================================================================================================== #
#              _____ ____    _        _      ____                  _           _                                       #
#  _ __  _   _| ____|  _ \  / \      / \    / ___| _   _ _ __ ___ | |__   ___ | |                                      #
# | '_ \| | | |  _| | | | |/ _ \    / _ \   \___ \| | | | '_ ` _ \| '_ \ / _ \| |                                      #
# | |_) | |_| | |___| |_| / ___ \  / ___ \ _ ___) | |_| | | | | | | |_) | (_) | |                                      #
# | .__/ \__, |_____|____/_/   \_\/_/   \_(_)____/ \__, |_| |_| |_|_.__/ \___/|_|                                      #
# |_|    |___/                                     |___/                                                               #
# ==================================================================================================================== #
# Authors:                                                                                                             #
#   Patrick Lehmann                                                                                                    #
#                                                                                                                      #
# License:                                                                                                             #
# ==================================================================================================================== #
# Copyright 2026-2026 Electronic Design Automation Abstraction (EDA²)                                                  #
#                                                                                                                      #
# Licensed under the Apache License, Version 2.0 (the "License");                                                      #
# you may not use this file except in compliance with the License.                                                     #
# You may obtain a copy of the License at                                                                              #
#                                                                                                                      #
#   http://www.apache.org/licenses/LICENSE-2.0                                                                         #
#                                                                                                                      #
# Unless required by applicable law or agreed to in writing, software                                                  #
# distributed under the License is distributed on an "AS IS" BASIS,                                                    #
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.                                             #
# See the License for the specific language governing permissions and                                                  #
# limitations under the License.                                                                                       #
#                                                                                                                      #
# SPDX-License-Identifier: Apache-2.0                                                                                  #
# ==================================================================================================================== #
#
"""
Adapters between symbols and the graph layouts and drawings of :mod:`pyTooling.Graph.Layout`.

A :class:`LayoutAdapter` lays out a vertex, whose value is a :class:`~pyEDAA.Symbol.Symbol`, as the symbol's box with
the symbol's ports at fixed positions; its methods are the callbacks of a layout. An edge names the ports it connects
by its key-value pairs ``sourcePort`` and ``destinationPort``. A :class:`SymbolCanvasBuilder` draws the laid out
symbols in a style.

.. code-block:: python

   from pyTooling.Graph.Layout.Layered import LayeredLayout, LayoutDirection
   from pyEDAA.Symbol.Layout           import LayoutAdapter, SymbolCanvasBuilder
   from pyEDAA.Symbol.Style            import IEEE91Style

   adapter = LayoutAdapter()
   layout =  LayeredLayout(
     direction=LayoutDirection.LeftToRight,
     label=adapter.Label, size=adapter.Size, ports=adapter.Ports, edgePort=adapter.EdgePort
   ).Compute(graph)
   canvas = SymbolCanvasBuilder(IEEE91Style()).Build(layout)
"""
from __future__                      import annotations

from typing                          import Hashable, Iterable, Optional as Nullable

from pyTooling.Common                import getFullyQualifiedName
from pyTooling.Decorators            import export, readonly
from pyTooling.MetaClasses           import ExtendedType
from pyTooling.Cartesian2D           import Size2D, Point2D, Corner
from pyTooling.Cartesian2D.Shapes    import Shape
from pyTooling.Cartesian2D.Drawing   import RGBAColor, LineStyle, Stroke, Fill, Marker, ArrowMarker
from pyTooling.Graph                 import Vertex, Edge
from pyTooling.Graph.Layout          import Port, PortSide, GraphLayout, VertexPlacement
from pyTooling.Graph.Layout.Drawing  import CanvasBuilder

from pyEDAA.Symbol                   import Symbol
from pyEDAA.Symbol.Style             import Style


# A class with a property named like a class - ``Style`` - can't name that class in the annotation of a field: the
# class body's namespace, where annotations are evaluated, binds the name to the property.
_Style = Style


@export
class LayoutAdapter(metaclass=ExtendedType, slots=True):
	"""
	Adapter between a graph, whose vertices hold symbols as values, and a graph layout.

	Its methods are the callbacks of :class:`~pyTooling.Graph.Layout.Layered.LayeredLayout`: :meth:`Label` for parameter
	``label``, :meth:`Size` for ``size``, :meth:`Ports` for ``ports`` and :meth:`EdgePort` for ``edgePort``. A vertex,
	whose value is a :class:`~pyEDAA.Symbol.Symbol`, is laid out as the symbol's box with the symbol's ports at fixed
	positions; any other vertex as the layout's default. An edge names the ports it connects by two key-value pairs,
	``sourcePort`` and ``destinationPort`` by default.

	A derived class overrides a method to adapt it, e.g. :meth:`Label` to give the symbols' vertices a label.
	"""

	_sourcePortKey:      str  #: Key of an edge's key-value pair naming the port at the edge's source.
	_destinationPortKey: str  #: Key of an edge's key-value pair naming the port at the edge's destination.

	def __init__(self, *, sourcePortKey: str = "sourcePort", destinationPortKey: str = "destinationPort") -> None:
		"""
		Initializes an adapter with the keys of the edges' key-value pairs naming the ports.

		:param sourcePortKey:      Optional, key of an edge's key-value pair naming the port at the edge's source.
		                           Default: ``"sourcePort"``.
		:param destinationPortKey: Optional, key of an edge's key-value pair naming the port at the edge's destination.
		                           Default: ``"destinationPort"``.
		:raises ValueError:        If parameter 'sourcePortKey' is None.
		:raises TypeError:         If parameter 'sourcePortKey' is not of type :class:`str`.
		:raises ValueError:        If parameter 'sourcePortKey' is empty.
		:raises ValueError:        If parameter 'destinationPortKey' is None.
		:raises TypeError:         If parameter 'destinationPortKey' is not of type :class:`str`.
		:raises ValueError:        If parameter 'destinationPortKey' is empty.
		"""
		for name, key in (
			("sourcePortKey",      sourcePortKey),
			("destinationPortKey", destinationPortKey)
		):
			if key is None:
				raise ValueError(f"Parameter '{name}' is None.")
			elif not isinstance(key, str):
				ex = TypeError(f"Parameter '{name}' is not of type 'str'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(key)}'.")
				raise ex
			elif key == "":
				raise ValueError(f"Parameter '{name}' is empty.")

		self._sourcePortKey =      sourcePortKey
		self._destinationPortKey = destinationPortKey

	@readonly
	def SourcePortKey(self) -> str:
		"""
		Read-only property to access the key naming the port at an edge's source (:attr:`_sourcePortKey`).

		:returns: The key of the edge's key-value pair.
		"""
		return self._sourcePortKey

	@readonly
	def DestinationPortKey(self) -> str:
		"""
		Read-only property to access the key naming the port at an edge's destination (:attr:`_destinationPortKey`).

		:returns: The key of the edge's key-value pair.
		"""
		return self._destinationPortKey

	def Label(self, vertex: Vertex) -> str:
		"""
		Return a vertex' label for a graph layout: none for a symbol, which draws its own texts.

		:param vertex: The vertex.
		:returns:      An empty text for a symbol, which takes no room in the box; else the vertex' value, its ID, or an
		               empty text, like the layout's default.
		"""
		value = vertex._value
		if isinstance(value, Symbol):
			return ""
		elif value is not None:
			return str(value)
		elif vertex._id is not None:
			return str(vertex._id)

		return ""

	def Size(self, vertex: Vertex) -> Nullable[Size2D[float]]:
		"""
		Return a vertex' box size for a graph layout.

		:param vertex: The vertex.
		:returns:      The symbol's box size (:meth:`Symbol.LayoutSize <pyEDAA.Symbol.Symbol.LayoutSize>`), or ``None``
		               for the layout's default size of a vertex, whose value is no symbol.
		"""
		value = vertex._value
		if isinstance(value, Symbol):
			return value.LayoutSize()

		return None

	def Ports(self, vertex: Vertex) -> Nullable[dict[str, Port]]:
		"""
		Return a vertex' named ports for a graph layout.

		:param vertex: The vertex.
		:returns:      The symbol's ports at fixed positions
		               (:meth:`Symbol.LayoutPorts <pyEDAA.Symbol.Symbol.LayoutPorts>`), or ``None`` for a vertex without
		               named ports, whose value is no symbol.
		"""
		value = vertex._value
		if isinstance(value, Symbol):
			return value.LayoutPorts()

		return None

	def EdgePort(self, vertex: Vertex, edge: Edge) -> Nullable[Hashable]:
		"""
		Return the name of the port an edge connects at a vertex.

		:param vertex: The vertex: the edge's source or destination.
		:param edge:   The edge.
		:returns:      The value of the edge's key-value pair :attr:`SourcePortKey` at its source,
		               :attr:`DestinationPortKey` at its destination, or ``None`` for no named port, if the edge has no
		               such pair.
		"""
		key = self._sourcePortKey if vertex is edge._source else self._destinationPortKey
		if key in edge:
			return edge[key]  # type: ignore[no-any-return]

		return None


@export
class SymbolCanvasBuilder(CanvasBuilder):
	"""
	Builds a canvas from a graph layout, drawing each vertex, whose value is a symbol, in a style.

	A symbol's vertex becomes the :class:`~pyTooling.Cartesian2D.Groups.Group2D` of :meth:`Style.Draw
	<pyEDAA.Symbol.Style.Style.Draw>` at the box' upper left corner, whose value is the vertex, with the vertex' ID as
	instance name. Its ports are the symbol's ports and the ends of edges at no named port, so the edges end at them.
	Any other vertex is drawn by :class:`~pyTooling.Graph.Layout.Drawing.CanvasBuilder`.
	"""

	_style: _Style  #: The style drawing the symbols.

	def __init__(
		self,
		style:           Style,
		*,
		margin:          float = 10,
		vertexStroke:    Stroke = Stroke(1, RGBAColor(0, 0, 0)),
		vertexFill:      Nullable[Fill] = None,
		labelFill:       Fill = Fill(RGBAColor(0, 0, 0)),
		edgeStroke:      Stroke = Stroke(1, RGBAColor(0, 0, 0)),
		junctionSize:    float = 5,
		groupStroke:     Stroke = Stroke(1, RGBAColor(0, 0, 0), LineStyle.Dashed),
		frameStroke:     Stroke = Stroke(1, RGBAColor(0, 0, 0)),
		vertexCorner:    Nullable[Corner] = None,
		edgeCorner:      Nullable[Corner] = None,
		edgeStartMarker: Nullable[Marker] = None,
		edgeEndMarker:   Nullable[Marker] = ArrowMarker()
	) -> None:
		"""
		Initializes a canvas builder drawing symbols in a style.

		The parameters but ``style`` are the ones of :class:`~pyTooling.Graph.Layout.Drawing.CanvasBuilder`.

		:param style:           The style drawing the symbols.
		:param margin:          Optional, distance between the layout and the canvas' border. Default: ``10``.
		:param vertexStroke:    Optional, outline of the boxes of other vertices. Default: a black line of width ``1``.
		:param vertexFill:      Optional, area of the boxes of other vertices. Default: ``None``, transparent.
		:param labelFill:       Optional, glyphs of the labels. Default: black.
		:param edgeStroke:      Optional, line of the edges. Default: a black line of width ``1``.
		:param junctionSize:    Optional, diameter of the dot marking a junction of a bus. Default: ``5``.
		:param groupStroke:     Optional, outline of the groups. Default: a dashed black line of width ``1``.
		:param frameStroke:     Optional, outline of the layout's frame. Default: a black line of width ``1``.
		:param vertexCorner:    Optional, corner form of the boxes of other vertices. Default: ``None``, sharp corners.
		:param edgeCorner:      Optional, corner form of the routes' bends. Default: ``None``, sharp bends.
		:param edgeStartMarker: Optional, marker at the start of the edges, or ``None`` for no marker. Default: ``None``.
		:param edgeEndMarker:   Optional, marker at the end of the edges, or ``None`` for no marker. Default: a filled
		                        arrowhead, 8 long and 6 wide.
		:raises ValueError:     If parameter 'style' is None.
		:raises TypeError:      If parameter 'style' is not of type :class:`~pyEDAA.Symbol.Style.Style`.
		"""
		super().__init__(
			margin=margin,
			vertexStroke=vertexStroke,
			vertexFill=vertexFill,
			labelFill=labelFill,
			edgeStroke=edgeStroke,
			junctionSize=junctionSize,
			groupStroke=groupStroke,
			frameStroke=frameStroke,
			vertexCorner=vertexCorner,
			edgeCorner=edgeCorner,
			edgeStartMarker=edgeStartMarker,
			edgeEndMarker=edgeEndMarker
		)

		if style is None:
			raise ValueError("Parameter 'style' is None.")
		elif not isinstance(style, Style):
			ex = TypeError("Parameter 'style' is not of type 'Style'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(style)}'.")
			raise ex

		self._style = style

	@readonly
	def Style(self) -> _Style:
		"""
		Read-only property to access the style drawing the symbols (:attr:`_style`).

		:returns: The style.
		"""
		return self._style

	def _DrawVertex(
		self,
		placement: VertexPlacement,
		edgeEnds:  Iterable[tuple[Hashable, PortSide, Point2D[float]]],
		layout:    GraphLayout,
		xOffset:   float,
		yOffset:   float
	) -> Shape[float]:
		"""
		Return the shape a vertex' placement becomes: the symbol drawn in the style, or the box of the base-class.

		:param placement: The vertex' placement.
		:param edgeEnds:  The ends of edges at the vertex, but at no named port: ID, side and position of each port.
		:param layout:    The layout.
		:param xOffset:   Offset of the layout's x-coordinates on the canvas.
		:param yOffset:   Offset of the layout's y-coordinates on the canvas.
		:returns:         The symbol's group, whose value is the vertex, or the base-class' box.
		"""
		vertex = placement._vertex
		symbol = vertex._value
		if not isinstance(symbol, Symbol):
			return super()._DrawVertex(placement, edgeEnds, layout, xOffset, yOffset)

		box =   placement._boundingBox
		ports = [self._DrawPort(placement, portID, side, position, xOffset, yOffset) for portID, side, position in edgeEnds]
		return self._style.Draw(  # type: ignore[return-value]
			symbol,
			box._minX + xOffset,
			box._minY + yOffset,
			name=None if vertex._id is None else str(vertex._id),
			ports=ports,
			value=vertex
		)
