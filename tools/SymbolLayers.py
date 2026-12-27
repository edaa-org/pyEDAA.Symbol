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
Draw the colour-coded layers of a symbol: what :class:`~pyEDAA.Symbol.Symbol` and :class:`~pyEDAA.Symbol.SymbolPort`
hold (the model), and what a layout and a drawing style derive from them (pyTooling ports and shapes).

The picture shows an OR gate and a D flip-flop in :class:`~pyEDAA.Symbol.Style.IEEE91Style`, and the same D flip-flop in
:class:`~pyEDAA.Symbol.Style.IEC60617Style`, with a legend of the layers. It is written as SVG and PNG into the
documentation's ``_static`` directory, or into the given directory.

Usage::

   python tools/SymbolLayers.py
   python tools/SymbolLayers.py <directory>
"""
from pathlib                                 import Path
from sys                                     import argv, path as sys_path
from typing                                  import Optional as Nullable

REPOSITORY = Path(__file__).parent.parent
"""Root directory of the repository: the package is imported from it."""

sys_path.insert(0, str(REPOSITORY))

from pyTooling.Cartesian2D                   import Size2D, Point2D
from pyTooling.Cartesian2D.Groups            import Canvas2D, YAxisDirection
from pyTooling.Cartesian2D.Drawing           import Text, Font, Fill, Stroke, RGBAColor, LineStyle, TextAlignment, \
                                                    VerticalAnchor, Rectangle, Circle, LineSegment2D, Polygon
from pyTooling.Cartesian2D.Render.Matplotlib import MatplotlibRenderer
from pyTooling.Cartesian2D.Render.SVG        import SVGRenderer

from pyEDAA.Symbol                           import Activity, Symbol
from pyEDAA.Symbol.Combinational             import OrGate
from pyEDAA.Symbol.Sequential                import DFlipFlop, ResetKind
from pyEDAA.Symbol.Style                     import Style, IEEE91Style, IEC60617Style


SYMBOL =  RGBAColor(0, 114, 189)
"""Colour of the model: the symbol's box."""
BODY =    RGBAColor(119, 172, 48)
"""Colour of the model: the symbol's body."""
AREA =    RGBAColor(119, 172, 48, 0.16)
"""Colour of the model: the area of the symbol's body."""
SPORT =   RGBAColor(204, 0, 0)
"""Colour of the model: a :class:`~pyEDAA.Symbol.SymbolPort`."""
LPORT =   RGBAColor(255, 170, 0)
"""Colour of the layout: a :class:`pyTooling.Graph.Layout.Port`."""
OUTLINE = RGBAColor(40, 40, 40)
"""Colour of the drawing: the outline shapes of the body."""
DECOR =   RGBAColor(237, 125, 49)
"""Colour of the drawing: lead, bubble, clock wedge and bus slash."""
LABEL =   RGBAColor(0, 150, 136)
"""Colour of the drawing: the text shapes."""
DPORT =   RGBAColor(126, 47, 142)
"""Colour of the drawing: a :class:`pyTooling.Cartesian2D.Shapes.Port` of the group."""
WHITE =   RGBAColor(255, 255, 255)
"""Colour of the bubbles' area."""

SMALL = Font("sans-serif", 6)
"""Font of the port names and the legend."""
BOLD =  Font("sans-serif", 8, bold=True)
"""Font of the titles."""

LEGEND = (
	("model",   SYMBOL,  "dashed", "Symbol: the box (Width x Height) a layout places"),
	("model",   BODY,    "area",   "Symbol.Body: the area the style draws the outline in"),
	("model",   SPORT,   "dot",    "SymbolPort: name, direction, side+offset, kind, inverted, bits, label"),
	("layout",  LPORT,   "square", "pyTooling.Graph.Layout.Port: SymbolPort.LayoutPort() (side, fixed offset)"),
	("drawing", OUTLINE, "line",   "outline shapes: Style.DrawGate/DrawBlock/... (Polygon, Path, Rectangle)"),
	("drawing", DECOR,   "line",   "port decorations: lead, bubble, clock wedge, bus slash (Style._DrawPort)"),
	("drawing", LABEL,   "text",   "Text shapes: port labels, qualifier, instance name"),
	("drawing", DPORT,   "arrow",  "pyTooling.Cartesian2D.Shapes.Port of the Group2D (connections attach)"),
)
"""Rows of the legend: layer, colour, mark and text."""


