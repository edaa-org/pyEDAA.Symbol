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
"""Unit tests of :mod:`pyEDAA.Symbol.Sequential`."""
from pyTooling.MetaClasses    import AbstractClassError
from pyTooling.Graph.Layout   import PortSide

from pyEDAA.Symbol            import PortKind
from pyEDAA.Symbol.Sequential import ClockEdge, ResetKind, CountDirection, ShiftDirection, ClockedBlock, \
                                     StorageElement, FlipFlop, DFlipFlop, TFlipFlop, JKFlipFlop, Register, Latch, \
                                     Counter, ShiftRegister

from tests.unit               import SymbolTestcase


if __name__ == "__main__":  # pragma: no cover
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unittest <testcase module>'")
	exit(1)


class FlipFlops(SymbolTestcase):
	def test_DFlipFlop(self) -> None:
		flipflop = DFlipFlop()

		self.assertPortNames(flipflop, "d clk q")
		self.assertIs(PortKind.Clock, flipflop["clk"].Kind)
		self.assertFalse(flipflop["clk"].Inverted)
		self.assertEqual("D", flipflop["d"].Label)
		self.assertIsNone(flipflop.Reset)
		self.assertIsNone(flipflop.Preset)
		self.assertIsInstance(flipflop, FlipFlop)
		self.assertIsInstance(flipflop, StorageElement)

	def test_DFlipFlop_AllPorts(self) -> None:
		flipflop = DFlipFlop(
			4,
			clockEdge=ClockEdge.Falling,
			enable=True,
			reset=ResetKind.Asynchronous,
			preset=ResetKind.Synchronous,
			activeLow=True,
			invertedOutput=True
		)

		self.assertPortNames(flipflop, "d en clk q qn set rst")
		self.assertEqual(4, flipflop.Bits)
		self.assertIs(ClockEdge.Falling, flipflop.ClockEdge)
		self.assertTrue(flipflop.HasEnable)
		self.assertTrue(flipflop.HasInvertedOutput)
		self.assertTrue(flipflop.ActiveLow)
		self.assertTrue(flipflop["clk"].Inverted)
		self.assertTrue(flipflop["qn"].Inverted)
		self.assertIs(PortSide.North, flipflop["set"].Side)
		self.assertEqual("SS", flipflop["set"].Label)
		self.assertIs(PortSide.South, flipflop["rst"].Side)
		self.assertEqual("R", flipflop["rst"].Label)
		self.assertTrue(flipflop["rst"].Inverted)

	def test_TFlipFlop(self) -> None:
		self.assertPortNames(TFlipFlop(), "t clk q")

	def test_JKFlipFlop(self) -> None:
		self.assertPortNames(JKFlipFlop(), "j k clk q")

	def test_Register(self) -> None:
		register = Register(enable=True)

		self.assertPortNames(register, "d en clk q")
		self.assertEqual(8, register.Bits)
		self.assertIsInstance(register, DFlipFlop)

	def test_Latch(self) -> None:
		latch = Latch(gateActiveLow=True)

		self.assertPortNames(latch, "d g q")
		self.assertIs(PortKind.Enable, latch["g"].Kind)
		self.assertEqual("G", latch["g"].Label)
		self.assertTrue(latch["g"].Inverted)
		self.assertTrue(latch.GateActiveLow)
		self.assertIsInstance(latch, StorageElement)
		self.assertNotIsInstance(latch, FlipFlop)

	def test_Latch_AllPorts(self) -> None:
		latch = Latch(
			4,
			reset=ResetKind.Synchronous,
			preset=ResetKind.Asynchronous,
			activeLow=True,
			invertedOutput=True
		)

		self.assertPortNames(latch, "d g q qn set rst")
		self.assertEqual(4, latch.Bits)
		self.assertFalse(latch.GateActiveLow)
		self.assertFalse(latch["g"].Inverted)
		self.assertTrue(latch.HasInvertedOutput)
		self.assertIs(ResetKind.Synchronous, latch.Reset)
		self.assertIs(ResetKind.Asynchronous, latch.Preset)
		self.assertEqual("S", latch["set"].Label)
		self.assertEqual("SR", latch["rst"].Label)
		self.assertTrue(latch["set"].Inverted)
		self.assertTrue(latch["rst"].Inverted)

	def test_Latch_ParameterChecks(self) -> None:
		with self.assertRaises(TypeError) as context:
			Latch(gateActiveLow=1)

		self.assertEqual("Parameter 'gateActiveLow' is not of type 'bool'.", str(context.exception))

	def test_Abstract(self) -> None:
		with self.assertRaises(AbstractClassError):
			StorageElement(1, None, None, False, False)

		with self.assertRaises(AbstractClassError):
			FlipFlop()

	def test_ParameterChecks(self) -> None:
		for keywords, exception, message in (
			({"clockEdge": None},      ValueError, "Parameter 'clockEdge' is None."),
			({"clockEdge": "rising"},  TypeError,  "Parameter 'clockEdge' is not of type 'ClockEdge'."),
			({"enable": 1},            TypeError,  "Parameter 'enable' is not of type 'bool'."),
			({"reset": True},          TypeError,  "Parameter 'reset' is not of type 'ResetKind'."),
			({"activeLow": 0},         TypeError,  "Parameter 'activeLow' is not of type 'bool'."),
			({"preset": "sync"},       TypeError,  "Parameter 'preset' is not of type 'ResetKind'."),
			({"invertedOutput": None}, TypeError,  "Parameter 'invertedOutput' is not of type 'bool'."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					DFlipFlop(**keywords)

				self.assertEqual(message, str(context.exception))


class Counters(SymbolTestcase):
	def test_Counter(self) -> None:
		counter = Counter()

		self.assertPortNames(counter, "clk q")
		self.assertEqual(4, counter["q"].Bits)
		self.assertIs(CountDirection.Up, counter.Direction)
		self.assertEqual("CTR", counter.Qualifier)
		self.assertIsInstance(counter, ClockedBlock)
		self.assertNotIsInstance(counter, StorageElement)

	def test_Counter_SingleBit(self) -> None:
		counter = Counter(None, load=True)

		self.assertIsNone(counter["q"].Bits)
		self.assertIsNone(counter["d"].Bits)
		self.assertIsNone(counter["load"].Bits)

	def test_Counter_AllPorts(self) -> None:
		counter = Counter(
			8,
			direction=CountDirection.UpDown,
			load=True,
			enable=True,
			carryOut=True,
			reset=ResetKind.Synchronous
		)

		self.assertPortNames(counter, "load d updown en clk q co rst")
		self.assertEqual(8, counter["q"].Bits)
		self.assertIsNone(counter["en"].Bits)
		self.assertTrue(counter.HasLoad)
		self.assertTrue(counter.HasCarryOut)
		self.assertEqual(8, counter["d"].Bits)
		self.assertIs(PortKind.Carry, counter["co"].Kind)
		self.assertEqual("SR", counter["rst"].Label)

	def test_ShiftRegister(self) -> None:
		register = ShiftRegister()

		self.assertPortNames(register, "si clk q so")
		self.assertIs(ShiftDirection.Left, register.Direction)
		self.assertTrue(register.HasSerialInput)
		self.assertFalse(register.HasParallelLoad)
		self.assertTrue(register.HasParallelOutput)
		self.assertIsInstance(register, ClockedBlock)
		self.assertNotIsInstance(register, StorageElement)

	def test_ShiftRegister_ParallelLoad(self) -> None:
		register = ShiftRegister(4, serialInput=False, parallelLoad=True, parallelOutput=False)

		self.assertPortNames(register, "load d clk so")
		self.assertEqual(4, register["d"].Bits)

	def test_ShiftRegister_NoInput(self) -> None:
		with self.assertRaises(ValueError) as context:
			ShiftRegister(serialInput=False)

		self.assertEqual("Parameters 'serialInput' and 'parallelLoad' are both 'False'.", str(context.exception))
