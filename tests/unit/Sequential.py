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

from pyEDAA.Symbol            import Activity, PortKind
from pyEDAA.Symbol.Sequential import ClockEdge, ResetKind, StorageElement, FlipFlop, DFlipFlop, TFlipFlop, JKFlipFlop, \
                                     Register, Latch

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
			clockEnable=True,
			clockEnableActivity=Activity.LowActive,
			reset=ResetKind.Asynchronous,
			resetActivity=Activity.LowActive,
			preset=ResetKind.Synchronous,
			invertedOutput=True
		)

		self.assertPortNames(flipflop, "d ce clk q qn set rst")
		self.assertEqual(4, flipflop.Bits)
		self.assertIs(ClockEdge.Falling, flipflop.ClockEdge)
		self.assertTrue(flipflop.HasClockEnable)
		self.assertTrue(flipflop.HasInvertedOutput)
		self.assertIs(Activity.LowActive, flipflop.ClockEnableActivity)
		self.assertIs(Activity.LowActive, flipflop.ResetActivity)
		self.assertIs(Activity.HighActive, flipflop.PresetActivity)
		self.assertIs(PortKind.Enable, flipflop["ce"].Kind)
		self.assertEqual("CE", flipflop["ce"].Label)
		self.assertTrue(flipflop["ce"].Inverted)
		self.assertTrue(flipflop["clk"].Inverted)
		self.assertTrue(flipflop["qn"].Inverted)
		self.assertIs(PortSide.North, flipflop["set"].Side)
		self.assertEqual("SS", flipflop["set"].Label)
		self.assertFalse(flipflop["set"].Inverted)
		self.assertIs(PortSide.South, flipflop["rst"].Side)
		self.assertEqual("R", flipflop["rst"].Label)
		self.assertTrue(flipflop["rst"].Inverted)

	def test_TFlipFlop(self) -> None:
		self.assertPortNames(TFlipFlop(), "t clk q")

	def test_JKFlipFlop(self) -> None:
		self.assertPortNames(JKFlipFlop(), "j k clk q")

	def test_Register(self) -> None:
		register = Register(8, clockEnable=True)

		self.assertPortNames(register, "d ce clk q")
		self.assertEqual(8, register.Bits)
		self.assertFalse(register["ce"].Inverted)
		self.assertIsInstance(register, DFlipFlop)

	def test_Register_BitsNone(self) -> None:
		"""Without a number of bits, it's a :class:`DFlipFlop`."""
		with self.assertRaises(ValueError) as context:
			Register(None)

		self.assertEqual("Parameter 'bits' is None.", str(context.exception))

	def test_Latch(self) -> None:
		latch = Latch(gateActivity=Activity.LowActive)

		self.assertPortNames(latch, "d g q")
		self.assertIs(PortKind.Enable, latch["g"].Kind)
		self.assertEqual("G", latch["g"].Label)
		self.assertTrue(latch["g"].Inverted)
		self.assertIs(Activity.LowActive, latch.GateActivity)
		self.assertIsInstance(latch, StorageElement)
		self.assertNotIsInstance(latch, FlipFlop)

	def test_Latch_AllPorts(self) -> None:
		latch = Latch(
			4,
			reset=ResetKind.Synchronous,
			resetActivity=Activity.LowActive,
			preset=ResetKind.Asynchronous,
			presetActivity=Activity.LowActive,
			invertedOutput=True
		)

		self.assertPortNames(latch, "d g q qn set rst")
		self.assertEqual(4, latch.Bits)
		self.assertIs(Activity.HighActive, latch.GateActivity)
		self.assertFalse(latch["g"].Inverted)
		self.assertTrue(latch.HasInvertedOutput)
		self.assertIs(ResetKind.Synchronous, latch.Reset)
		self.assertIs(ResetKind.Asynchronous, latch.Preset)
		self.assertEqual("S", latch["set"].Label)
		self.assertEqual("SR", latch["rst"].Label)
		self.assertTrue(latch["set"].Inverted)
		self.assertTrue(latch["rst"].Inverted)

	def test_Latch_ParameterChecks(self) -> None:
		with self.assertRaises(ValueError) as context:
			Latch(gateActivity=None)

		self.assertEqual("Parameter 'gateActivity' is None.", str(context.exception))

		with self.assertRaises(TypeError) as context:
			Latch(gateActivity=1)

		self.assertEqual("Parameter 'gateActivity' is not of type 'Activity'.", str(context.exception))

	def test_Abstract(self) -> None:
		with self.assertRaises(AbstractClassError):
			StorageElement(1, None, Activity.HighActive, None, Activity.HighActive, False, 1)

		with self.assertRaises(AbstractClassError):
			FlipFlop()

	def test_ParameterChecks(self) -> None:
		for keywords, exception, message in (
			({"clockEdge": None},           ValueError, "Parameter 'clockEdge' is None."),
			({"clockEdge": "rising"},       TypeError,  "Parameter 'clockEdge' is not of type 'ClockEdge'."),
			({"clockEnable": 1},            TypeError,  "Parameter 'clockEnable' is not of type 'bool'."),
			({"clockEnableActivity": None}, ValueError, "Parameter 'clockEnableActivity' is None."),
			({"clockEnableActivity": 0},    TypeError,  "Parameter 'clockEnableActivity' is not of type 'Activity'."),
			({"reset": True},               TypeError,  "Parameter 'reset' is not of type 'ResetKind'."),
			({"resetActivity": None},       ValueError, "Parameter 'resetActivity' is None."),
			({"resetActivity": 0},          TypeError,  "Parameter 'resetActivity' is not of type 'Activity'."),
			({"preset": "sync"},            TypeError,  "Parameter 'preset' is not of type 'ResetKind'."),
			({"presetActivity": None},      ValueError, "Parameter 'presetActivity' is None."),
			({"presetActivity": True},      TypeError,  "Parameter 'presetActivity' is not of type 'Activity'."),
			({"invertedOutput": None},      TypeError,  "Parameter 'invertedOutput' is not of type 'bool'."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					DFlipFlop(**keywords)

				self.assertEqual(message, str(context.exception))
