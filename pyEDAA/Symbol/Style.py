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
Drawing styles of schematic symbols.

A style draws a symbol into the symbol's box: the outline in the body, the leads, bubbles, clock wedges, bus slashes and
labels at the ports. The box and the ports are the symbol's, so one symbol can be drawn in any style without laying it
out again.

* :class:`IEEE91Style` draws gates in the distinctive shapes of IEEE Std 91 and multiplexers as trapezoids.
* :class:`IEC60617Style` draws every symbol as a rectangle with a qualifying symbol (``&``, ``≥1``, ``=1``, ``1``) and
  names clock and data inputs of clocked elements in the dependency notation (``C1``, ``1D``) of IEC 60617-12.

A user-defined style derives from one of them and overrides a family's method, e.g. :meth:`Style.DrawGate`.
"""
from __future__                    import annotations

from typing                        import ClassVar, Iterable, Optional as Nullable

from pyTooling.Common              import getFullyQualifiedName
from pyTooling.Decorators          import export, readonly
from pyTooling.MetaClasses         import ExtendedType, abstractmethod
from pyTooling.Cartesian2D         import Element2D, BoundingBox2D, Point2D, Offset2D, CubicBezierSegment2D, \
                                          QuadraticBezierSegment2D, LineSegment2D as GeometricLineSegment2D
from pyTooling.Cartesian2D.Groups  import Group2D
from pyTooling.Cartesian2D.Shapes  import Port
from pyTooling.Cartesian2D.Drawing import RGBAColor, Stroke, Fill, Font, LineSegment2D, Circle, Path, Polygon, \
                                          Polyline, Rectangle, Text, TextAlignment, VerticalAnchor
from pyTooling.Graph.Layout        import PortSide

from pyEDAA.Symbol                 import PortDirection, PortKind, Symbol, SymbolPort, BlockSymbol
from pyEDAA.Symbol.Arithmetic      import Adder, Subtractor, Multiplier, Comparator, ALU
from pyEDAA.Symbol.Combinational   import LogicFunction, Decoder, Encoder
from pyEDAA.Symbol.Sequential      import ResetKind, StorageElement, Counter, ShiftRegister

__all__ = ["KAPPA"]

# A class with a property named like a class - ``Stroke``, ``Fill`` - can't name that class in the annotation of a
# field: the class body's namespace, where annotations are evaluated, binds the name to the property.
_Stroke = Stroke
_Fill =   Fill

KAPPA = 0.5523
"""Distance of a cubic Bézier curve's control points, as a factor of the radius, approximating a quarter circle."""


