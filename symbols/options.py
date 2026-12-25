"""
Prototypes of the style options (b), (c) and (d) on top of the implemented option (a), drawing the comparison picture.

Each option draws AND, OR, XOR, NOT, a D flip-flop and a multiplexer in both styles; the script checks, that the SVG of
every option equals option (a)'s SVG, and prints the API each option needs.

  PYTHONPATH=<pyEDAA.Symbol checkout>:<pyTooling 10.9 checkout> python3 options.py <outdir>
"""
import sys
from enum    import Enum
from pathlib import Path

from pyTooling.Cartesian2D            import Size2D
from pyTooling.Cartesian2D.Groups     import Canvas2D, YAxisDirection
from pyTooling.Cartesian2D.Render.SVG import SVGRenderer

from pyEDAA.Symbol.Combinational import AndGate, OrGate, XorGate, Inverter, Multiplexer
from pyEDAA.Symbol.Sequential    import DFlipFlop, ResetKind
from pyEDAA.Symbol.Style         import IEEE91Style, IEC60617Style

IEEE = IEEE91Style()
IEC =  IEC60617Style()


# (a) one class per function, the style is a strategy object given when drawing -------------------------------------
def optionA(style):
	return [
		AndGate().Draw(style, 0, 0),
		OrGate().Draw(style, 80, 0),
		XorGate().Draw(style, 160, 0),
		Inverter().Draw(style, 240, 0),
		DFlipFlop(reset=ResetKind.Asynchronous).Draw(style, 300, 0),
		Multiplexer(4, width=8).Draw(style, 380, 0),
	]


# (b) one class per function with a style enumeration parameter -----------------------------------------------------
class GateStyle(Enum):
	IEEE91 =   0
	IEC60617 = 1


_STYLES = {GateStyle.IEEE91: IEEE, GateStyle.IEC60617: IEC}


class StyledMixin:  # each of the 33 classes gets a 'style' parameter and a Draw() without style
	def Draw(self, x=0.0, y=0.0, *, name=None):
		return _STYLES[self._style].Draw(self, x, y, name=name)


def styled(cls):
	class Styled(StyledMixin, cls):
		def __init__(self, *args, style=GateStyle.IEEE91, **kwargs):
			super().__init__(*args, **kwargs)
			self._style = style
	Styled.__name__ = cls.__name__
	return Styled


AndB, OrB, XorB, NotB, DffB, MuxB = (styled(c) for c in (AndGate, OrGate, XorGate, Inverter, DFlipFlop, Multiplexer))


def optionB(style):
	s = GateStyle.IEEE91 if style is IEEE else GateStyle.IEC60617
	return [
		AndB(style=s).Draw(0, 0),
		OrB(style=s).Draw(80, 0),
		XorB(style=s).Draw(160, 0),
		NotB(style=s).Draw(240, 0),
		DffB(reset=ResetKind.Asynchronous, style=s).Draw(300, 0),
		MuxB(4, width=8, style=s).Draw(380, 0),
	]


# (c) two namespaces with separate classes and a shared base class ----------------------------------------------------
class IEEENamespace:  # pyEDAA.Symbol.IEEE: 33 classes, each overriding _DrawBody with its shape
	pass


class IECNamespace:   # pyEDAA.Symbol.IEC: 33 more classes
	pass


for namespace, style in ((IEEENamespace, IEEE), (IECNamespace, IEC)):
	for base in (AndGate, OrGate, XorGate, Inverter, DFlipFlop, Multiplexer):
		def draw(self, x=0.0, y=0.0, *, name=None, _style=style):
			return _style.Draw(self, x, y, name=name)
		cls = type(base.__name__, (base, ), {"Draw": draw})   # shares the base: function and ports
		setattr(namespace, base.__name__, cls)


def optionC(style):
	ns = IEEENamespace if style is IEEE else IECNamespace
	return [
		ns.AndGate().Draw(0, 0),
		ns.OrGate().Draw(80, 0),
		ns.XorGate().Draw(160, 0),
		ns.Inverter().Draw(240, 0),
		ns.DFlipFlop(reset=ResetKind.Asynchronous).Draw(300, 0),
		ns.Multiplexer(4, width=8).Draw(380, 0),
	]


# (d) a factory per standard returning the shared class with the style set ---------------------------------------
class DIN60617:   # factories: one function per class and standard
	AndGate =     staticmethod(lambda *a, **k: AndB(*a, style=GateStyle.IEC60617, **k))
	OrGate =      staticmethod(lambda *a, **k: OrB(*a, style=GateStyle.IEC60617, **k))
	XorGate =     staticmethod(lambda *a, **k: XorB(*a, style=GateStyle.IEC60617, **k))
	Inverter =    staticmethod(lambda *a, **k: NotB(*a, style=GateStyle.IEC60617, **k))
	DFlipFlop =   staticmethod(lambda *a, **k: DffB(*a, style=GateStyle.IEC60617, **k))
	Multiplexer = staticmethod(lambda *a, **k: MuxB(*a, style=GateStyle.IEC60617, **k))


class IEEE91:
	AndGate =     staticmethod(lambda *a, **k: AndB(*a, style=GateStyle.IEEE91, **k))
	OrGate =      staticmethod(lambda *a, **k: OrB(*a, style=GateStyle.IEEE91, **k))
	XorGate =     staticmethod(lambda *a, **k: XorB(*a, style=GateStyle.IEEE91, **k))
	Inverter =    staticmethod(lambda *a, **k: NotB(*a, style=GateStyle.IEEE91, **k))
	DFlipFlop =   staticmethod(lambda *a, **k: DffB(*a, style=GateStyle.IEEE91, **k))
	Multiplexer = staticmethod(lambda *a, **k: MuxB(*a, style=GateStyle.IEEE91, **k))


def optionD(style):
	f = IEEE91 if style is IEEE else DIN60617
	return [
		f.AndGate().Draw(0, 0),
		f.OrGate().Draw(80, 0),
		f.XorGate().Draw(160, 0),
		f.Inverter().Draw(240, 0),
		f.DFlipFlop(reset=ResetKind.Asynchronous).Draw(300, 0),
		f.Multiplexer(4, width=8).Draw(380, 0),
	]


def svg(groups) -> str:
	canvas = Canvas2D(YAxisDirection.Down, Size2D(440, 110), groups)
	return SVGRenderer(canvas, margin=4).Render()


def main(out: Path) -> None:
	out.mkdir(parents=True, exist_ok=True)
	for style, name in ((IEEE, "ieee91"), (IEC, "iec60617")):
		reference = svg(optionA(style))
		(out / f"option-a-{name}.svg").write_text(reference, encoding="utf-8")
		for option, function in (("b", optionB), ("c", optionC), ("d", optionD)):
			same = svg(function(style)) == reference
			print(f"{name}: option ({option}) draws the same picture as (a): {same}")
	# Option (a): one symbol, laid out once, drawn in both styles.
	gate = AndGate()
	print("(a) isinstance across styles:", isinstance(gate, AndGate), "- one class, two drawings")
	print("(c) isinstance across styles:", isinstance(IECNamespace.AndGate(), IEEENamespace.AndGate))


if __name__ == "__main__":
	main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
