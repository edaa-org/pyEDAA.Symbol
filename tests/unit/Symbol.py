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
"""Unit tests of :mod:`pyEDAA.Symbol`: ports, symbols and block symbols."""
from typing                      import ClassVar

from pyTooling.MetaClasses       import AbstractClassError
from pyTooling.Cartesian2D       import Element2D, BoundingBox2D
from pyTooling.Graph.Layout      import PortSide, PortConstraint
from pyTooling.Testing           import Testcase

from pyEDAA.Symbol               import PortDirection, PortKind, SymbolPort, Symbol, BlockSymbol
from pyEDAA.Symbol.Combinational import AndGate
from pyEDAA.Symbol.Style         import Style


if __name__ == "__main__":  # pragma: no cover
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unittest <testcase module>'")
	exit(1)


class Ports(Testcase):
	def test_SymbolPort(self) -> None:
		port = SymbolPort("d", PortDirection.In, PortSide.West, 12, kind=PortKind.Data, bits=8, label="D")

		self.assertEqual("d", port.Name)
		self.assertIs(PortDirection.In, port.Direction)
		self.assertIs(PortSide.West, port.Side)
		self.assertEqual(12.0, port.Offset)
		self.assertIs(PortKind.Data, port.Kind)
		self.assertFalse(port.Inverted)
		self.assertEqual(8, port.Bits)
		self.assertEqual("D", port.Label)
		self.assertIsNone(port.Parent)
		self.assertEqual("<SymbolPort d[7:0] In West@12>", repr(port))

	def test_Kind(self) -> None:
		for kind in PortKind:
			with self.subTest(kind=kind.name):
				for direction in (PortDirection.In, PortDirection.Out):
					port = SymbolPort("p", direction, PortSide.West, 0, kind=kind)
					self.assertIs(kind, port.Kind)
					self.assertIs(direction, port.Direction)

	def test_Bits(self) -> None:
		for bits, isBus, text in (
			(None, False, "<SymbolPort d In West@0>"),
			(1,    True,  "<SymbolPort d[0:0] In West@0>"),
			(8,    True,  "<SymbolPort d[7:0] In West@0>")
		):
			with self.subTest(bits=bits):
				port = SymbolPort("d", PortDirection.In, PortSide.West, 0, bits=bits)
				self.assertEqual(bits, port.Bits)
				self.assertEqual(isBus, port.IsBus)
				self.assertEqual(text, repr(port))

	def test_Position(self) -> None:
		gate = AndGate()

		for name, x, y in (
			("i0", 0.0,         gate.Height / 2 - 6),
			("i1", 0.0,         gate.Height / 2 + 6),
			("y",  gate.Width,  gate.Height / 2)
		):
			with self.subTest(port=name):
				position = gate[name].Position()
				self.assertEqual((x, y), (position.X, position.Y))

	def test_Position_NoParent(self) -> None:
		port = SymbolPort("d", PortDirection.In, PortSide.West, 12)

		with self.assertRaises(ValueError) as context:
			port.Position()

		self.assertEqual("Port 'd' belongs to no symbol.", str(context.exception))

	def test_Outward(self) -> None:
		for side, x, y in (
			(PortSide.West,  -1.0, 0.0),
			(PortSide.East,  1.0,  0.0),
			(PortSide.North, 0.0,  -1.0),
			(PortSide.South, 0.0,  1.0)
		):
			with self.subTest(side=side):
				outward = SymbolPort("p", PortDirection.In, side, 0).Outward
				self.assertEqual((x, y), (outward.XOffset, outward.YOffset))

	def test_LayoutPort(self) -> None:
		port = SymbolPort("y", PortDirection.Out, PortSide.East, 18).LayoutPort()

		self.assertIs(PortSide.East, port.Side)
		self.assertEqual(18, port.Offset)
		self.assertIs(PortConstraint.FixedPosition, port.Constraint)
		self.assertIsNone(port.Label)

	def test_ParameterChecks(self) -> None:
		for keywords, exception, message in (
			({"name": None},              ValueError, "Parameter 'name' is None."),
			({"name": 1},                 TypeError,  "Parameter 'name' is not of type 'str'."),
			({"name": ""},                ValueError, "Parameter 'name' is empty."),
			({"direction": None},         ValueError, "Parameter 'direction' is None."),
			({"direction": "In"},         TypeError,  "Parameter 'direction' is not of type 'PortDirection'."),
			({"side": None},              ValueError, "Parameter 'side' is None."),
			({"side": "West"},            TypeError,  "Parameter 'side' is not of type 'PortSide'."),
			({"offset": None},            ValueError, "Parameter 'offset' is None."),
			({"offset": "0"},             TypeError,  "Parameter 'offset' is not of type 'float' or 'int'."),
			({"offset": -1},              ValueError, "Parameter 'offset' is negative."),
			({"kind": None},              ValueError, "Parameter 'kind' is None."),
			({"kind": 1},                 TypeError,  "Parameter 'kind' is not of type 'PortKind'."),
			({"inverted": 1},             TypeError,  "Parameter 'inverted' is not of type 'bool'."),
			({"bits": 1.0},               TypeError,  "Parameter 'bits' is not of type 'int'."),
			({"bits": 0},                 ValueError, "Parameter 'bits' isn't positive."),
			({"label": 1},                TypeError,  "Parameter 'label' is not of type 'str'."),
			({"parent": 1},               TypeError,  "Parameter 'parent' is not of type 'Symbol'."),
			({"parent": AndGate()},       ValueError, "Parameter 'parent' has a port of the same name already."),
		):
			arguments = {"name": "y", "direction": PortDirection.In, "side": PortSide.West, "offset": 0}
			arguments.update(keywords)
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					SymbolPort(**arguments)

				self.assertEqual(message, str(context.exception))