@export
class Style(metaclass=ExtendedType, slots=True):
	"""
	Abstract base-class of drawing styles.

	:meth:`Draw` draws any symbol: the symbol's :meth:`~pyEDAA.Symbol.Symbol._DrawBody` calls the style's method for its
	family, e.g. :meth:`DrawGate`, then the style decorates each port. Symbols drawn as a rectangle with a qualifying
	symbol, like flip-flops, adders or memories, are drawn by :meth:`DrawBlock`, which both styles share.
	"""

	_WEDGE: ClassVar[float] = 5.0  #: Half the width of a clock wedge (dynamic input indicator).
	_SLASH: ClassVar[float] = 2.5  #: Half the length of a bus slash.

	_stroke:        _Stroke          #: Outline of the bodies, leads and decorations.
	_fill:          Nullable[_Fill]  #: Area of the bodies and bubbles.
	_textFill:      _Fill            #: Glyphs of the texts.
	_labelFont:     Font             #: Font of the port labels and the instance name.
	_qualifierFont: Font             #: Font of qualifying symbols and operators.
	_bitsFont:      Font             #: Font of the numbers of bits at bus slashes.

	def __init__(
		self,
		*,
		stroke:        Stroke = Stroke(1.2, RGBAColor(32, 33, 36)),
		fill:          Nullable[Fill] = Fill(RGBAColor(255, 255, 255)),
		textFill:      Fill = Fill(RGBAColor(32, 33, 36)),
		labelFont:     Font = Font("sans-serif", 8),
		qualifierFont: Font = Font("sans-serif", 11, bold=True),
		bitsFont:      Font = Font("sans-serif", 6.5)
	) -> None:
		"""
		Initializes a drawing style.

		:param stroke:        Optional, outline of the bodies, leads and decorations. Default: 1.2 points, dark grey.
		:param fill:          Optional, area of the bodies and bubbles. Default: white.
		:param textFill:      Optional, glyphs of the texts. Default: dark grey.
		:param labelFont:     Optional, font of the port labels and the instance name. Default: 8 points sans-serif.
		:param qualifierFont: Optional, font of qualifying symbols and operators. Default: 11 points bold sans-serif.
		:param bitsFont:      Optional, font of the numbers of bits at bus slashes. Default: 6.5 points sans-serif.
		:raises ValueError:   If parameter 'stroke' is None.
		:raises TypeError:    If parameter 'stroke' is not of type :class:`~pyTooling.Cartesian2D.Drawing.Stroke`.
		:raises TypeError:    If parameter 'fill' is not of type :class:`~pyTooling.Cartesian2D.Drawing.Fill`.
		:raises ValueError:   If parameter 'textFill' is None.
		:raises TypeError:    If parameter 'textFill' is not of type :class:`~pyTooling.Cartesian2D.Drawing.Fill`.
		:raises ValueError:   If parameter 'labelFont' is None.
		:raises TypeError:    If parameter 'labelFont' is not of type :class:`~pyTooling.Cartesian2D.Drawing.Font`.
		:raises ValueError:   If parameter 'qualifierFont' is None.
		:raises TypeError:    If parameter 'qualifierFont' is not of type :class:`~pyTooling.Cartesian2D.Drawing.Font`.
		:raises ValueError:   If parameter 'bitsFont' is None.
		:raises TypeError:    If parameter 'bitsFont' is not of type :class:`~pyTooling.Cartesian2D.Drawing.Font`.
		"""
		if stroke is None:
			raise ValueError("Parameter 'stroke' is None.")
		elif not isinstance(stroke, Stroke):
			ex = TypeError("Parameter 'stroke' is not of type 'Stroke'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(stroke)}'.")
			raise ex

		if fill is not None and not isinstance(fill, Fill):
			ex = TypeError("Parameter 'fill' is not of type 'Fill'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(fill)}'.")
			raise ex

		if textFill is None:
			raise ValueError("Parameter 'textFill' is None.")
		elif not isinstance(textFill, Fill):
			ex = TypeError("Parameter 'textFill' is not of type 'Fill'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(textFill)}'.")
			raise ex

		for name, font in (
			("labelFont",     labelFont),
			("qualifierFont", qualifierFont),
			("bitsFont",      bitsFont)
		):
			if font is None:
				raise ValueError(f"Parameter '{name}' is None.")
			elif not isinstance(font, Font):
				ex = TypeError(f"Parameter '{name}' is not of type 'Font'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(font)}'.")
				raise ex

		self._stroke =        stroke
		self._fill =          fill
		self._textFill =      textFill
		self._labelFont =     labelFont
		self._qualifierFont = qualifierFont
		self._bitsFont =      bitsFont

	@readonly
	def Stroke(self) -> _Stroke:
		"""
		Read-only property to access the outline of the bodies, leads and decorations (:attr:`_stroke`).

		:returns: The stroke.
		"""
		return self._stroke

	@readonly
	def Fill(self) -> Nullable[_Fill]:
		"""
		Read-only property to access the area of the bodies and bubbles (:attr:`_fill`).

		:returns: The fill, or ``None`` for transparent bodies.
		"""
		return self._fill

	def Draw(
		self,
		symbol: Symbol,
		x:      float = 0.0,
		y:      float = 0.0,
		*,
		name:   Nullable[str] = None,
		ports:  Nullable[Iterable[Port[float]]] = None,
		value:  object = None
	) -> Group2D[float]:
		"""
		Draw a symbol.

		The group holds the body's shapes, then per port its lead, bubble, clock wedge, bus slash and label, then the
		instance name above the box. It has a :class:`~pyTooling.Cartesian2D.Shapes.Port` per symbol port, by the port's
		name, pointing out of the box, so connections attach to it and it moves with the group.

		:param symbol:      The symbol to draw.
		:param x:           Optional, x-coordinate of the box' upper left corner. Default: ``0.0``.
		:param y:           Optional, y-coordinate of the box' upper left corner. Default: ``0.0``.
		:param name:        Optional, instance name written above the box. Default: ``None``, no name.
		:param ports:       Optional, further ports of the group, e.g. ends of connections at no symbol port. Default:
		                    ``None``.
		:param value:       Optional, value of the group, e.g. the graph's vertex. Default: ``None``.
		:returns:           A group at ``(x, y)`` in the symbol's coordinates (y-axis pointing down).
		:raises ValueError: If parameter 'symbol' is None.
		:raises TypeError:  If parameter 'symbol' is not of type :class:`~pyEDAA.Symbol.Symbol`.
		:raises TypeError:  If parameter 'name' is not of type :class:`str`.
		"""
		if symbol is None:
			raise ValueError("Parameter 'symbol' is None.")
		elif not isinstance(symbol, Symbol):
			ex = TypeError("Parameter 'symbol' is not of type 'Symbol'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(symbol)}'.")
			raise ex

		if name is not None and not isinstance(name, str):
			ex = TypeError("Parameter 'name' is not of type 'str'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(name)}'.")
			raise ex

		children =   list(symbol._DrawBody(self))
		groupPorts = []
		for port in symbol._ports.values():
			children.extend(self._DrawPort(symbol, port))
			position = port.Position()
			groupPorts.append(Port(port._name, Offset2D(position._x, position._y), direction=port.Outward))

		if name is not None:
			children.append(Text(
				Point2D(symbol._width / 2, -4.0),
				name,
				font=self._labelFont,
				alignment=TextAlignment.Center,
				anchor=VerticalAnchor.Bottom,
				fill=self._textFill
			))

		if ports is not None:
			groupPorts.extend(ports)

		return Group2D(Offset2D(x, y), children, ports=groupPorts, value=value)

	def Reach(self, symbol: Symbol, port: SymbolPort) -> float:
		"""
		Return the distance from a port to the symbol's body.

		:param symbol: The symbol.
		:param port:   The symbol's port.
		:returns:      The distance from the port's position to the body's bounding box, along the port's side's normal.
		"""
		body = symbol._body
		side = port._side
		if side is PortSide.West:
			return body._minX
		elif side is PortSide.East:
			return symbol._width - body._maxX
		elif side is PortSide.North:
			return body._minY

		return symbol._height - body._maxY

	def Label(self, symbol: Symbol, port: SymbolPort) -> Nullable[str]:
		"""
		Return the label written next to a port.

		A carry port without a label is named by its direction: ``CI`` for a carry input, ``CO`` for a carry output.

		:param symbol: The symbol.
		:param port:   The symbol's port.
		:returns:      The port's label, or ``None`` for no label.
		"""
		if port._label is None and port._kind is PortKind.Carry:
			return "CI" if port._direction is PortDirection.In else "CO"

		return port._label

	def Qualifier(self, symbol: BlockSymbol) -> str:
		"""
		Return the qualifying symbol written in a block symbol.

		:param symbol: The block symbol.
		:returns:      The symbol's qualifier (:attr:`BlockSymbol.Qualifier <pyEDAA.Symbol.BlockSymbol.Qualifier>`).
		"""
		return symbol.Qualifier

	@abstractmethod
	def DrawGate(self, gate: Symbol) -> list[Element2D[float]]:
		"""
		Return the body of a logic gate.

		:param gate: The gate, a :class:`~pyEDAA.Symbol.Combinational.Gate`.
		:returns:    The outline and texts in the gate's body.
		"""

	def GateReach(self, gate: Symbol, port: SymbolPort) -> float:
		"""
		Return the distance from a gate's port to the gate's outline.

		:param gate: The gate, a :class:`~pyEDAA.Symbol.Combinational.Gate`.
		:param port: The gate's port.
		:returns:    The distance to the body's bounding box (:meth:`Reach`).
		"""
		return self.Reach(gate, port)

	@abstractmethod
	def DrawBidirectionalBuffer(self, buffer: Symbol) -> list[Element2D[float]]:
		"""
		Return the body of a bidirectional buffer.

		:param buffer: The buffer, a :class:`~pyEDAA.Symbol.Combinational.BidirectionalBuffer`.
		:returns:      The outline and texts in the body.
		"""

	def BidirectionalBufferReach(self, buffer: Symbol, port: SymbolPort) -> float:
		"""
		Return the distance from a bidirectional buffer's port to its outline.

		:param buffer: The buffer, a :class:`~pyEDAA.Symbol.Combinational.BidirectionalBuffer`.
		:param port:   The buffer's port.
		:returns:      The distance to the body's bounding box (:meth:`Reach`).
		"""
		return self.Reach(buffer, port)

	@abstractmethod
	def DrawMultiplexer(self, multiplexer: Symbol) -> list[Element2D[float]]:
		"""
		Return the body of a multiplexer.

		:param multiplexer: The multiplexer, a :class:`~pyEDAA.Symbol.Combinational.Multiplexer`.
		:returns:           The outline and texts in the body.
		"""

	@abstractmethod
	def DrawDemultiplexer(self, demultiplexer: Symbol) -> list[Element2D[float]]:
		"""
		Return the body of a demultiplexer.

		:param demultiplexer: The demultiplexer, a :class:`~pyEDAA.Symbol.Combinational.Demultiplexer`.
		:returns:             The outline and texts in the body.
		"""

	def MultiplexerReach(self, multiplexer: Symbol, port: SymbolPort) -> float:
		"""
		Return the distance from a multiplexer's port to its outline.

		:param multiplexer: The multiplexer or demultiplexer.
		:param port:        Its port.
		:returns:           The distance to the body's bounding box (:meth:`Reach`).
		"""
		return self.Reach(multiplexer, port)

	def DrawBlock(self, symbol: BlockSymbol) -> list[Element2D[float]]:
		"""
		Return the body of a block symbol: a rectangle with the qualifying symbol.

		The qualifier is written at the top of the body, if the symbol reserves a row for it, else in the middle.

		:param symbol: The block symbol.
		:returns:      The rectangle and the qualifier (:meth:`Qualifier`), if it isn't empty.
		"""
		return self._Box(symbol._body, self.Qualifier(symbol), symbol._HEADER)

	def _Box(self, body: BoundingBox2D[float], qualifier: str, top: bool) -> list[Element2D[float]]:
		"""
		Return a rectangle in the style's stroke and fill, with a qualifying symbol.

		:param body:      The rectangle's bounding box.
		:param qualifier: The qualifying symbol, or an empty text for none.
		:param top:       If ``True``, the qualifier is written at the top of the rectangle, else in the middle.
		:returns:         The rectangle, and the qualifier, if it isn't empty.
		"""
		shapes: list[Element2D[float]] = [Rectangle(
			Point2D(body._minX, body._minY), Point2D(body._maxX, body._minY),
			Point2D(body._maxX, body._maxY), Point2D(body._minX, body._maxY),
			stroke=self._stroke,
			fill=self._fill
		)]
		if qualifier != "":
			x = (body._minX + body._maxX) / 2
			shapes.append(Text(
				Point2D(x, body._minY + 3.0) if top else Point2D(x, (body._minY + body._maxY) / 2),
				qualifier,
				font=self._qualifierFont,
				alignment=TextAlignment.Center,
				anchor=VerticalAnchor.Top if top else VerticalAnchor.Middle,
				fill=self._textFill
			))

		return shapes

	def _DrawPort(self, symbol: Symbol, port: SymbolPort) -> list[Element2D[float]]:
		"""
		Return the decorations of a port: lead, bubble, clock wedge, bus slash with its number of bits, and label.

		A bus' number of bits is written at the first bus port of each side and at every port, whose number of bits
		differs from the symbol's first output.

		:param symbol: The symbol.
		:param port:   The symbol's port.
		:returns:      The decorations in the symbol's coordinates.
		"""
		shapes: list[Element2D[float]] = []
		position = port.Position()
		outward =  port.Outward
		px =       position._x
		py =       position._y
		ix =       -outward._xOffset
		iy =       -outward._yOffset
		reach =    symbol._Reach(self, port)
		bubble =   2 * symbol._BUBBLE if port._inverted else 0.0
		lead =     reach - bubble

		if lead > 0.01:
			shapes.append(LineSegment2D(Point2D(px, py), Point2D(px + ix * lead, py + iy * lead), stroke=self._stroke))

		if port._inverted:
			center = Point2D(px + ix * (lead + symbol._BUBBLE), py + iy * (lead + symbol._BUBBLE))
			shapes.append(Circle(center, symbol._BUBBLE, stroke=self._stroke, fill=self._fill))

		if port._bits is not None:
			distance = min(4.0, max(lead, 2.0) / 2)
			sx =       px + ix * distance
			sy =       py + iy * distance
			slash =    self._SLASH
			shapes.append(LineSegment2D(
				Point2D(sx - slash, sy + slash),
				Point2D(sx + slash, sy - slash),
				stroke=self._stroke
			))
			if self._ShowBits(symbol, port):
				horizontal = port._side is PortSide.West or port._side is PortSide.East
				shapes.append(Text(
					Point2D(sx, sy - 4.0) if horizontal else Point2D(sx + 4.0, sy),
					str(port._bits),
					font=self._bitsFont,
					alignment=TextAlignment.Center if horizontal else TextAlignment.Left,
					anchor=VerticalAnchor.Bottom if horizontal else VerticalAnchor.Middle,
					fill=self._textFill
				))

		ex =    px + ix * reach
		ey =    py + iy * reach
		inset = 2.0
		if port._kind is PortKind.Clock:
			wedge = self._WEDGE
			if ix != 0:
				points = (Point2D(ex, ey - wedge), Point2D(ex + ix * wedge * 1.1, ey), Point2D(ex, ey + wedge))
			else:
				points = (Point2D(ex - wedge, ey), Point2D(ex, ey + iy * wedge * 1.1), Point2D(ex + wedge, ey))

			shapes.append(Polyline(points, stroke=self._stroke))
			inset = wedge * 1.1 + 2.0

		label = self.Label(symbol, port)
		if label is not None and label != "":
			if ix != 0:
				alignment = TextAlignment.Left if ix > 0 else TextAlignment.Right
				anchor =    VerticalAnchor.Middle
			else:
				alignment = TextAlignment.Center
				anchor =    VerticalAnchor.Top if iy > 0 else VerticalAnchor.Bottom

			shapes.append(Text(
				Point2D(ex + ix * inset, ey + iy * inset),
				label,
				font=self._labelFont,
				alignment=alignment,
				anchor=anchor,
				fill=self._textFill
			))

		return shapes

	@staticmethod
	def _ShowBits(symbol: Symbol, port: SymbolPort) -> bool:
		"""
		Return, if a bus port's number of bits is written.

		The number of bits is written once per number and side: at the symbol's first output, and at the first port of
		each side, whose number of bits differs from the first output's.

		:param symbol: The symbol.
		:param port:   A bus port.
		:returns:      ``True``, if the port is the first output or the first port of its side and number of bits, whose
		               number of bits differs from the first output's.
		"""
		outputs = symbol._outputPorts
		if len(outputs) > 0:
			main = outputs[0]
			if port is main:
				return True
			elif port._bits == main._bits:
				return False

		for other in symbol._ports.values():
			if other._side is port._side and other._bits == port._bits:
				return other is port

		return False  # pragma: no cover


