"""
Comparison pictures: AND, OR, XOR, NOT, a D flip-flop and a multiplexer in both styles (option (a)).

Run from anywhere:
  PYTHONPATH=<pyEDAA.Symbol checkout>:<pyTooling 10.9 checkout> python3 styles.py <outdir>
"""
import sys
from pathlib import Path

from pyTooling.Cartesian2D                    import Size2D, Point2D
from pyTooling.Cartesian2D.Groups             import Canvas2D, YAxisDirection
from pyTooling.Cartesian2D.Drawing            import Text, Font, Fill, RGBAColor, TextAlignment, VerticalAnchor
from pyTooling.Cartesian2D.Render.Matplotlib  import MatplotlibRenderer
from pyTooling.Cartesian2D.Render.SVG         import SVGRenderer

from pyEDAA.Symbol.Combinational import AndGate, OrGate, XorGate, Inverter, Multiplexer
from pyEDAA.Symbol.Sequential    import DFlipFlop, ResetKind
from pyEDAA.Symbol.Style         import IEEE91Style, IEC60617Style


def row(canvas, style, y, title):
	canvas.AddChild(Text(Point2D(4, y + 30), title, font=Font("sans-serif", 9, bold=True), anchor=VerticalAnchor.Middle))
	x = 110.0
	for symbol, name in (
		(AndGate(), "AND"),
		(OrGate(), "OR"),
		(XorGate(), "XOR"),
		(Inverter(), "NOT"),
		(DFlipFlop(reset=ResetKind.Asynchronous), "DFF"),
		(Multiplexer(4, width=8), "MUX"),
	):
		canvas.AddChild(symbol.Draw(style, x, y + 10, name=name))
		x += symbol.Width + 34


def main(out: Path) -> None:
	out.mkdir(parents=True, exist_ok=True)
	canvas = Canvas2D(YAxisDirection.Down, Size2D(640, 230))
	row(canvas, IEEE91Style(), 0, "IEEE Std 91")
	row(canvas, IEC60617Style(), 115, "IEC 60617-12")
	MatplotlibRenderer(canvas, margin=6, dpi=200).Write(out / "styles.png")
	SVGRenderer(canvas, margin=6, title="Symbol styles").Write(out / "styles.svg")


if __name__ == "__main__":
	main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