class Symbols(Testcase):
	def test_Ports(self) -> None:
		gate = AndGate(3)

		self.assertEqual(4, len(gate))
		self.assertIn("i2", gate)
		self.assertNotIn("i3", gate)
		self.assertListEqual(["i0", "i1", "i2", "y"], [port.Name for port in gate])
		self.assertTupleEqual(("i0", "i1", "i2"), tuple(port.Name for port in gate.InputPorts))
		self.assertTupleEqual(("y", ), tuple(port.Name for port in gate.OutputPorts))
		self.assertTupleEqual((), gate.InOutPorts)
		self.assertEqual(3, gate.InputCount)
		self.assertEqual(1, gate.OutputCount)
		self.assertEqual(0, gate.InOutCount)
		self.assertIs(gate, gate["y"].Parent)

	def test_Size(self) -> None:
		gate = AndGate()
		size = gate.LayoutSize()

		self.assertEqual((gate.Width, gate.Height), (size.Width, size.Height))
		self.assertEqual((gate.Width, gate.Height), (gate.Size.Width, gate.Size.Height))
		self.assertEqual("<AndGate 50x36, 3 ports>", repr(gate))

	def test_LayoutPorts(self) -> None:
		gate =  AndGate()
		ports = gate.LayoutPorts()

		self.assertListEqual(["i0", "i1", "y"], list(ports))
		for name, port in ports.items():
			with self.subTest(port=name):
				self.assertIs(gate[name].Side, port.Side)
				self.assertEqual(gate[name].Offset, port.Offset)

	def test_Abstract(self) -> None:
		with self.assertRaises(AbstractClassError):
			Symbol()

	def test_Abstract_BlockSymbol(self) -> None:
		with self.assertRaises(AbstractClassError):
			BlockSymbol()

	def test_Box(self) -> None:
		class Block(BlockSymbol):
			_QUALIFIER: ClassVar[str] = ""  #: No qualifying symbol.

		block = Block(2, 1, 0, 1, 30.0)
		body =  block.Body

		self.assertEqual((46.0, 56.0), (block.Width, block.Height))
		self.assertEqual((8.0, 0.0, 38.0, 48.0), (body.MinX, body.MinY, body.MaxX, body.MaxY))
		self.assertEqual(0, len(block))

	def test_ParameterChecks(self) -> None:
		class Box(Symbol):
			def _DrawBody(self, style: Style) -> list[Element2D[float]]:
				return []

		body = BoundingBox2D(0, 0, 10, 10)
		for arguments, exception, message in (
			((None, 10, body),                         ValueError, "Parameter 'width' is None."),
			(("10", 10, body),                         TypeError,  "Parameter 'width' is not of type 'float' or 'int'."),
			((-1, 10, body),                           ValueError, "Parameter 'width' is negative."),
			((10, None, body),                         ValueError, "Parameter 'height' is None."),
			((10, True, body),                         TypeError,  "Parameter 'height' is not of type 'float' or 'int'."),
			((10, -1, body),                           ValueError, "Parameter 'height' is negative."),
			((10, 10, None),                           ValueError, "Parameter 'body' is None."),
			((10, 10, (0, 0, 10, 10)),                 TypeError,  "Parameter 'body' is not of type 'BoundingBox2D'."),
			((10, 10, BoundingBox2D(0, 0, 12, 10)),    ValueError, "Parameter 'body' isn't inside the box."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					Box(*arguments)

				self.assertEqual(message, str(context.exception))

	def test_ParameterChecks_BlockSymbol(self) -> None:
		class Block(BlockSymbol):
			_QUALIFIER: ClassVar[str] = ""  #: No qualifying symbol.

		for arguments, exception, message in (
			((None, 0, 0, 0, 30.0), ValueError, "Parameter 'west' is None."),
			((0, "1", 0, 0, 30.0),  TypeError,  "Parameter 'east' is not of type 'int'."),
			((0, 0, -1, 0, 30.0),   ValueError, "Parameter 'north' is negative."),
			((0, 0, 0, 1.0, 30.0),  TypeError,  "Parameter 'south' is not of type 'int'."),
			((0, 0, 0, 0, None),    ValueError, "Parameter 'bodyWidth' is None."),
			((0, 0, 0, 0, "30"),    TypeError,  "Parameter 'bodyWidth' is not of type 'float' or 'int'."),
			((0, 0, 0, 0, -1),      ValueError, "Parameter 'bodyWidth' is negative."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					Block(*arguments)

				self.assertEqual(message, str(context.exception))