@export
class IEEE91Style(Style):
	"""
	Drawing style with the distinctive shapes of IEEE Std 91 for logic gates.

	AND gates have a flat back and a round front, OR gates a concave back and a pointed front, XOR gates a second back
	line, buffers and inverters are triangles, a bidirectional buffer two triangles. Multiplexers and demultiplexers
	are trapezoids. Every other symbol is a block (:meth:`~Style.DrawBlock`).

	The distinctive shapes are also known as *ANSI symbols*, a style drawing them as ``ANSIStyle``.
	"""

	_BACK:      ClassVar[float] = 0.22  #: Depth of an OR gate's concave back, as a factor of the body's width.
	_XOR_SPACE: ClassVar[float] = 5.0   #: Distance of an XOR gate's second back line from its back.
	_SLANT:     ClassVar[float] = 10.0  #: Largest slant of a multiplexer's narrow side.

	def DrawGate(self, gate: Symbol) -> list[Element2D[float]]:
		"""
		Return the distinctive shape of a logic gate.

		:param gate: The gate, a :class:`~pyEDAA.Symbol.Combinational.Gate`.
		:returns:    The outline: a triangle, an AND or an OR shape, and an XOR gate's second back line.
		"""
		body =     gate._body
		x0 =       body._minX
		x1 =       body._maxX
		y0 =       body._minY
		h =        body._maxY - y0
		w =        x1 - x0
		function = gate._FUNCTION  # type: ignore[attr-defined]
		if function is LogicFunction.Buffer:
			return [Polygon(
				(Point2D(x0, y0), Point2D(x1, y0 + h / 2), Point2D(x0, y0 + h)),
				stroke=self._stroke,
				fill=self._fill
			)]

		if function is LogicFunction.And:
			r =  h / 2
			xc = x1 - r
			k =  r * KAPPA
			return [Path((
				GeometricLineSegment2D(Point2D(x0, y0), Point2D(xc, y0)),
				CubicBezierSegment2D(
					Point2D(xc, y0), Point2D(xc + k, y0), Point2D(x1, y0 + r - k), Point2D(x1, y0 + r)
				),
				CubicBezierSegment2D(
					Point2D(x1, y0 + r), Point2D(x1, y0 + r + k), Point2D(xc + k, y0 + h), Point2D(xc, y0 + h)
				),
				GeometricLineSegment2D(Point2D(xc, y0 + h), Point2D(x0, y0 + h)),
				GeometricLineSegment2D(Point2D(x0, y0 + h), Point2D(x0, y0))
			), closed=True, stroke=self._stroke, fill=self._fill)]

		k = w * self._BACK
		shapes: list[Element2D[float]] = [Path((
			CubicBezierSegment2D(
				Point2D(x0, y0), Point2D(x0 + w * 0.55, y0),
				Point2D(x1 - w * 0.12, y0 + h * 0.22), Point2D(x1, y0 + h / 2)
			),
			CubicBezierSegment2D(
				Point2D(x1, y0 + h / 2), Point2D(x1 - w * 0.12, y0 + h * 0.78),
				Point2D(x0 + w * 0.55, y0 + h), Point2D(x0, y0 + h)
			),
			QuadraticBezierSegment2D(Point2D(x0, y0 + h), Point2D(x0 + k, y0 + h / 2), Point2D(x0, y0))
		), closed=True, stroke=self._stroke, fill=self._fill)]
		if function is LogicFunction.Xor:
			xe = x0 - self._XOR_SPACE
			shapes.append(Path(
				(QuadraticBezierSegment2D(Point2D(xe, y0 + h), Point2D(xe + k, y0 + h / 2), Point2D(xe, y0)), ),
				stroke=self._stroke
			))

		return shapes

	def GateReach(self, gate: Symbol, port: SymbolPort) -> float:
		"""
		Return the distance from a gate's port to its distinctive outline.

		An input of an OR gate ends at the concave back, an input of an XOR gate at the second back line, the enable of a
		tristate buffer on the north side at the triangle's upper edge.

		:param gate: The gate, a :class:`~pyEDAA.Symbol.Combinational.Gate`.
		:param port: The gate's port.
		:returns:    The length of the port's lead and bubble.
		"""
		function = gate._FUNCTION  # type: ignore[attr-defined]
		body =     gate._body
		if port._side is PortSide.North and function is LogicFunction.Buffer:
			fraction = (port._offset - body._minX) / (body._maxX - body._minX)
			return body._minY + fraction * (body._maxY - body._minY) / 2
		elif port._side is not PortSide.West or function is LogicFunction.And or function is LogicFunction.Buffer:
			return self.Reach(gate, port)

		s =    (port._offset - body._minY) / (body._maxY - body._minY)
		back = 2 * (body._maxX - body._minX) * self._BACK * s * (1 - s)
		if function is LogicFunction.Xor:
			return body._minX - self._XOR_SPACE + back

		return body._minX + back

	def DrawBidirectionalBuffer(self, buffer: Symbol) -> list[Element2D[float]]:
		"""
		Return a bidirectional buffer's two triangles: the driver in the upper half points east, the receiver in the
		lower half points west.

		The driver's tip and the receiver's back are joined at the bidirectional port's height.

		:param buffer: The buffer, a :class:`~pyEDAA.Symbol.Combinational.BidirectionalBuffer`.
		:returns:      The two triangles and the line joining them.
		"""
		body = buffer._body
		x0 =   body._minX
		x1 =   body._maxX
		y0 =   body._minY
		h =    (body._maxY - y0) / 2
		return [
			Polygon(
				(Point2D(x0, y0), Point2D(x1, y0 + h / 2), Point2D(x0, y0 + h)),
				stroke=self._stroke,
				fill=self._fill
			),
			Polygon(
				(Point2D(x1, y0 + h), Point2D(x0, y0 + 3 * h / 2), Point2D(x1, y0 + 2 * h)),
				stroke=self._stroke,
				fill=self._fill
			),
			LineSegment2D(Point2D(x1, y0 + h / 2), Point2D(x1, y0 + h), stroke=self._stroke)
		]

	def BidirectionalBufferReach(self, buffer: Symbol, port: SymbolPort) -> float:
		"""
		Return the distance from a bidirectional buffer's port to its triangles.

		The enable on the north side ends at the driver's upper edge.

		:param buffer: The buffer, a :class:`~pyEDAA.Symbol.Combinational.BidirectionalBuffer`.
		:param port:   The buffer's port.
		:returns:      The length of the port's lead and bubble.
		"""
		body = buffer._body
		if port._side is PortSide.North:
			fraction = (port._offset - body._minX) / (body._maxX - body._minX)
			return body._minY + fraction * (body._maxY - body._minY) / 4

		return self.Reach(buffer, port)

	def _Slant(self, multiplexer: Symbol) -> float:
		"""
		Return the slant of a multiplexer's narrow side.

		:param multiplexer: The multiplexer or demultiplexer.
		:returns:           The vertical distance of the narrow side's corners from the wide side's corners.
		"""
		body = multiplexer._body
		return min(self._SLANT, (body._maxY - body._minY) / 4)

	def DrawMultiplexer(self, multiplexer: Symbol) -> list[Element2D[float]]:
		"""
		Return a multiplexer's trapezoid: the wide west side holds the data inputs, the narrow east side the output.

		:param multiplexer: The multiplexer, a :class:`~pyEDAA.Symbol.Combinational.Multiplexer`.
		:returns:           The trapezoid.
		"""
		body =   multiplexer._body
		s =      self._Slant(multiplexer)
		x0 =     body._minX
		x1 =     body._maxX
		y0 =     body._minY
		y1 =     body._maxY
		points = (Point2D(x0, y0), Point2D(x1, y0 + s), Point2D(x1, y1 - s), Point2D(x0, y1))

		return [Polygon(points, stroke=self._stroke, fill=self._fill)]

	def DrawDemultiplexer(self, demultiplexer: Symbol) -> list[Element2D[float]]:
		"""
		Return a demultiplexer's trapezoid: the narrow west side holds the input, the wide east side the data outputs.

		:param demultiplexer: The demultiplexer, a :class:`~pyEDAA.Symbol.Combinational.Demultiplexer`.
		:returns:             The trapezoid.
		"""
		body =   demultiplexer._body
		s =      self._Slant(demultiplexer)
		x0 =     body._minX
		x1 =     body._maxX
		y0 =     body._minY
		y1 =     body._maxY
		points = (Point2D(x0, y0 + s), Point2D(x1, y0), Point2D(x1, y1), Point2D(x0, y1 - s))

		return [Polygon(points, stroke=self._stroke, fill=self._fill)]

	def MultiplexerReach(self, multiplexer: Symbol, port: SymbolPort) -> float:
		"""
		Return the distance from a multiplexer's port to its trapezoid.

		A select input on the south side ends at the slanted bottom edge.

		:param multiplexer: The multiplexer or demultiplexer.
		:param port:        Its port.
		:returns:           The length of the port's lead.
		"""
		reach = self.Reach(multiplexer, port)
		if port._side is PortSide.South:
			return reach + self._Slant(multiplexer) / 2

		return reach


