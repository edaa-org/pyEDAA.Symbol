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
"""Unit tests of :mod:`pyEDAA.Symbol.Style`."""
from typing                        import ClassVar

from pyTooling.Cartesian2D.Groups  import Group2D
from pyTooling.Cartesian2D.Drawing import Path, Polygon, Rectangle, Text, Circle
from pyTooling.Graph.Layout        import PortSide

from pyEDAA.Symbol                 import PortDirection, PortKind, SymbolPort, BlockSymbol
from pyEDAA.Symbol.Arithmetic      import Adder
from pyEDAA.Symbol.Combinational   import AndGate, OrGate, XorGate, NandGate, BidirectionalBuffer, Multiplexer, \
                                          Demultiplexer
from pyEDAA.Symbol.Memory          import RAM
from pyEDAA.Symbol.Sequential      import DFlipFlop, ResetKind, ShiftRegister, Counter
from pyEDAA.Symbol.Style           import IEEE91Style, IEC60617Style

from tests.unit                    import SymbolTestcase


if __name__ == "__main__":  # pragma: no cover
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unittest <testcase module>'")
	exit(1)


class Drawing(SymbolTestcase):
	def test_Draw_Ports(self) -> None:
		gate = AndGate()
		for style in (IEEE91Style(), IEC60617Style()):
			with self.subTest(style=style.__class__.__name__):
				group = gate.Draw(style, 100, 50, name="u_and")

				self.assertIsInstance(group, Group2D)
				self.assertEqual((100, 50), (group.Offset.XOffset, group.Offset.YOffset))
				for port in gate:
					position = group.Ports[port.Name].AbsolutePosition
					self.assertEqual((100 + port.Position().X, 50 + port.Position().Y), (position.X, position.Y))

	def test_Draw_Name(self) -> None:
		texts = [child for child in AndGate().Draw(IEEE91Style(), name="u_and").Children if isinstance(child, Text)]

		self.assertListEqual(["u_and"], [text.Content for text in texts])

	def test_Draw_Bubble(self) -> None:
		circles = [child for child in NandGate().Draw(IEEE91Style()).Children if isinstance(child, Circle)]

		self.assertEqual(1, len(circles))

	def test_Draw_BusBits(self) -> None:
		for gate, contents in (
			(AndGate(),     []),
			(AndGate(2, 1), ["1"]),
			(AndGate(2, 8), ["8"])
		):
			with self.subTest(bits=gate.Bits):
				texts = [child for child in gate.Draw(IEEE91Style()).Children if isinstance(child, Text)]
				self.assertListEqual(contents, [text.Content for text in texts])

	def test_IEEE91_Shapes(self) -> None:
		style = IEEE91Style()

		self.assertIsInstance(AndGate().Draw(style).Children[0], Path)
		self.assertIsInstance(Multiplexer().Draw(style).Children[0], Polygon)
		self.assertIsInstance(Demultiplexer().Draw(style).Children[0], Polygon)

	def test_BidirectionalBuffer(self) -> None:
		buffer = BidirectionalBuffer()
		for style, cls, count in (
			(IEEE91Style(),   Polygon,   2),
			(IEC60617Style(), Rectangle, 1)
		):
			with self.subTest(style=style.__class__.__name__):
				group =  buffer.Draw(style)
				shapes = [child for child in group.Children if isinstance(child, cls)]
				self.assertEqual(count, len(shapes))
				self.assertListEqual(["a", "y", "en", "io"], list(group.Ports))
				self.assertEqual(1.0, group.Ports["io"].Direction.XOffset)

	def test_IEEE91_Trapezoids(self) -> None:
		style = IEEE91Style()
		for symbol, narrowSide in (
			(Multiplexer(),   "east"),
			(Demultiplexer(), "west")
		):
			with self.subTest(symbol=symbol.__class__.__name__):
				points = symbol.Draw(style).Children[0].Points
				west =   points[3].Y - points[0].Y
				east =   points[2].Y - points[1].Y
				self.assertEqual(narrowSide, "east" if east < west else "west")

	def test_IEC60617_Shapes(self) -> None:
		style = IEC60617Style()
		for symbol, qualifier in (
			(AndGate(),       "&"),
			(OrGate(),        "≥1"),
			(XorGate(),       "=1"),
			(Multiplexer(),   "MUX"),
			(Demultiplexer(), "DX")
		):
			with self.subTest(qualifier=qualifier):
				children = symbol.Draw(style).Children
				self.assertIsInstance(children[0], Rectangle)
				self.assertEqual(qualifier, children[1].Content)

	def test_GateReach(self) -> None:
		style =   IEEE91Style()
		orGate =  OrGate()
		xorGate = XorGate()

		self.assertEqual(style.Reach(orGate, orGate["i0"]), IEC60617Style().GateReach(orGate, orGate["i0"]))
		self.assertGreater(style.GateReach(orGate, orGate["i0"]), style.Reach(orGate, orGate["i0"]))
		self.assertLess(style.GateReach(xorGate, xorGate["i0"]), style.GateReach(orGate, orGate["i0"]))

	def test_IEC60617_Labels(self) -> None:
		style =    IEC60617Style()
		flipflop = DFlipFlop(reset=ResetKind.Synchronous)

		self.assertEqual("1D", style.Label(flipflop, flipflop["d"]))
		self.assertEqual("C1", style.Label(flipflop, flipflop["clk"]))
		self.assertEqual("1R", style.Label(flipflop, flipflop["rst"]))
		self.assertEqual("Q", style.Label(flipflop, flipflop["q"]))
		self.assertEqual("D", IEEE91Style().Label(flipflop, flipflop["d"]))
		self.assertEqual("G", style.Label(Multiplexer(), Multiplexer()["sel"]))

	def test_Labels_Carry(self) -> None:
		class Block(BlockSymbol):
			_QUALIFIER: ClassVar[str] = "+"  #: Qualifying symbol of an adder.

		block =     Block(0, 0, 1, 2, 30.0)
		carryIn =   SymbolPort("ci", PortDirection.In, PortSide.North, 12, kind=PortKind.Carry, parent=block)
		carryOut =  SymbolPort("co", PortDirection.Out, PortSide.South, 12, kind=PortKind.Carry, parent=block)
		carryNext = SymbolPort("c4", PortDirection.Out, PortSide.East, 12, kind=PortKind.Carry, label="C4", parent=block)
		for style in (IEEE91Style(), IEC60617Style()):
			with self.subTest(style=style.__class__.__name__):
				self.assertEqual("CI", style.Label(block, carryIn))
				self.assertEqual("CO", style.Label(block, carryOut))
				self.assertEqual("C4", style.Label(block, carryNext))

	def test_Labels_CarryPorts(self) -> None:
		adder =   Adder(8, carryIn=True, carryOut=True)
		counter = Counter(4, carryOut=True)
		for style in (IEEE91Style(), IEC60617Style()):
			with self.subTest(style=style.__class__.__name__):
				self.assertEqual("CI", style.Label(adder, adder["ci"]))
				self.assertEqual("CO", style.Label(adder, adder["co"]))
				self.assertEqual("CO", style.Label(counter, counter["co"]))

	def test_Qualifiers(self) -> None:
		iec =  IEC60617Style()
		ieee = IEEE91Style()

		self.assertEqual("Σ", iec.Qualifier(Adder(8)))
		self.assertEqual("+", ieee.Qualifier(Adder(8)))
		self.assertEqual("SRG4", iec.Qualifier(ShiftRegister(4)))
		self.assertEqual("RAM 256×8", iec.Qualifier(RAM(256, 8)))

	def test_SameBoxInEveryStyle(self) -> None:
		gate = OrGate(3)
		ieee = gate.Draw(IEEE91Style())
		iec =  gate.Draw(IEC60617Style())

		self.assertListEqual(list(ieee.Ports), list(iec.Ports))
		for name in ieee.Ports:
			with self.subTest(port=name):
				first =  ieee.Ports[name].AbsolutePosition
				second = iec.Ports[name].AbsolutePosition
				self.assertEqual((first.X, first.Y), (second.X, second.Y))

	def test_ParameterChecks(self) -> None:
		for keywords, exception, message in (
			({"stroke": None},        ValueError, "Parameter 'stroke' is None."),
			({"stroke": 1},           TypeError,  "Parameter 'stroke' is not of type 'Stroke'."),
			({"fill": 1},             TypeError,  "Parameter 'fill' is not of type 'Fill'."),
			({"textFill": None},      ValueError, "Parameter 'textFill' is None."),
			({"labelFont": None},     ValueError, "Parameter 'labelFont' is None."),
			({"qualifierFont": "a"},  TypeError,  "Parameter 'qualifierFont' is not of type 'Font'."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					IEEE91Style(**keywords)

				self.assertEqual(message, str(context.exception))

	def test_Draw_ParameterChecks(self) -> None:
		style = IEEE91Style()
		for arguments, keywords, exception, message in (
			((None, ),       {},            ValueError, "Parameter 'symbol' is None."),
			(("and", ),      {},            TypeError,  "Parameter 'symbol' is not of type 'Symbol'."),
			((AndGate(), ),  {"name": 1},   TypeError,  "Parameter 'name' is not of type 'str'."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					style.Draw(*arguments, **keywords)

				self.assertEqual(message, str(context.exception))
