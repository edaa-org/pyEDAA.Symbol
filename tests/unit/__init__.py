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
"""
Helper classes for unit tests.
"""
from pyTooling.Graph.Layout import PortSide
from pyTooling.Testing      import Testcase

from pyEDAA.Symbol          import Symbol


class SymbolTestcase(Testcase):
	"""A testcase with assertions on symbols."""

	def assertPortsOnBox(self, symbol: Symbol) -> None:
		"""
		Assert, that every port of a symbol lies on its side of the symbol's box, and the body lies inside the box.

		:param symbol: The symbol to check.
		"""
		body = symbol.Body
		self.assertTrue(0 <= body.MinX <= body.MaxX <= symbol.Width, f"Body of {symbol!r} isn't inside the box.")
		self.assertTrue(0 <= body.MinY <= body.MaxY <= symbol.Height, f"Body of {symbol!r} isn't inside the box.")
		for port in symbol:
			length = symbol.Height if port.Side is PortSide.West or port.Side is PortSide.East else symbol.Width
			self.assertTrue(0 < port.Offset < length, f"Port {port!r} of {symbol!r} isn't on its side.")

	def assertPortNames(self, symbol: Symbol, names: str) -> None:
		"""
		Assert the names of a symbol's ports, in the order the symbol added them.

		:param symbol: The symbol to check.
		:param names:  The expected names, separated by spaces.
		"""
		self.assertListEqual(names.split(), [port.Name for port in symbol])
		self.assertPortsOnBox(symbol)
