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
"""Unit tests of :mod:`pyEDAA.Symbol.Memory`."""
from pyTooling.MetaClasses import AbstractClassError

from pyEDAA.Symbol         import PortKind
from pyEDAA.Symbol.Memory  import Memory, RAM, DualPortRAM, ROM, FIFO, RegisterFile

from tests.unit            import SymbolTestcase


if __name__ == "__main__":  # pragma: no cover
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unittest <testcase module>'")
	exit(1)


class Memories(SymbolTestcase):
	def test_RAM(self) -> None:
		ram = RAM(1024, 16)

		self.assertPortNames(ram, "addr d we clk q")
		self.assertEqual(1024, ram.Depth)
		self.assertEqual(16, ram.DataBits)
		self.assertEqual(10, ram.AddressBits)
		self.assertEqual(10, ram["addr"].Bits)
		self.assertIs(PortKind.WriteEnable, ram["we"].Kind)
		self.assertIsNone(ram["we"].Bits)
		self.assertIsNone(ram["clk"].Bits)
		self.assertEqual("RAM 1024×16", ram.Qualifier)

	def test_DualPortRAM(self) -> None:
		self.assertPortNames(DualPortRAM(256, 8), "waddr d we raddr clk q")

	def test_ROM(self) -> None:
		rom = ROM(300, 8)

		self.assertPortNames(rom, "addr clk q")
		self.assertEqual(9, rom.AddressBits)

	def test_FIFO(self) -> None:
		fifo = FIFO(16, 8)

		self.assertPortNames(fifo, "d wr rd clk q full empty")
		self.assertIs(PortKind.Empty, fifo["empty"].Kind)
		self.assertEqual("FIFO 16×8", fifo.Qualifier)

	def test_RegisterFile(self) -> None:
		registerFile = RegisterFile(32, 32, readPorts=3)

		self.assertPortNames(registerFile, "wa wd we ra0 ra1 ra2 clk rd0 rd1 rd2")
		self.assertEqual(3, registerFile.ReadPorts)
		self.assertEqual(5, registerFile["ra2"].Bits)

	def test_Abstract(self) -> None:
		with self.assertRaises(AbstractClassError):
			Memory(16, 8)

	def test_SizeRequired(self) -> None:
		for symbol in (RAM, DualPortRAM, ROM, FIFO, RegisterFile):
			with self.subTest(symbol=symbol.__name__):
				with self.assertRaises(TypeError):
					symbol()

				with self.assertRaises(TypeError):
					symbol(16)

	def test_ParameterChecks(self) -> None:
		for arguments, keywords, exception, message in (
			((None, 8), {},                 ValueError, "Parameter 'depth' is None."),
			(("16", 8), {},                 TypeError,  "Parameter 'depth' is not of type 'int'."),
			((1, 8),    {},                 ValueError, "Parameter 'depth' is less than 2."),
			((16, None), {},                ValueError, "Parameter 'dataBits' is None."),
			((16, 8.0), {},                 TypeError,  "Parameter 'dataBits' is not of type 'int'."),
			((16, 0),   {},                 ValueError, "Parameter 'dataBits' isn't positive."),
			((16, 8),   {"readPorts": 0},   ValueError, "Parameter 'readPorts' isn't positive."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					RegisterFile(*arguments, **keywords)

				self.assertEqual(message, str(context.exception))
