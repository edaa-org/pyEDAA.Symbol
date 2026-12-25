"""
A small datapath laid out by pyTooling's LayeredLayout and drawn by SymbolCanvasBuilder in both styles.

  PYTHONPATH=<pyEDAA.Symbol checkout>:<pyTooling 10.9 checkout> python3 datapath.py <outdir>
"""
import sys
from pathlib import Path

from pyTooling.Graph                         import Graph, Vertex
from pyTooling.Graph.Layout                  import LayoutDirection
from pyTooling.Graph.Layout.Layered          import LayeredLayout
from pyTooling.Cartesian2D.Render.Matplotlib import MatplotlibRenderer

from pyEDAA.Symbol.Combinational import Multiplexer, AndGate
from pyEDAA.Symbol.Sequential    import Register, ResetKind
from pyEDAA.Symbol.Arithmetic    import Adder
from pyEDAA.Symbol.Layout        import layoutLabel, layoutSize, layoutPorts, layoutEdgePort, SymbolCanvasBuilder
from pyEDAA.Symbol.Style         import IEEE91Style, IEC60617Style


def build() -> Graph:
	graph = Graph()
	mux = Vertex(vertexID="u_mux", value=Multiplexer(2, width=8), graph=graph)
	add = Vertex(vertexID="u_add", value=Adder(8, carryOut=True), graph=graph)
	reg = Vertex(vertexID="u_acc", value=Register(8, enable=True, reset=ResetKind.Asynchronous), graph=graph)
	gate = Vertex(vertexID="u_en", value=AndGate(), graph=graph)
	for source, sourcePort, destination, destinationPort in (
		(mux, "y", add, "a"),
		(add, "y", reg, "d"),
		(gate, "y", reg, "en"),
	):
		source.EdgeToVertex(destination, keyValuePairs={"sourcePort": sourcePort, "destinationPort": destinationPort})
	return graph


def main(out: Path) -> None:
	out.mkdir(parents=True, exist_ok=True)
	layout = LayeredLayout(
		direction=LayoutDirection.LeftToRight,
		label=layoutLabel, size=layoutSize, ports=layoutPorts, edgePort=layoutEdgePort
	).Compute(build())
	for style, name in ((IEEE91Style(), "datapath-ieee91.png"), (IEC60617Style(), "datapath-iec60617.png")):
		MatplotlibRenderer(SymbolCanvasBuilder(style).Build(layout), dpi=200).Write(out / name)


if __name__ == "__main__":
	main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
