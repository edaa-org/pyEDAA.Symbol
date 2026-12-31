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
"""Unit tests of :mod:`pyEDAA.Symbol.Combinational`."""
from pyTooling.MetaClasses       import AbstractClassError
from pyTooling.Graph.Layout      import PortSide

from pyEDAA.Symbol               import Activity, PortDirection, PortKind
from pyEDAA.Symbol.Combinational import LogicFunction, Gate, AndGate, NandGate, OrGate, NorGate, XorGate, XnorGate, \
                                        Buffer, Inverter, TristateBuffer, BidirectionalBuffer, MultiplexerBase, \
                                        Multiplexer, Demultiplexer, Decoder, Encoder

from tests.unit                  import SymbolTestcase


if __name__ == "__main__":  # pragma: no cover
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unittest <testcase module>'")
	exit(1)


class Gates(SymbolTestcase):
	def test_AndGate(self) -> None:
		gate = AndGate(3, 4, invertedInputs=[1])

		self.assertPortNames(gate, "i0 i1 i2 y")
		self.assertIs(LogicFunction.And, gate.Function)
		self.assertFalse(gate.IsOutputInverted)
		self.assertEqual(3, gate.InputCount)
		self.assertSetEqual({1}, set(gate.InvertedInputs))
		self.assertEqual(4, gate.Bits)
		self.assertTrue(gate["i1"].Inverted)
		self.assertFalse(gate["i0"].Inverted)
		self.assertEqual(4, gate["y"].Bits)

	def test_SingleBit(self) -> None:
		gate = AndGate()

		self.assertIsNone(gate.Bits)
		for port in gate:
			with self.subTest(port=port.Name):
				self.assertIsNone(port.Bits)
				self.assertFalse(port.IsBus)

	def test_OneBitBus(self) -> None:
		gate = AndGate(2, 1)

		self.assertEqual(1, gate.Bits)
		for port in gate:
			with self.subTest(port=port.Name):
				self.assertEqual(1, port.Bits)
				self.assertTrue(port.IsBus)

	def test_InvertedOutputs(self) -> None:
		for cls, function in (
			(NandGate, LogicFunction.And),
			(NorGate,  LogicFunction.Or),
			(XnorGate, LogicFunction.Xor)
		):
			with self.subTest(gate=cls.__name__):
				gate = cls()
				self.assertPortNames(gate, "i0 i1 y")
				self.assertIs(function, gate.Function)
				self.assertTrue(gate.IsOutputInverted)
				self.assertTrue(gate["y"].Inverted)
				self.assertEqual(AndGate().Width + 6, gate.Width)

	def test_NonInvertedOutputs(self) -> None:
		for cls, function in (
			(AndGate, LogicFunction.And),
			(OrGate,  LogicFunction.Or),
			(XorGate, LogicFunction.Xor)
		):
			with self.subTest(gate=cls.__name__):
				gate = cls()
				self.assertIs(function, gate.Function)
				self.assertFalse(gate["y"].Inverted)

	def test_Buffer(self) -> None:
		buffer = Buffer(bits=8)

		self.assertPortNames(buffer, "a y")
		self.assertIs(LogicFunction.Buffer, buffer.Function)
		self.assertFalse(buffer["y"].Inverted)
		self.assertEqual(8, buffer["a"].Bits)

	def test_Inverter(self) -> None:
		inverter = Inverter()

		self.assertPortNames(inverter, "a y")
		self.assertIsInstance(inverter, Buffer)
		self.assertTrue(inverter["y"].Inverted)

	def test_TristateBuffer(self) -> None:
		buffer = TristateBuffer(bits=4, enableActivity=Activity.LowActive)

		self.assertPortNames(buffer, "a en y")
		self.assertIs(PortSide.North, buffer["en"].Side)
		self.assertIs(PortKind.Enable, buffer["en"].Kind)
		self.assertTrue(buffer["en"].Inverted)
		self.assertIs(Activity.LowActive, buffer.EnableActivity)
		self.assertEqual(4, buffer.Bits)

	def test_BidirectionalBuffer(self) -> None:
		buffer = BidirectionalBuffer(8, enableActivity=Activity.LowActive)

		self.assertPortNames(buffer, "a y en io")
		self.assertIs(PortDirection.InOut, buffer["io"].Direction)
		self.assertIs(PortSide.East, buffer["io"].Side)
		self.assertTupleEqual(("io", ), tuple(port.Name for port in buffer.InOutPorts))
		self.assertTupleEqual(("a", "en"), tuple(port.Name for port in buffer.InputPorts))
		self.assertTupleEqual(("y", ), tuple(port.Name for port in buffer.OutputPorts))
		self.assertEqual((2, 1, 1), (buffer.InputCount, buffer.OutputCount, buffer.InOutCount))
		self.assertEqual(8, buffer.Bits)
		self.assertEqual(8, buffer["io"].Bits)
		self.assertIsNone(buffer["en"].Bits)
		self.assertTrue(buffer["en"].Inverted)
		self.assertIs(Activity.LowActive, buffer.EnableActivity)

	def test_BidirectionalBuffer_ParameterChecks(self) -> None:
		for arguments, keywords, exception, message in (
			((True, ), {},                       TypeError,  "Parameter 'bits' is not of type 'int'."),
			((0, ),    {},                       ValueError, "Parameter 'bits' isn't positive."),
			((),       {"enableActivity": None}, ValueError, "Parameter 'enableActivity' is None."),
			((),       {"enableActivity": 1},    TypeError,  "Parameter 'enableActivity' is not of type 'Activity'."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					BidirectionalBuffer(*arguments, **keywords)

				self.assertEqual(message, str(context.exception))

	def test_Abstract(self) -> None:
		with self.assertRaises(AbstractClassError):
			Gate()

	def test_ParameterChecks(self) -> None:
		for arguments, keywords, exception, message in (
			((None, ), {},                          ValueError, "Parameter 'inputs' is None."),
			(("2", ),  {},                          TypeError,  "Parameter 'inputs' is not of type 'int'."),
			((1, ),    {},                          ValueError, "Parameter 'inputs' is less than 2."),
			((2, ),    {"invertedInputs": 1},       TypeError,  "Parameter 'invertedInputs' is not iterable."),
			((2, ),    {"invertedInputs": ["0"]},   TypeError,  "Parameter 'invertedInputs' contains an element not of "
			                                                    "type 'int'."),
			((2, ),    {"invertedInputs": [2]},     ValueError, "Parameter 'invertedInputs' contains an index out of "
			                                                    "range 0..1."),
			((2, ),    {"bits": True},              TypeError,  "Parameter 'bits' is not of type 'int'."),
			((2, ),    {"bits": 0},                 ValueError, "Parameter 'bits' isn't positive."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					AndGate(*arguments, **keywords)

				self.assertEqual(message, str(context.exception))


class Multiplexers(SymbolTestcase):
	def test_Multiplexer(self) -> None:
		mux = Multiplexer(4, bits=8)

		self.assertPortNames(mux, "d0 d1 d2 d3 sel y")
		self.assertEqual(4, mux.DataCount)
		self.assertEqual(8, mux.Bits)
		self.assertEqual(2, mux.SelectBits)
		self.assertIs(PortSide.South, mux["sel"].Side)
		self.assertIs(PortKind.Select, mux["sel"].Kind)
		self.assertEqual(2, mux["sel"].Bits)
		self.assertEqual("3", mux["d3"].Label)

	def test_Multiplexer_SingleBitSelect(self) -> None:
		mux = Multiplexer()

		self.assertEqual(1, mux.SelectBits)
		self.assertIsNone(mux["sel"].Bits)
		self.assertIsNone(mux["y"].Bits)

	def test_SelectBits(self) -> None:
		for inputs, bits in (
			(2, 1),
			(3, 2),
			(4, 2),
			(5, 3),
			(16, 4)
		):
			with self.subTest(inputs=inputs):
				self.assertEqual(bits, Multiplexer(inputs).SelectBits)

	def test_Demultiplexer(self) -> None:
		demux = Demultiplexer(3)

		self.assertPortNames(demux, "a y0 y1 y2 sel")
		self.assertIs(PortSide.West, demux["a"].Side)
		self.assertIs(PortSide.East, demux["y2"].Side)
		self.assertEqual(2, demux.SelectBits)
		self.assertEqual(3, demux.DataCount)
		self.assertEqual(2, demux.InputCount)
		self.assertEqual(3, demux.OutputCount)

	def test_Hierarchy(self) -> None:
		mux =   Multiplexer()
		demux = Demultiplexer()

		self.assertIsInstance(mux, MultiplexerBase)
		self.assertIsInstance(demux, MultiplexerBase)
		self.assertNotIsInstance(demux, Multiplexer)
		self.assertNotIsInstance(mux, Demultiplexer)

	def test_Abstract(self) -> None:
		with self.assertRaises(AbstractClassError):
			MultiplexerBase(2, None)

	def test_ParameterChecks(self) -> None:
		for cls, name in (
			(Multiplexer,   "inputs"),
			(Demultiplexer, "outputs")
		):
			for argument, exception, message in (
				(None, ValueError, f"Parameter '{name}' is None."),
				("2",  TypeError,  f"Parameter '{name}' is not of type 'int'."),
				(1,    ValueError, f"Parameter '{name}' is less than 2.")
			):
				with self.subTest(cls=cls.__name__, message=message):
					with self.assertRaises(exception) as context:
						cls(argument)

					self.assertEqual(message, str(context.exception))

			for bits, exception, message in (
				(True, TypeError,  "Parameter 'bits' is not of type 'int'."),
				(0,    ValueError, "Parameter 'bits' isn't positive.")
			):
				with self.subTest(cls=cls.__name__, message=message):
					with self.assertRaises(exception) as context:
						cls(2, bits)

					self.assertEqual(message, str(context.exception))


class Coders(SymbolTestcase):
	def test_Decoder(self) -> None:
		decoder = Decoder(2, enable=True)

		self.assertPortNames(decoder, "a en y0 y1 y2 y3")
		self.assertEqual(2, decoder.InputBits)
		self.assertTrue(decoder.HasEnable)
		self.assertEqual("DEC", decoder.Qualifier)
		self.assertIs(Activity.HighActive, decoder.EnableActivity)
		self.assertFalse(decoder["en"].Inverted)

	def test_Decoder_EnableActivity(self) -> None:
		decoder = Decoder(2, enable=True, enableActivity=Activity.LowActive)

		self.assertIs(Activity.LowActive, decoder.EnableActivity)
		self.assertTrue(decoder["en"].Inverted)

		with self.assertRaises(ValueError) as context:
			Decoder(2, enableActivity=None)

		self.assertEqual("Parameter 'enableActivity' is None.", str(context.exception))

		with self.assertRaises(TypeError) as context:
			Decoder(2, enableActivity=0)

		self.assertEqual("Parameter 'enableActivity' is not of type 'Activity'.", str(context.exception))

	def test_SizeRequired(self) -> None:
		for symbol in (Decoder, Encoder):
			with self.subTest(symbol=symbol.__name__):
				with self.assertRaises(TypeError):
					symbol()

	def test_Decoder_Range(self) -> None:
		with self.assertRaises(ValueError) as context:
			Decoder(9)

		self.assertEqual("Parameter 'bits' is out of range 1..8.", str(context.exception))

	def test_Encoder(self) -> None:
		encoder = Encoder(5)

		self.assertPortNames(encoder, "i0 i1 i2 i3 i4 y valid")
		self.assertEqual(5, encoder.InputCount)
		self.assertEqual(3, encoder.OutputBits)
		self.assertEqual(3, encoder["y"].Bits)
		self.assertIs(PortKind.Valid, encoder["valid"].Kind)
		self.assertIsNone(encoder["valid"].Bits)

	def test_SingleBitPins(self) -> None:
		self.assertIsNone(Encoder(2)["y"].Bits)
		self.assertIsNone(Decoder(1)["a"].Bits)
		self.assertEqual(2, Decoder(2)["a"].Bits)