def rectangle(
	minX:   float,
	minY:   float,
	maxX:   float,
	maxY:   float,
	stroke: Stroke,
	fill:   Nullable[Fill] = None
) -> Rectangle:
	"""
	Return an axis-parallel rectangle.

	:param minX:   Left edge.
	:param minY:   Top edge.
	:param maxX:   Right edge.
	:param maxY:   Bottom edge.
	:param stroke: Outline of the rectangle.
	:param fill:   Optional, area of the rectangle. Default: ``None``, no area.
	:returns:      The rectangle.
	"""
	return Rectangle(
		Point2D(minX, minY), Point2D(maxX, minY), Point2D(maxX, maxY), Point2D(minX, maxY),
		stroke=stroke,
		fill=fill
	)


def drawPanel(canvas: Canvas2D, symbol: Symbol, style: Style, x: float, y: float, title: str, name: str) -> None:
	"""
	Draw a symbol in a style with the colour-coded layers of the model, the layout and the drawing.

	:param canvas: The canvas to draw on.
	:param symbol: The symbol.
	:param style:  The drawing style.
	:param x:      X-coordinate of the symbol's box.
	:param y:      Y-coordinate of the symbol's box.
	:param title:  Title above the symbol.
	:param name:   Instance name of the symbol.
	"""
	canvas.AddChild(Text(Point2D(x, y - 22), title, font=BOLD))

	bodyCount = len(symbol._DrawBody(style))
	group =     symbol.Draw(style, x, y, name=name)
	for index, child in enumerate(group.Children):
		if isinstance(child, Text):
			child.Fill = Fill(LABEL)
		elif index < bodyCount:
			child.Stroke = Stroke(1.2, OUTLINE)
		else:
			child.Stroke = Stroke(1.2, DECOR)
			if isinstance(child, Circle):
				child.Fill = Fill(WHITE)

	body = symbol.Body
	canvas.AddChild(rectangle(x, y, x + symbol.Width, y + symbol.Height, Stroke(0.8, SYMBOL, LineStyle.Dashed)))
	canvas.AddChild(rectangle(
		x + body.MinX, y + body.MinY, x + body.MaxX, y + body.MaxY,
		Stroke(0.8, BODY, LineStyle.Dotted),
		Fill(AREA)
	))
	canvas.AddChild(group)

	for port in group.Ports.values():
		position =  port.AbsolutePosition
		direction = port.Direction
		endX =      position.X + direction.XOffset * 14
		endY =      position.Y + direction.YOffset * 14
		normalX =   -direction.YOffset * 1.6
		normalY =   direction.XOffset * 1.6
		canvas.AddChild(LineSegment2D(Point2D(position.X, position.Y), Point2D(endX, endY), stroke=Stroke(0.9, DPORT)))
		canvas.AddChild(Polygon(
			(
				Point2D(endX + direction.XOffset * 3, endY + direction.YOffset * 3),
				Point2D(endX + normalX, endY + normalY),
				Point2D(endX - normalX, endY - normalY)
			),
			stroke=Stroke(0.6, DPORT),
			fill=Fill(DPORT)
		))

	for port in symbol:
		position = port.Position()
		portX =    x + position.X
		portY =    y + position.Y
		outward =  port.Outward
		canvas.AddChild(rectangle(portX - 2.6, portY - 2.6, portX + 2.6, portY + 2.6, Stroke(0.7, LPORT)))
		canvas.AddChild(Circle(Point2D(portX, portY), 1.4, fill=Fill(SPORT)))
		canvas.AddChild(Text(
			Point2D(
				portX + outward.XOffset * 20 + (0 if outward.XOffset != 0 else 4),
				portY + outward.YOffset * 20 - (3 if outward.XOffset != 0 else 0)
			),
			port.Name,
			font=SMALL,
			fill=Fill(SPORT),
			alignment=TextAlignment.Right if outward.XOffset < 0 else TextAlignment.Left,
			anchor=VerticalAnchor.Bottom if outward.XOffset != 0 else VerticalAnchor.Middle
		))


