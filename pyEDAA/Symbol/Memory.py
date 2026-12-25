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
Memory symbols: single-port and dual-port RAMs, ROMs, FIFOs and register files.

Addresses, data inputs, enables and the clock are on the west side, data outputs and status flags on the east side.
The qualifier names the memory's kind and organization, e.g. ``RAM 256×8``.
"""
from __future__             import annotations

from math                   import ceil, log2
from typing                 import ClassVar, Optional as Nullable

from pyTooling.Common       import getFullyQualifiedName
from pyTooling.Decorators   import export, readonly
from pyTooling.MetaClasses  import abstractclass, abstractmethod
from pyTooling.Graph.Layout import PortSide

from pyEDAA.Symbol          import PortDirection, PortKind, SymbolPort, BlockSymbol


@export
@abstractclass
class Memory(BlockSymbol):
	"""
	Abstract base-class of memories: a number of words of a number of bits.

	A derived class lists its ports per side in :meth:`_West` and :meth:`_East`: name, kind, width and label.
	"""

	_depth:     int  #: Number of words.
	_HEADER: ClassVar[bool] = True  #: The qualifier and the organization are written in a row at the top.

	_dataWidth: int  #: Number of bits of a word.

	def __init__(self, depth: int, dataWidth: int) -> None:
		"""
		Initializes a memory.

		:param depth:       Number of words.
		:param dataWidth:   Number of bits of a word.
		:raises ValueError: If parameter 'depth' is None.
		:raises TypeError:  If parameter 'depth' is not of type :class:`int`.
		:raises ValueError: If parameter 'depth' is less than 2.
		:raises ValueError: If parameter 'dataWidth' is None.
		:raises TypeError:  If parameter 'dataWidth' is not of type :class:`int`.
		:raises ValueError: If parameter 'dataWidth' isn't positive.
		"""
		super().__init__()

		if depth is None:
			raise ValueError("Parameter 'depth' is None.")
		elif not isinstance(depth, int) or isinstance(depth, bool):
			ex = TypeError("Parameter 'depth' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(depth)}'.")
			raise ex
		elif depth < 2:
			ex = ValueError("Parameter 'depth' is less than 2.")
			ex.add_note(f"Got value '{depth}'.")
			raise ex

		if dataWidth is None:
			raise ValueError("Parameter 'dataWidth' is None.")
		elif not isinstance(dataWidth, int) or isinstance(dataWidth, bool):
			ex = TypeError("Parameter 'dataWidth' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(dataWidth)}'.")
			raise ex
		elif dataWidth < 1:
			ex = ValueError("Parameter 'dataWidth' isn't positive.")
			ex.add_note(f"Got value '{dataWidth}'.")
			raise ex

		self._depth =     depth
		self._dataWidth = dataWidth

	def _Build(self) -> None:
		"""Arrange the block for the ports of :meth:`_West` and :meth:`_East` and add them."""
		west =  self._West()
		east =  self._East()
		width = max(48.0, len(self.Qualifier) * 7.0 + 12.0)
		self._Arrange(len(west), len(east), 0, 0, width)
		for side, direction, ports in ((PortSide.West, PortDirection.In, west), (PortSide.East, PortDirection.Out, east)):
			for index, (name, kind, bits, label) in enumerate(ports):
				offset = self._Offset(side, index, len(ports))
				SymbolPort(name, direction, side, offset, kind=kind, width=bits, label=label, parent=self)

	@abstractmethod
	def _West(self) -> list[tuple[str, PortKind, Nullable[int], str]]:
		"""
		Return the input ports: name, kind, width and label.

		:returns: The ports from top to bottom; the clock is the last one.
		"""

	def _East(self) -> list[tuple[str, PortKind, Nullable[int], str]]:
		"""
		Return the output ports: name, kind, width and label.

		:returns: The ports from top to bottom.
		"""
		return [("q", PortKind.Data, self._dataWidth, "Q")]

	@readonly
	def Depth(self) -> int:
		"""
		Read-only property to access the number of words (:attr:`_depth`).

		:returns: The depth.
		"""
		return self._depth

	@readonly
	def DataWidth(self) -> int:
		"""
		Read-only property to access the number of bits of a word (:attr:`_dataWidth`).

		:returns: The word width.
		"""
		return self._dataWidth

	@readonly
	def AddressWidth(self) -> int:
		"""
		Read-only property to return the number of bits of an address.

		:returns: ``ceil(log2(depth))``.
		"""
		return ceil(log2(self._depth))

	@readonly
	def Qualifier(self) -> str:
		"""
		Read-only property to return the memory's kind and organization as the qualifying symbol.

		:returns: The class' qualifier, the depth and the word width, e.g. ``RAM 256×8``.
		"""
		return f"{self._QUALIFIER} {self._depth}×{self._dataWidth}"


@export
class RAM(Memory):
	"""A single-port RAM: address ``addr``, data ``d``, write enable ``we`` and clock ``clk``, data output ``q``."""

	_QUALIFIER: ClassVar[str] = "RAM"  #: Qualifying symbol of a RAM, followed by the organization.

	def __init__(self, depth: int = 256, dataWidth: int = 8) -> None:
		"""
		Initializes a single-port RAM.

		:param depth:       Optional, number of words. Default: ``256``.
		:param dataWidth:   Optional, number of bits of a word. Default: ``8``.
		:raises ValueError: If parameter 'depth' is None.
		:raises TypeError:  If parameter 'depth' is not of type :class:`int`.
		:raises ValueError: If parameter 'depth' is less than 2.
		:raises ValueError: If parameter 'dataWidth' is None.
		:raises TypeError:  If parameter 'dataWidth' is not of type :class:`int`.
		:raises ValueError: If parameter 'dataWidth' isn't positive.
		"""
		super().__init__(depth, dataWidth)
		self._Build()

	def _West(self) -> list[tuple[str, PortKind, Nullable[int], str]]:
		"""
		Return the input ports: address, data, write enable and clock.

		:returns: The ports from top to bottom.
		"""
		return [
			("addr", PortKind.Address,     self.AddressWidth, "A"),
			("d",    PortKind.Data,        self._dataWidth,   "D"),
			("we",   PortKind.WriteEnable, None,              "WE"),
			("clk",  PortKind.Clock,       None,              "")
		]


@export
class DualPortRAM(Memory):
	"""
	A simple dual-port RAM: write address ``waddr``, data ``d``, write enable ``we``, read address ``raddr`` and clock
	``clk``, data output ``q``.
	"""

	_QUALIFIER: ClassVar[str] = "RAM"  #: Qualifying symbol of a RAM, followed by the organization.

	def __init__(self, depth: int = 256, dataWidth: int = 8) -> None:
		"""
		Initializes a simple dual-port RAM.

		:param depth:       Optional, number of words. Default: ``256``.
		:param dataWidth:   Optional, number of bits of a word. Default: ``8``.
		:raises ValueError: If parameter 'depth' is None.
		:raises TypeError:  If parameter 'depth' is not of type :class:`int`.
		:raises ValueError: If parameter 'depth' is less than 2.
		:raises ValueError: If parameter 'dataWidth' is None.
		:raises TypeError:  If parameter 'dataWidth' is not of type :class:`int`.
		:raises ValueError: If parameter 'dataWidth' isn't positive.
		"""
		super().__init__(depth, dataWidth)
		self._Build()

	def _West(self) -> list[tuple[str, PortKind, Nullable[int], str]]:
		"""
		Return the input ports: write address, data, write enable, read address and clock.

		:returns: The ports from top to bottom.
		"""
		return [
			("waddr", PortKind.Address,     self.AddressWidth, "WA"),
			("d",     PortKind.Data,        self._dataWidth,   "D"),
			("we",    PortKind.WriteEnable, None,              "WE"),
			("raddr", PortKind.Address,     self.AddressWidth, "RA"),
			("clk",   PortKind.Clock,       None,              "")
		]


@export
class ROM(Memory):
	"""A synchronous ROM: address ``addr`` and clock ``clk``, data output ``q``."""

	_QUALIFIER: ClassVar[str] = "ROM"  #: Qualifying symbol of a ROM, followed by the organization.

	def __init__(self, depth: int = 256, dataWidth: int = 8) -> None:
		"""
		Initializes a synchronous ROM.

		:param depth:       Optional, number of words. Default: ``256``.
		:param dataWidth:   Optional, number of bits of a word. Default: ``8``.
		:raises ValueError: If parameter 'depth' is None.
		:raises TypeError:  If parameter 'depth' is not of type :class:`int`.
		:raises ValueError: If parameter 'depth' is less than 2.
		:raises ValueError: If parameter 'dataWidth' is None.
		:raises TypeError:  If parameter 'dataWidth' is not of type :class:`int`.
		:raises ValueError: If parameter 'dataWidth' isn't positive.
		"""
		super().__init__(depth, dataWidth)
		self._Build()

	def _West(self) -> list[tuple[str, PortKind, Nullable[int], str]]:
		"""
		Return the input ports: address and clock.

		:returns: The ports from top to bottom.
		"""
		return [
			("addr", PortKind.Address, self.AddressWidth, "A"),
			("clk",  PortKind.Clock,   None,              "")
		]


@export
class FIFO(Memory):
	"""
	A synchronous FIFO: data ``d``, write enable ``wr``, read enable ``rd`` and clock ``clk``; data output ``q``, and the
	flags ``full`` and ``empty``.
	"""

	_QUALIFIER: ClassVar[str] = "FIFO"  #: Qualifying symbol of a FIFO, followed by the organization.

	def __init__(self, depth: int = 16, dataWidth: int = 8) -> None:
		"""
		Initializes a synchronous FIFO.

		:param depth:       Optional, number of words. Default: ``16``.
		:param dataWidth:   Optional, number of bits of a word. Default: ``8``.
		:raises ValueError: If parameter 'depth' is None.
		:raises TypeError:  If parameter 'depth' is not of type :class:`int`.
		:raises ValueError: If parameter 'depth' is less than 2.
		:raises ValueError: If parameter 'dataWidth' is None.
		:raises TypeError:  If parameter 'dataWidth' is not of type :class:`int`.
		:raises ValueError: If parameter 'dataWidth' isn't positive.
		"""
		super().__init__(depth, dataWidth)
		self._Build()

	def _West(self) -> list[tuple[str, PortKind, Nullable[int], str]]:
		"""
		Return the input ports: data, write enable, read enable and clock.

		:returns: The ports from top to bottom.
		"""
		return [
			("d",   PortKind.Data,        self._dataWidth, "D"),
			("wr",  PortKind.WriteEnable, None,            "WR"),
			("rd",  PortKind.ReadEnable,  None,            "RD"),
			("clk", PortKind.Clock,       None,            "")
		]

	def _East(self) -> list[tuple[str, PortKind, Nullable[int], str]]:
		"""
		Return the output ports: data and the flags full and empty.

		:returns: The ports from top to bottom.
		"""
		return [
			("q",     PortKind.Data,   self._dataWidth, "Q"),
			("full",  PortKind.Status, None,            "FULL"),
			("empty", PortKind.Status, None,            "EMPTY")
		]


@export
class RegisterFile(Memory):
	"""
	A register file: write address ``wa``, write data ``wd``, write enable ``we``, read addresses ``ra0``, ``ra1``, ...
	and clock ``clk``; read data ``rd0``, ``rd1``, ....
	"""

	_QUALIFIER: ClassVar[str] = "RF"  #: Qualifying symbol of a register file, followed by the organization.

	_readPorts: int  #: Number of read ports.

	def __init__(self, depth: int = 32, dataWidth: int = 32, *, readPorts: int = 2) -> None:
		"""
		Initializes a register file.

		:param depth:       Optional, number of registers. Default: ``32``.
		:param dataWidth:   Optional, number of bits of a register. Default: ``32``.
		:param readPorts:   Optional, number of read ports. Default: ``2``.
		:raises ValueError: If parameter 'depth' is None.
		:raises TypeError:  If parameter 'depth' is not of type :class:`int`.
		:raises ValueError: If parameter 'depth' is less than 2.
		:raises ValueError: If parameter 'dataWidth' is None.
		:raises TypeError:  If parameter 'dataWidth' is not of type :class:`int`.
		:raises ValueError: If parameter 'dataWidth' isn't positive.
		:raises ValueError: If parameter 'readPorts' is None.
		:raises TypeError:  If parameter 'readPorts' is not of type :class:`int`.
		:raises ValueError: If parameter 'readPorts' isn't positive.
		"""
		super().__init__(depth, dataWidth)

		if readPorts is None:
			raise ValueError("Parameter 'readPorts' is None.")
		elif not isinstance(readPorts, int) or isinstance(readPorts, bool):
			ex = TypeError("Parameter 'readPorts' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(readPorts)}'.")
			raise ex
		elif readPorts < 1:
			ex = ValueError("Parameter 'readPorts' isn't positive.")
			ex.add_note(f"Got value '{readPorts}'.")
			raise ex

		self._readPorts = readPorts
		self._Build()

	@readonly
	def ReadPorts(self) -> int:
		"""
		Read-only property to access the number of read ports (:attr:`_readPorts`).

		:returns: The number of read ports.
		"""
		return self._readPorts

	def _West(self) -> list[tuple[str, PortKind, Nullable[int], str]]:
		"""
		Return the input ports: write address, write data, write enable, read addresses and clock.

		:returns: The ports from top to bottom.
		"""
		ports = [
			("wa", PortKind.Address,     self.AddressWidth, "WA"),
			("wd", PortKind.Data,        self._dataWidth,   "WD"),
			("we", PortKind.WriteEnable, None,              "WE")
		]
		for index in range(self._readPorts):
			ports.append((f"ra{index}", PortKind.Address, self.AddressWidth, f"RA{index}"))

		ports.append(("clk", PortKind.Clock, None, ""))
		return ports

	def _East(self) -> list[tuple[str, PortKind, Nullable[int], str]]:
		"""
		Return the output ports: the read data.

		:returns: The ports from top to bottom.
		"""
		return [(f"rd{index}", PortKind.Data, self._dataWidth, f"RD{index}") for index in range(self._readPorts)]
