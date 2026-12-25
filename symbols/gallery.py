"""
Gallery of every symbol class in both styles.

  PYTHONPATH=<pyEDAA.Symbol checkout>:<pyTooling 10.9 checkout> python3 gallery.py <outdir>
"""
import sys
from pathlib import Path

from pyTooling.Cartesian2D                   import Size2D, Point2D
from pyTooling.Cartesian2D.Groups            import Canvas2D, YAxisDirection
from pyTooling.Cartesian2D.Drawing           import Text, Font, VerticalAnchor
from pyTooling.Cartesian2D.Render.Matplotlib import MatplotlibRenderer

from pyEDAA.Symbol.Combinational import AndGate, NandGate, OrGate, NorGate, XorGate, XnorGate, Buffer, Inverter, \
                                        TristateBuffer, Multiplexer, Demultiplexer, Decoder, Encoder
from pyEDAA.Symbol.Sequential    import DFlipFlop, TFlipFlop, JKFlipFlop, Latch, Register, Counter, ShiftRegister, \
                                        ResetKind, ClockEdge, CountDirection
from pyEDAA.Symbol.Arithmetic    import Adder, Subtractor, Multiplier, Comparator, ALU, Shifter, ComparisonOperation
from pyEDAA.Symbol.Memory        import RAM, DualPortRAM, ROM, FIFO, RegisterFile
from pyEDAA.Symbol.Style         import IEEE91Style, IEC60617Style

ROWS = [
	[(AndGate(3, invertedInputs=[1]), "and3"), (NandGate(), "nand"), (OrGate(), "or"), (NorGate(), "nor"), (XorGate(), "xor"), (XnorGate(), "xnor"), (Buffer(), "buf"), (Inverter(width=4), "not"), (TristateBuffer(activeLow=True), "tribuf")],
	[(Multiplexer(4, width=8), "mux4"), (Demultiplexer(3), "demux3"), (Decoder(2, enable=True), "dec"), (Encoder(4), "enc")],
	[(DFlipFlop(reset=ResetKind.Asynchronous, activeLow=True), "dff"), (DFlipFlop(clockEdge=ClockEdge.Falling, enable=True, preset=ResetKind.Synchronous, reset=ResetKind.Synchronous, invertedOutput=True), "dffe"), (TFlipFlop(), "tff"), (JKFlipFlop(), "jkff"), (Latch(), "latch"), (Register(8, enable=True), "reg")],
	[(Counter(4, direction=CountDirection.UpDown, load=True, enable=True, carryOut=True, reset=ResetKind.Asynchronous), "ctr"), (ShiftRegister(8, parallelLoad=True), "srg"), (Adder(8, carryIn=True, carryOut=True), "add"), (Subtractor(8), "sub"), (Multiplier(8), "mul"), (Comparator(8, operation=ComparisonOperation.LessThan), "cmp"), (ALU(16, carryIn=True, carryOut=True, zeroFlag=True), "alu"), (Shifter(16), "shl")],
	[(RAM(256, 8), "ram"), (DualPortRAM(1024, 16), "dpram"), (ROM(512, 8), "rom"), (FIFO(16, 8), "fifo"), (RegisterFile(32, 32), "rf")],
]


def draw(style, out: Path) -> None:
	canvas = Canvas2D(YAxisDirection.Down, Size2D(980, 640))
	y = 20.0
	for row in ROWS:
		x = 20.0
		height = 0.0
		for symbol, name in row:
			canvas.AddChild(symbol.Draw(style, x, y, name=name))
			x += symbol.Width + 40
			height = max(height, symbol.Height)
		y += height + 40
	MatplotlibRenderer(canvas, margin=6, dpi=150).Write(out)


def main(out: Path) -> None:
	out.mkdir(parents=True, exist_ok=True)
	draw(IEEE91Style(), out / "gallery-ieee91.png")
	draw(IEC60617Style(), out / "gallery-iec60617.png")


if __name__ == "__main__":
	main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