def drawLegend(canvas: Canvas2D, x: float, y: float) -> None:
	"""
	Draw the legend of the layers.

	:param canvas: The canvas to draw on.
	:param x:      X-coordinate of the legend's marks.
	:param y:      Y-coordinate of the legend's first row.
	"""
	canvas.AddChild(Text(Point2D(x, y - 10), "Layers", font=BOLD))
	for index, (layer, color, mark, text) in enumerate(LEGEND):
		rowY = y + index * 13
		if mark == "dashed":
			canvas.AddChild(LineSegment2D(Point2D(x, rowY), Point2D(x + 14, rowY), stroke=Stroke(1, color, LineStyle.Dashed)))
		elif mark == "area":
			canvas.AddChild(rectangle(x, rowY - 3, x + 14, rowY + 3, Stroke(0.8, color, LineStyle.Dotted), Fill(AREA)))
		elif mark == "dot":
			canvas.AddChild(Circle(Point2D(x + 7, rowY), 1.6, fill=Fill(color)))
		elif mark == "square":
			canvas.AddChild(rectangle(x + 4, rowY - 3, x + 10, rowY + 3, Stroke(0.8, color)))
		elif mark == "text":
			canvas.AddChild(Text(
				Point2D(x + 7, rowY), "Abc",
				font=SMALL,
				fill=Fill(color),
				alignment=TextAlignment.Center,
				anchor=VerticalAnchor.Middle
			))
		elif mark == "arrow":
			canvas.AddChild(LineSegment2D(Point2D(x, rowY), Point2D(x + 11, rowY), stroke=Stroke(1, color)))
			canvas.AddChild(Polygon(
				(Point2D(x + 14, rowY), Point2D(x + 10, rowY - 2), Point2D(x + 10, rowY + 2)),
				fill=Fill(color)
			))
		else:
			canvas.AddChild(LineSegment2D(Point2D(x, rowY), Point2D(x + 14, rowY), stroke=Stroke(1.4, color)))

		canvas.AddChild(Text(Point2D(x + 20, rowY), f"[{layer}]", font=SMALL, anchor=VerticalAnchor.Middle))
		canvas.AddChild(Text(Point2D(x + 56, rowY), text, font=SMALL, anchor=VerticalAnchor.Middle))


def main(directory: Path) -> None:
	"""
	Draw the layers of an OR gate and a D flip-flop, and write the picture as SVG and PNG.

	:param directory: Directory of the files ``SymbolLayers.svg`` and ``SymbolLayers.png``.
	"""
	directory.mkdir(parents=True, exist_ok=True)
	gate =     OrGate(3, invertedInputs=[1])
	flipflop = DFlipFlop(
		4,
		clockEnable=True,
		reset=ResetKind.Asynchronous, resetActivity=Activity.LowActive,
		invertedOutput=True
	)
	canvas =   Canvas2D(YAxisDirection.Down, Size2D(780, 170))
	drawPanel(canvas, gate, IEEE91Style(), 30, 40, "OrGate - IEEE91Style", "u_or")
	drawPanel(canvas, flipflop, IEEE91Style(), 165, 40, "DFlipFlop - IEEE91Style", "u_reg")
	drawPanel(canvas, flipflop, IEC60617Style(), 310, 40, "DFlipFlop - IEC60617Style", "u_reg")
	drawLegend(canvas, 445, 40)
	canvas.AddChild(Text(
		Point2D(30, 160),
		"Same DFlipFlop (model) in two styles: same box, body and SymbolPorts; only the drawing layers differ. "
		"OR gate: the body area is the bounding box, the leads reach the concave outline.",
		font=SMALL
	))
	SVGRenderer(canvas, margin=6, title="Symbol layers").Write(directory / "SymbolLayers.svg")
	MatplotlibRenderer(canvas, margin=6, dpi=220).Write(directory / "SymbolLayers.png")


if __name__ == "__main__":
	main(Path(argv[1]) if len(argv) > 1 else REPOSITORY / "doc" / "_static")
