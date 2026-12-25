"""
Colour-coded layers of a symbol: what Symbol and SymbolPort hold (model) and what a style draws (pyTooling shapes).

Run from anywhere:
  PYTHONPATH=<pyEDAA.Symbol checkout>:<pyTooling 10.9 checkout> python3 layers.py <outdir>
"""
import sys
from pathlib import Path

from pyTooling.Cartesian2D                   import Size2D, Point2D
from pyTooling.Cartesian2D.Groups            import Canvas2D, YAxisDirection
from pyTooling.Cartesian2D.Drawing           import Text, Font, Fill, Stroke, RGBAColor, LineStyle, TextAlignment, \
                                                    VerticalAnchor, Rectangle, Circle, LineSegment2D, Polygon
from pyTooling.Cartesian2D.Render.Matplotlib import MatplotlibRenderer
from pyTooling.Cartesian2D.Render.SVG        import SVGRenderer

from pyEDAA.Symbol.Combinational import OrGate
from pyEDAA.Symbol.Sequential import DFlipFlop, ResetKind
from pyEDAA.Symbol.Style      import IEEE91Style, IEC60617Style

SYMBOL =   RGBAColor(0, 114, 189)     # Symbol (model): box
BODY =     RGBAColor(119, 172, 48)    # Symbol (model): body area
OUTLINE =  RGBAColor(40, 40, 40)      # drawing: outline shape of the body
LABEL =    RGBAColor(0, 150, 136)     # drawing: Text shapes (labels, qualifier, name)
DECOR =    RGBAColor(237, 125, 49)    # drawing: lead, bubble, clock wedge, bus slash
SPORT =    RGBAColor(204, 0, 0)       # SymbolPort (model)
DPORT =    RGBAColor(126, 47, 142)    # drawing: Cartesian2D.Shapes.Port of the group
LPORT =    RGBAColor(255, 170, 0)     # layout: Graph.Layout.Port

SMALL = Font("sans-serif", 6)
BOLD =  Font("sans-serif", 8, bold=True)


def panel(canvas: Canvas2D, symbol, style, x: float, y: float, title: str, name: str) -> None:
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
				child.Fill = Fill(RGBAColor(255, 255, 255))

	# model: the symbol's box and body
	w =    symbol.Width
	h =    symbol.Height
	body = symbol.Body
	canvas.AddChild(Rectangle(
		Point2D(x, y), Point2D(x + w, y), Point2D(x + w, y + h), Point2D(x, y + h),
		stroke=Stroke(0.8, SYMBOL, LineStyle.Dashed)
	))
	canvas.AddChild(Rectangle(
		Point2D(x + body.MinX, y + body.MinY), Point2D(x + body.MaxX, y + body.MinY),
		Point2D(x + body.MaxX, y + body.MaxY), Point2D(x + body.MinX, y + body.MaxY),
		stroke=Stroke(0.8, BODY, LineStyle.Dotted), fill=Fill(RGBAColor(119, 172, 48, 0.16))
	))
	canvas.AddChild(group)

	# drawing ports: arrows along their direction
	for port in group.Ports.values():
		p = port.AbsolutePosition
		d = port.Direction
		ex = p.X + d.XOffset * 14
		ey = p.Y + d.YOffset * 14
		canvas.AddChild(LineSegment2D(Point2D(p.X, p.Y), Point2D(ex, ey), stroke=Stroke(0.9, DPORT)))
		nx = -d.YOffset
		ny = d.XOffset
		canvas.AddChild(Polygon(
			(Point2D(ex + d.XOffset * 3, ey + d.YOffset * 3), Point2D(ex + nx * 1.6, ey + ny * 1.6), Point2D(ex - nx * 1.6, ey - ny * 1.6)),
			stroke=Stroke(0.6, DPORT), fill=Fill(DPORT)
		))

	# layout ports (hollow squares) and symbol ports (dots + names)
	for port in symbol:
		position = port.Position()
		px = x + position.X
		py = y + position.Y
		canvas.AddChild(Rectangle(
			Point2D(px - 2.6, py - 2.6), Point2D(px + 2.6, py - 2.6), Point2D(px + 2.6, py + 2.6), Point2D(px - 2.6, py + 2.6),
			stroke=Stroke(0.7, LPORT)
		))
		canvas.AddChild(Circle(Point2D(px, py), 1.4, fill=Fill(SPORT)))
		outward = port.Outward
		tx = px + outward.XOffset * 20 + (0 if outward.XOffset != 0 else 4)
		ty = py + outward.YOffset * 20 - (3 if outward.XOffset != 0 else 0)
		canvas.AddChild(Text(
			Point2D(tx, ty), port.Name, font=SMALL, fill=Fill(SPORT),
			alignment=TextAlignment.Right if outward.XOffset < 0 else TextAlignment.Left,
			anchor=VerticalAnchor.Bottom if outward.XOffset != 0 else VerticalAnchor.Middle
		))


