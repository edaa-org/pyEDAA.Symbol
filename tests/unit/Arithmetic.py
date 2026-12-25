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
"""Unit tests of :mod:`pyEDAA.Symbol.Arithmetic`."""
from pyTooling.Graph.Layout   import PortSide

from pyEDAA.Symbol            import PortKind
from pyEDAA.Symbol.Arithmetic import ComparisonOperation, ShiftOperation, Adder, Subtractor, Multiplier, Comparator, \
                                     ALU, Shifter

from tests.unit               import SymbolTestcase


if __name__ == "__main__":  # pragma: no cover
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unittest <testcase module>'")
	exit(1)


class Arithmetic(SymbolTestcase):
	def test_Adder(self) -> None:
		adder = Adder(16, carryIn=True, carryOut=True)

		self.assertPortNames(adder, "a b y ci co")
		self.assertEqual(16, adder.BitWidth)
		self.assertTrue(adder.HasCarryIn)
		self.assertTrue(adder.HasCarryOut)
		self.assertIs(PortSide.North, adder["ci"].Side)
		self.assertIs(PortKind.CarryOut, adder["co"].Kind)
		self.assertEqual("+", adder.Qualifier)

	def test_Subtractor(self) -> None:
		subtractor = Subtractor()

		self.assertPortNames(subtractor, "a b y")
		self.assertEqual("−", subtractor.Qualifier)

	def test_Multiplier(self) -> None:
		self.assertEqual(16, Multiplier(8)["y"].Width)
		self.assertEqual(8, Multiplier(8, resultWidth=8).ResultWidth)

	def test_Comparator(self) -> None:
		comparator = Comparator(8, operation=ComparisonOperation.LessEqual)

		self.assertPortNames(comparator, "a b y")
		self.assertEqual(1, comparator["y"].Width)
		self.assertEqual("A≤B", comparator["y"].Label)
		self.assertEqual("≤", comparator.Qualifier)
		self.assertIs(ComparisonOperation.LessEqual, comparator.Operation)

	def test_ALU(self) -> None:
		alu = ALU(32, operationWidth=4, carryIn=True, carryOut=True, zeroFlag=True)

		self.assertPortNames(alu, "a b y op ci zero co")
		self.assertEqual(4, alu.OperationWidth)
		self.assertEqual(4, alu["op"].Width)
		self.assertIs(PortKind.Select, alu["op"].Kind)

	def test_Shifter(self) -> None:
		shifter = Shifter(32, operation=ShiftOperation.ShiftRightArithmetic)

		self.assertPortNames(shifter, "a b y")
		self.assertEqual(5, shifter["b"].Width)
		self.assertEqual(">>>", shifter.Qualifier)

	def test_ParameterChecks(self) -> None:
		for cls, keywords, exception, message in (
			(Adder,      {"width": 0},           ValueError, "Parameter 'width' isn't positive."),
			(Adder,      {"carryIn": 1},         TypeError,  "Parameter 'carryIn' is not of type 'bool'."),
			(Multiplier, {"resultWidth": 0},     ValueError, "Parameter 'resultWidth' isn't positive."),
			(Comparator, {"operation": None},    ValueError, "Parameter 'operation' is None."),
			(Comparator, {"operation": "<"},     TypeError,  "Parameter 'operation' is not of type 'ComparisonOperation'."),
			(ALU,        {"operationWidth": 0},  ValueError, "Parameter 'operationWidth' isn't positive."),
			(Shifter,    {"operation": "<<"},    TypeError,  "Parameter 'operation' is not of type 'ShiftOperation'."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					cls(**keywords)

				self.assertEqual(message, str(context.exception))