@export
class IEC60617Style(Style):
	"""
	Drawing style with the rectangular shapes of IEC 60617-12 (DIN EN 60617-12).

	Every symbol is a rectangle with a qualifying symbol: ``&`` for AND, ``≥1`` for OR, ``=1`` for XOR, ``1`` for a
	buffer or an inverter, ``MUX`` and ``DX`` for multiplexers and demultiplexers. A clocked element's clock input is
	named ``C1``, its data inputs ``1D``, ``1T``, ``1J`` and ``1K``: the inputs controlled by ``C1``.

	The rectangular shapes are also known as *IEC symbols*, a style drawing them as ``DINStyle``.
	"""

	_GATE_QUALIFIERS: ClassVar[dict[LogicFunction, str]] = {
		LogicFunction.Buffer: "1",
		LogicFunction.And:    "&",
		LogicFunction.Or:     "≥1",
		LogicFunction.Xor:    "=1"
	}  #: Qualifying symbols of the gates, by their logic function.
	_BLOCK_QUALIFIERS: ClassVar[dict[type, str]] = {
		Adder:      "Σ",
		Subtractor: "P-Q",
		Multiplier: "Π",
		Comparator: "COMP",
		ALU:        "ALU",
		Counter:    "CTR",
		Decoder:    "X/Y",
		Encoder:    "X/Y"
	}  #: Qualifying symbols of block symbols, by class; other blocks keep their qualifier.

	def DrawGate(self, gate: Symbol) -> list[Element2D[float]]:
		"""
		Return a gate's rectangle with the qualifying symbol of its logic function.

		:param gate: The gate, a :class:`~pyEDAA.Symbol.Combinational.Gate`.
		:returns:    The rectangle and the qualifier.
		"""
		return self._Box(gate._body, self._GATE_QUALIFIERS[gate._FUNCTION], True)  # type: ignore[attr-defined]

	def DrawBidirectionalBuffer(self, buffer: Symbol) -> list[Element2D[float]]:
		"""
		Return a bidirectional buffer's rectangle with the qualifying symbol of a buffer, ``1``.

		:param buffer: The buffer, a :class:`~pyEDAA.Symbol.Combinational.BidirectionalBuffer`.
		:returns:      The rectangle and the qualifier.
		"""
		return self._Box(buffer._body, "1", True)

	def DrawMultiplexer(self, multiplexer: Symbol) -> list[Element2D[float]]:
		"""
		Return a multiplexer's rectangle with the qualifying symbol ``MUX``.

		:param multiplexer: The multiplexer, a :class:`~pyEDAA.Symbol.Combinational.Multiplexer`.
		:returns:           The rectangle and the qualifier.
		"""
		return self._Box(multiplexer._body, "MUX", True)

	def DrawDemultiplexer(self, demultiplexer: Symbol) -> list[Element2D[float]]:
		"""
		Return a demultiplexer's rectangle with the qualifying symbol ``DX``.

		:param demultiplexer: The demultiplexer, a :class:`~pyEDAA.Symbol.Combinational.Demultiplexer`.
		:returns:             The rectangle and the qualifier.
		"""
		return self._Box(demultiplexer._body, "DX", True)

	def Qualifier(self, symbol: BlockSymbol) -> str:
		"""
		Return the qualifying symbol of IEC 60617-12 written in a block symbol.

		Adders are ``Σ``, subtractors ``P-Q``, multipliers ``Π``, comparators ``COMP``, counters ``CTR``, decoders and
		encoders ``X/Y``, shift registers ``SRG`` followed by the number of bits. Other blocks keep their qualifier.

		:param symbol: The block symbol.
		:returns:      The qualifier.
		"""
		if isinstance(symbol, ShiftRegister):
			return f"SRG{1 if symbol._bitWidth is None else symbol._bitWidth}"

		for cls in type(symbol).__mro__:
			if cls in self._BLOCK_QUALIFIERS:
				return self._BLOCK_QUALIFIERS[cls]

		return symbol.Qualifier

	def Label(self, symbol: Symbol, port: SymbolPort) -> Nullable[str]:
		"""
		Return a port's label in the dependency notation of IEC 60617-12.

		A flip-flop's clock, or a latch's gate, is ``C1``; its data inputs and its synchronous reset and preset are
		``1`` followed by their label (``1D``, ``1T``, ``1J``, ``1K``, ``1R``, ``1S``): the inputs controlled by ``C1``.
		A select input is ``G``. Other ports keep their label of :meth:`Style.Label`.

		:param symbol: The symbol.
		:param port:   The symbol's port.
		:returns:      The label, or ``None`` for no label.
		"""
		if isinstance(symbol, StorageElement):
			if port._name == symbol._CLOCK:
				return "C1"
			elif port._kind is PortKind.Data and port._direction is PortDirection.In:
				return f"1{port._label}"
			elif port._kind is PortKind.Reset and symbol._reset is ResetKind.Synchronous:
				return "1R"
			elif port._kind is PortKind.Set and symbol._preset is ResetKind.Synchronous:
				return "1S"
		elif port._kind is PortKind.Select:
			return "G"

		return super().Label(symbol, port)
