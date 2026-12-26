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
Arithmetic symbols: adders, subtractors, multipliers, comparators, ALUs and shifters.

Operands ``a`` and ``b`` are on the west side, the result ``y`` on the east side, carries on the north (in) and south
(out) side. The qualifier is the operation's sign, e.g. ``+`` for an adder.
"""
from __future__             import annotations

from enum                   import Enum
from math                   import ceil, log2
from typing                 import ClassVar, Optional as Nullable

from pyTooling.Common       import getFullyQualifiedName
from pyTooling.Decorators   import export, readonly
from pyTooling.MetaClasses  import abstractclass
from pyTooling.Graph.Layout import PortSide

from pyEDAA.Symbol          import PortDirection, PortKind, SymbolPort, BlockSymbol


@export
class ComparisonOperation(Enum):
	"""Comparison of a comparator: the enumeration's value is the operation's sign."""

	Equal =        "="  #: ``a = b``
	NotEqual =     "≠"  #: ``a ≠ b``
	LessThan =     "<"  #: ``a < b``
	LessEqual =    "≤"  #: ``a ≤ b``
	GreaterThan =  ">"  #: ``a > b``
	GreaterEqual = "≥"  #: ``a ≥ b``


@export
class ShiftOperation(Enum):
	"""Operation of a shifter: the enumeration's value is the operation's sign."""

	ShiftLeft =            "<<"   #: Logical shift to the left.
	ShiftRightLogical =    ">>"   #: Logical shift to the right: zeros enter at the most significant bit.
	ShiftRightArithmetic = ">>>"  #: Arithmetic shift to the right: the sign bit is kept.
	RotateLeft =           "ROL"  #: Rotation to the left.
	RotateRight =          "ROR"  #: Rotation to the right.


@export
@abstractclass
class Operator(BlockSymbol):
	"""
	Abstract base-class of arithmetic symbols: operands ``a`` and ``b`` on the west side, result ``y`` on the east side.
	"""

	_bits: int  #: Number of bits of the operands.

	def __init__(self, bits: int, east: int, north: int, south: int, bodyWidth: float) -> None:
		"""
		Initializes an arithmetic symbol with the box and body for its operands and its further ports per side.

		:param bits:        Number of bits of the operands.
		:param east:        Number of ports on the east side.
		:param north:       Number of ports on the north side.
		:param south:       Number of ports on the south side.
		:param bodyWidth:   Smallest width of the body.
		:raises ValueError: If parameter 'bits' is None.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		"""
		if bits is None:
			raise ValueError("Parameter 'bits' is None.")
		elif not isinstance(bits, int) or isinstance(bits, bool):
			ex = TypeError("Parameter 'bits' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(bits)}'.")
			raise ex
		elif bits < 1:
			ex = ValueError("Parameter 'bits' isn't positive.")
			ex.add_note(f"Got value '{bits}'.")
			raise ex

		super().__init__(2, east, north, south, bodyWidth)

		self._bits = bits

	@readonly
	def Bits(self) -> int:
		"""
		Read-only property to access the number of bits of the operands (:attr:`_bits`).

		:returns: The number of bits.
		"""
		return self._bits

	def _AddOperands(
		self,
		west:        int,
		bBits:       Nullable[int],
		resultBits:  Nullable[int],
		east:        int,
		resultLabel: str = "Y"
	) -> None:
		"""
		Add operands ``a``, ``b`` and result ``y``.

		:param west:        Number of ports on the west side.
		:param bBits:       Number of bits of operand ``b``, or ``None`` for a single-bit pin.
		:param resultBits:  Number of bits of result ``y``, or ``None`` for a single-bit pin.
		:param east:        Number of ports on the east side.
		:param resultLabel: Optional, label of result ``y``. Default: ``"Y"``.
		"""
		offset = self._Offset(PortSide.West, 0, west)
		SymbolPort("a", PortDirection.In, PortSide.West, offset, bits=self._bits, label="A", parent=self)
		offset = self._Offset(PortSide.West, 1, west)
		SymbolPort("b", PortDirection.In, PortSide.West, offset, bits=bBits, label="B", parent=self)
		offset = self._Offset(PortSide.East, 0, east)
		SymbolPort("y", PortDirection.Out, PortSide.East, offset, bits=resultBits, label=resultLabel, parent=self)


@export
@abstractclass
class CarryOperator(Operator):
	"""Abstract base-class of adders and subtractors: optional carry input ``ci`` and carry output ``co``."""

	_carryIn:  bool  #: If ``True``, the symbol has the carry input ``ci``.
	_carryOut: bool  #: If ``True``, the symbol has the carry output ``co``.

	def __init__(self, bits: int = 8, *, carryIn: bool = False, carryOut: bool = False) -> None:
		"""
		Initializes an adder or subtractor.

		:param bits:        Optional, number of bits of the operands and the result. Default: ``8``.
		:param carryIn:     Optional, if ``True``, the symbol has the carry input ``ci``. Default: ``False``.
		:param carryOut:    Optional, if ``True``, the symbol has the carry output ``co``. Default: ``False``.
		:raises ValueError: If parameter 'bits' is None.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		:raises TypeError:  If parameter 'carryIn' is not of type :class:`bool`.
		:raises TypeError:  If parameter 'carryOut' is not of type :class:`bool`.
		"""
		for name, flag in (
			("carryIn",  carryIn),
			("carryOut", carryOut)
		):
			if not isinstance(flag, bool):
				ex = TypeError(f"Parameter '{name}' is not of type 'bool'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(flag)}'.")
				raise ex

		super().__init__(bits, 1, 1 if carryIn else 0, 1 if carryOut else 0, 44.0)

		self._carryIn =  carryIn
		self._carryOut = carryOut

		self._AddOperands(2, bits, bits, 1)
		if carryIn:
			offset = self._Offset(PortSide.North, 0, 1)
			SymbolPort("ci", PortDirection.In, PortSide.North, offset, kind=PortKind.Carry, parent=self)

		if carryOut:
			offset = self._Offset(PortSide.South, 0, 1)
			SymbolPort("co", PortDirection.Out, PortSide.South, offset, kind=PortKind.Carry, parent=self)

	@readonly
	def HasCarryIn(self) -> bool:
		"""
		Read-only property to access, if the symbol has a carry input (:attr:`_carryIn`).

		:returns: ``True``, if port ``ci`` exists.
		"""
		return self._carryIn

	@readonly
	def HasCarryOut(self) -> bool:
		"""
		Read-only property to access, if the symbol has a carry output (:attr:`_carryOut`).

		:returns: ``True``, if port ``co`` exists.
		"""
		return self._carryOut


@export
class Adder(CarryOperator):
	"""An adder: ``y = a + b + ci``."""

	_QUALIFIER: ClassVar[str] = "+"  #: Qualifying symbol: the sign of the addition.


@export
class Subtractor(CarryOperator):
	"""A subtractor: ``y = a - b - ci``; the carries are borrows."""

	_QUALIFIER: ClassVar[str] = "−"  #: Qualifying symbol: the sign of the subtraction.


@export
class Multiplier(Operator):
	"""A multiplier: ``y = a × b``, by default twice as wide as the operands."""

	_QUALIFIER: ClassVar[str] = "×"  #: Qualifying symbol: the sign of the multiplication.

	_resultBits: int  #: Number of bits of the result.

	def __init__(self, bits: int = 8, *, resultBits: Nullable[int] = None) -> None:
		"""
		Initializes a multiplier.

		:param bits:        Optional, number of bits of the operands. Default: ``8``.
		:param resultBits:  Optional, number of bits of the result. Default: ``None``, twice the operands' number of bits.
		:raises ValueError: If parameter 'bits' is None.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		:raises TypeError:  If parameter 'resultBits' is not of type :class:`int`.
		:raises ValueError: If parameter 'resultBits' isn't positive.
		"""
		if resultBits is not None:
			if not isinstance(resultBits, int) or isinstance(resultBits, bool):
				ex = TypeError("Parameter 'resultBits' is not of type 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(resultBits)}'.")
				raise ex
			elif resultBits < 1:
				ex = ValueError("Parameter 'resultBits' isn't positive.")
				ex.add_note(f"Got value '{resultBits}'.")
				raise ex

		super().__init__(bits, 1, 0, 0, 44.0)

		self._resultBits = 2 * bits if resultBits is None else resultBits

		self._AddOperands(2, bits, self._resultBits, 1)

	@readonly
	def ResultBits(self) -> int:
		"""
		Read-only property to access the number of bits of the result (:attr:`_resultBits`).

		:returns: The number of bits of the result.
		"""
		return self._resultBits


@export
class Comparator(Operator):
	"""A comparator: the one-bit result ``y`` is true, if ``a`` and ``b`` compare by the operation."""

	_QUALIFIER: ClassVar[str] = "COMP"  #: Qualifying symbol of a comparator.

	_operation: ComparisonOperation  #: The comparison.

	def __init__(self, bits: int = 8, *, operation: ComparisonOperation = ComparisonOperation.Equal) -> None:
		"""
		Initializes a comparator.

		:param bits:        Optional, number of bits of the operands. Default: ``8``.
		:param operation:   Optional, the comparison. Default: :attr:`ComparisonOperation.Equal`.
		:raises ValueError: If parameter 'bits' is None.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		:raises ValueError: If parameter 'operation' is None.
		:raises TypeError:  If parameter 'operation' is not of type :class:`ComparisonOperation`.
		"""
		if operation is None:
			raise ValueError("Parameter 'operation' is None.")
		elif not isinstance(operation, ComparisonOperation):
			ex = TypeError("Parameter 'operation' is not of type 'ComparisonOperation'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(operation)}'.")
			raise ex

		super().__init__(bits, 1, 0, 0, 68.0)

		self._operation = operation

		self._AddOperands(2, bits, None, 1, f"A{operation.value}B")

	@readonly
	def Operation(self) -> ComparisonOperation:
		"""
		Read-only property to access the comparison (:attr:`_operation`).

		:returns: The comparison.
		"""
		return self._operation

	@readonly
	def Qualifier(self) -> str:
		"""
		Read-only property to access the qualifying symbol: the comparison's sign (:attr:`_operation`).

		:returns: The sign, e.g. ``<``.
		"""
		return self._operation.value  # type: ignore[no-any-return]


@export
class ALU(Operator):
	"""
	An arithmetic logic unit: operands ``a`` and ``b``, operation select ``op`` and optional carry input ``ci`` on the
	north side, result ``y`` and optional zero flag ``zero`` on the east side, optional carry output ``co`` on the south
	side.
	"""

	_QUALIFIER: ClassVar[str] = "ALU"  #: Qualifying symbol of an arithmetic logic unit.

	_operationBits: int   #: Number of bits of the operation select.
	_carryIn:       bool  #: If ``True``, the ALU has the carry input ``ci``.
	_carryOut:      bool  #: If ``True``, the ALU has the carry output ``co``.
	_zeroFlag:      bool  #: If ``True``, the ALU has the zero flag ``zero``.

	def __init__(
		self,
		bits:          int = 8,
		*,
		operationBits: int = 3,
		carryIn:       bool = False,
		carryOut:      bool = False,
		zeroFlag:      bool = False
	) -> None:
		"""
		Initializes an arithmetic logic unit.

		:param bits:          Optional, number of bits of the operands and the result. Default: ``8``.
		:param operationBits: Optional, number of bits of the operation select. Default: ``3``.
		:param carryIn:       Optional, if ``True``, the ALU has the carry input ``ci``. Default: ``False``.
		:param carryOut:      Optional, if ``True``, the ALU has the carry output ``co``. Default: ``False``.
		:param zeroFlag:      Optional, if ``True``, the ALU has the zero flag ``zero``. Default: ``False``.
		:raises ValueError:   If parameter 'bits' is None.
		:raises TypeError:    If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:   If parameter 'bits' isn't positive.
		:raises ValueError:   If parameter 'operationBits' is None.
		:raises TypeError:    If parameter 'operationBits' is not of type :class:`int`.
		:raises ValueError:   If parameter 'operationBits' isn't positive.
		:raises TypeError:    If parameter 'carryIn' is not of type :class:`bool`.
		:raises TypeError:    If parameter 'carryOut' is not of type :class:`bool`.
		:raises TypeError:    If parameter 'zeroFlag' is not of type :class:`bool`.
		"""
		if operationBits is None:
			raise ValueError("Parameter 'operationBits' is None.")
		elif not isinstance(operationBits, int) or isinstance(operationBits, bool):
			ex = TypeError("Parameter 'operationBits' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(operationBits)}'.")
			raise ex
		elif operationBits < 1:
			ex = ValueError("Parameter 'operationBits' isn't positive.")
			ex.add_note(f"Got value '{operationBits}'.")
			raise ex

		for name, flag in (
			("carryIn",  carryIn),
			("carryOut", carryOut),
			("zeroFlag", zeroFlag)
		):
			if not isinstance(flag, bool):
				ex = TypeError(f"Parameter '{name}' is not of type 'bool'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(flag)}'.")
				raise ex

		north = 2 if carryIn else 1
		east =  2 if zeroFlag else 1
		super().__init__(bits, east, north, 1 if carryOut else 0, 44.0)

		self._operationBits = operationBits
		self._carryIn =       carryIn
		self._carryOut =      carryOut
		self._zeroFlag =      zeroFlag

		self._AddOperands(2, bits, bits, east)
		offset = self._Offset(PortSide.North, 0, north)
		SymbolPort(
			"op", PortDirection.In, PortSide.North, offset,
			kind=PortKind.Select,
			bits=operationBits,
			label="OP",
			parent=self
		)
		if carryIn:
			offset = self._Offset(PortSide.North, 1, north)
			SymbolPort("ci", PortDirection.In, PortSide.North, offset, kind=PortKind.Carry, parent=self)

		if zeroFlag:
			offset = self._Offset(PortSide.East, 1, east)
			SymbolPort("zero", PortDirection.Out, PortSide.East, offset, kind=PortKind.Status, label="Z", parent=self)

		if carryOut:
			offset = self._Offset(PortSide.South, 0, 1)
			SymbolPort("co", PortDirection.Out, PortSide.South, offset, kind=PortKind.Carry, parent=self)

	@readonly
	def OperationBits(self) -> int:
		"""
		Read-only property to access the number of bits of the operation select (:attr:`_operationBits`).

		:returns: The number of bits of the operation select.
		"""
		return self._operationBits


@export
class Shifter(Operator):
	"""A shifter (barrel shifter): data ``a`` shifted by amount ``b``, result ``y``."""

	_QUALIFIER: ClassVar[str] = "SHIFT"  #: Qualifying symbol of a shifter.

	_operation: ShiftOperation  #: The shift or rotation.

	def __init__(self, bits: int = 8, *, operation: ShiftOperation = ShiftOperation.ShiftLeft) -> None:
		"""
		Initializes a shifter.

		The amount ``b`` is ``ceil(log2(bits))`` bits wide.

		:param bits:        Optional, number of bits of the data and the result. Default: ``8``.
		:param operation:   Optional, the shift or rotation. Default: :attr:`ShiftOperation.ShiftLeft`.
		:raises ValueError: If parameter 'bits' is None.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		:raises ValueError: If parameter 'operation' is None.
		:raises TypeError:  If parameter 'operation' is not of type :class:`ShiftOperation`.
		"""
		if operation is None:
			raise ValueError("Parameter 'operation' is None.")
		elif not isinstance(operation, ShiftOperation):
			ex = TypeError("Parameter 'operation' is not of type 'ShiftOperation'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(operation)}'.")
			raise ex

		super().__init__(bits, 1, 0, 0, 44.0)

		self._operation = operation

		amount = ceil(log2(bits)) if bits > 1 else 1
		self._AddOperands(2, None if amount == 1 else amount, bits, 1)

	@readonly
	def Operation(self) -> ShiftOperation:
		"""
		Read-only property to access the shift or rotation (:attr:`_operation`).

		:returns: The operation.
		"""
		return self._operation

	@readonly
	def Qualifier(self) -> str:
		"""
		Read-only property to access the qualifying symbol: the operation's sign (:attr:`_operation`).

		:returns: The sign, e.g. ``<<``.
		"""
		return self._operation.value  # type: ignore[no-any-return]