def legend(canvas: Canvas2D, x: float, y: float) -> None:
	rows = (
		("model",   SYMBOL,  "dashed", "Symbol: the box (Width x Height) a layout places"),
		("model",   BODY,    "area",   "Symbol.Body: the area the style draws the outline in"),
		("model",   SPORT,   "dot",    "SymbolPort: name, direction, side+offset, kind, inverted, width, label"),
		("layout",  LPORT,   "square", "pyTooling.Graph.Layout.Port: SymbolPort.LayoutPort() (side, fixed offset)"),
		("drawing", OUTLINE, "line",   "outline shapes: Style.DrawGate/DrawBlock/... (Polygon, Path, Rectangle)"),
		("drawing", DECOR,   "line",   "port decorations: lead, bubble, clock wedge, bus slash (Style._DrawPort)"),
		("drawing", LABEL,   "text",   "Text shapes: port labels, qualifier, instance name"),
		("drawing", DPORT,   "arrow",  "pyTooling.Cartesian2D.Shapes.Port of the Group2D (connections attach)"),
	)
	canvas.AddChild(Text(Point2D(x, y - 10), "Layers", font=BOLD))
	for index, (layer, color, mark, text) in enumerate(rows):
		ry = y + index * 13
		if mark == "dashed":
			canvas.AddChild(LineSegment2D(Point2D(x, ry), Point2D(x + 14, ry), stroke=Stroke(1, color, LineStyle.Dashed)))
		elif mark == "area":
			canvas.AddChild(Rectangle(
				Point2D(x, ry - 3), Point2D(x + 14, ry - 3), Point2D(x + 14, ry + 3), Point2D(x, ry + 3),
				stroke=Stroke(0.8, color, LineStyle.Dotted), fill=Fill(RGBAColor(119, 172, 48, 0.16))
			))
		elif mark == "dot":
			canvas.AddChild(Circle(Point2D(x + 7, ry), 1.6, fill=Fill(color)))
		elif mark == "square":
			canvas.AddChild(Rectangle(
				Point2D(x + 4, ry - 3), Point2D(x + 10, ry - 3), Point2D(x + 10, ry + 3), Point2D(x + 4, ry + 3),
				stroke=Stroke(0.8, color)
			))
		elif mark == "text":
			canvas.AddChild(Text(Point2D(x + 7, ry), "Abc", font=SMALL, fill=Fill(color), alignment=TextAlignment.Center,
			                     anchor=VerticalAnchor.Middle))
		elif mark == "arrow":
			canvas.AddChild(LineSegment2D(Point2D(x, ry), Point2D(x + 11, ry), stroke=Stroke(1, color)))
			canvas.AddChild(Polygon((Point2D(x + 14, ry), Point2D(x + 10, ry - 2), Point2D(x + 10, ry + 2)), fill=Fill(color)))
		else:
			canvas.AddChild(LineSegment2D(Point2D(x, ry), Point2D(x + 14, ry), stroke=Stroke(1.4, color)))

		canvas.AddChild(Text(Point2D(x + 20, ry), f"[{layer}]", font=SMALL, anchor=VerticalAnchor.Middle))
		canvas.AddChild(Text(Point2D(x + 56, ry), text, font=SMALL, anchor=VerticalAnchor.Middle))


def main(out: Path) -> None:
	out.mkdir(parents=True, exist_ok=True)
	gate =   OrGate(3, invertedInputs=[1])
	symbol = DFlipFlop(4, enable=True, reset=ResetKind.Asynchronous, activeLow=True, invertedOutput=True)
	canvas = Canvas2D(YAxisDirection.Down, Size2D(780, 170))
	panel(canvas, gate, IEEE91Style(), 30, 40, "OrGate - IEEE91Style", "u_or")
	panel(canvas, symbol, IEEE91Style(), 165, 40, "DFlipFlop - IEEE91Style", "u_reg")
	panel(canvas, symbol, IEC60617Style(), 310, 40, "DFlipFlop - IEC60617Style", "u_reg")
	legend(canvas, 445, 40)
	canvas.AddChild(Text(
		Point2D(30, 160),
		"Same DFlipFlop (model) in two styles: same box, body and SymbolPorts; only the drawing layers differ. OR gate: the body area is the bounding box, the leads reach the concave outline.",
		font=SMALL
	))
	MatplotlibRenderer(canvas, margin=6, dpi=220).Write(out / "symbol-layers.png")
	SVGRenderer(canvas, margin=6, title="Symbol layers").Write(out / "symbol-layers.svg")


if __name__ == "__main__":
	main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
