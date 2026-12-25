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
Combinational symbols: logic gates, tristate buffers, multiplexers and demultiplexers.

A gate's class names its logic function (:class:`AndGate`, :class:`NorGate`, ...), its parameters the number of
inputs, the inverted inputs and the bit width. The shape comes from the drawing style: the distinctive shapes of
IEEE Std 91 (:class:`~pyEDAA.Symbol.Style.IEEE91Style`) or the rectangles of IEC 60617-12
(:class:`~pyEDAA.Symbol.Style.IEC60617Style`).
"""
from __future__             import annotations

from enum                   import Enum
from math                   import ceil, log2
from typing                 import TYPE_CHECKING, ClassVar, Iterable, Optional as Nullable

from pyTooling.Common       import getFullyQualifiedName
from pyTooling.Decorators   import export, readonly
from pyTooling.MetaClasses  import abstractclass
from pyTooling.Cartesian2D  import Element2D, BoundingBox2D
from pyTooling.Graph.Layout import PortSide

from pyEDAA.Symbol          import PortDirection, PortKind, Symbol, SymbolPort

if TYPE_CHECKING:
	from pyEDAA.Symbol.Style  import Style


@export
class LogicFunction(Enum):
	"""Logic function of a gate, without the output's inversion."""

	Buffer = 0  #: The output follows the input.
	And =    1  #: The output is true, if all inputs are true.
	Or =     2  #: The output is true, if at least one input is true.
	Xor =    3  #: The output is true, if an odd number of inputs is true.


@export
@abstractclass
class Gate(Symbol):
	"""
	Abstract base-class of logic gates: inputs ``i0``, ``i1``, ... on the west side, output ``y`` on the east side.

	A derived class sets the logic function (:attr:`_FUNCTION`), the output's inversion (:attr:`_INVERTED`) and the
	smallest number of inputs (:attr:`_MIN_INPUTS`). An inverted output has a bubble, an inverted input too.
	"""

	_FUNCTION:   ClassVar[LogicFunction]  #: The gate's logic function.
	_INVERTED:   ClassVar[bool]           #: If ``True``, the output is inverted (NAND, NOR, XNOR, inverter).
	_MIN_INPUTS: ClassVar[int] = 2        #: Smallest number of inputs.

	_invertedInputs: frozenset[int]  #: Indices of the inverted inputs.
	_bitWidth:       Nullable[int]   #: Number of bits of each port, or ``None`` for single-bit pins.

	def __init__(
		self,
		inputs:         int = 2,
		width:          Nullable[int] = None,
		*,
		invertedInputs: Nullable[Iterable[int]] = None
	) -> None:
		"""
		Initializes a logic gate.

		:param inputs:         Optional, number of inputs. Default: ``2``.
		:param width:          Optional, number of bits of each port for a bitwise gate on buses, or ``None`` for
		                       single-bit pins. Default: ``None``.
		:param invertedInputs: Optional, indices of the inverted inputs. Default: ``None``, no input is inverted.
		:raises ValueError:    If parameter 'inputs' is None.
		:raises TypeError:     If parameter 'inputs' is not of type :class:`int`.
		:raises ValueError:    If parameter 'inputs' is less than the gate's smallest number of inputs.
		:raises TypeError:     If parameter 'width' is not of type :class:`int`.
		:raises ValueError:    If parameter 'width' isn't positive.
		:raises TypeError:     If parameter 'invertedInputs' is not iterable.
		:raises TypeError:     If an element of parameter 'invertedInputs' is not of type :class:`int`.
		:raises ValueError:    If an element of parameter 'invertedInputs' is no input's index.
		"""
		super().__init__()

		if inputs is None:
			raise ValueError("Parameter 'inputs' is None.")
		elif not isinstance(inputs, int) or isinstance(inputs, bool):
			ex = TypeError("Parameter 'inputs' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(inputs)}'.")
			raise ex
		elif inputs < self._MIN_INPUTS:
			ex = ValueError(f"Parameter 'inputs' is less than {self._MIN_INPUTS}.")
			ex.add_note(f"Got value '{inputs}'.")
			raise ex

		if width is not None:
			if not isinstance(width, int) or isinstance(width, bool):
				ex = TypeError("Parameter 'width' is not of type 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(width)}'.")
				raise ex
			elif width < 1:
				ex = ValueError("Parameter 'width' isn't positive.")
				ex.add_note(f"Got value '{width}'.")
				raise ex

		inverted = set()
		if invertedInputs is not None:
			if not isinstance(invertedInputs, Iterable):
				ex = TypeError("Parameter 'invertedInputs' is not iterable.")
				ex.add_note(f"Got type '{getFullyQualifiedName(invertedInputs)}'.")
				raise ex

			for index in invertedInputs:
				if not isinstance(index, int) or isinstance(index, bool):
					ex = TypeError("Parameter 'invertedInputs' contains an element not of type 'int'.")
					ex.add_note(f"Got type '{getFullyQualifiedName(index)}'.")
					raise ex
				elif not 0 <= index < inputs:
					ex = ValueError(f"Parameter 'invertedInputs' contains an index out of range 0..{inputs - 1}.")
					ex.add_note(f"Got value '{index}'.")
					raise ex

				inverted.add(index)

		self._invertedInputs = frozenset(inverted)
		self._bitWidth =       width

		pitch =        self._PITCH
		lead =         self._LEAD
		height =       24.0 if self._FUNCTION is LogicFunction.Buffer else max(30.0, (inputs + 1) * pitch)
		body =         22.0 if self._FUNCTION is LogicFunction.Buffer else max(30.0, height / 2 + 16)
		bubble =       2 * self._BUBBLE if self._INVERTED else 0.0
		self._width =  2 * lead + body + bubble
		self._height = height
		self._body =   BoundingBox2D(lead, 0.0, lead + body, height)

		for index in range(inputs):
			SymbolPort(
				f"i{index}" if inputs > 1 else "a",
				PortDirection.In,
				PortSide.West,
				height / 2 + (index - (inputs - 1) / 2) * pitch,
				inverted=index in inverted,
				width=width,
				parent=self
			)

		SymbolPort("y", PortDirection.Out, PortSide.East, height / 2, inverted=self._INVERTED, width=width, parent=self)

	@readonly
	def Function(self) -> LogicFunction:
		"""
		Read-only property to access the gate's logic function (:attr:`_FUNCTION`).

		:returns: The logic function, without the output's inversion.
		"""
		return self._FUNCTION

	@readonly
	def IsOutputInverted(self) -> bool:
		"""
		Read-only property to access, if the gate's output is inverted (:attr:`_INVERTED`).

		:returns: ``True`` for NAND, NOR, XNOR gates and inverters.
		"""
		return self._INVERTED

	@readonly
	def InvertedInputs(self) -> frozenset[int]:
		"""
		Read-only property to access the indices of the inverted inputs (:attr:`_invertedInputs`).

		:returns: The indices.
		"""
		return self._invertedInputs

	@readonly
	def BitWidth(self) -> Nullable[int]:
		"""
		Read-only property to access the number of bits of each port (:attr:`_bitWidth`).

		:returns: The number of bits, or ``None`` for single-bit pins.
		"""
		return self._bitWidth

	def _DrawBody(self, style: Style) -> list[Element2D[float]]:
		"""
		Return the gate's body in a style.

		:param style: The drawing style.
		:returns:     The shapes of :meth:`Style.DrawGate <pyEDAA.Symbol.Style.Style.DrawGate>`.
		"""
		return style.DrawGate(self)

	def _Reach(self, style: Style, port: SymbolPort) -> float:
		"""
		Return the distance from a port to the gate's outline in a style.

		:param style: The drawing style.
		:param port:  The gate's port.
		:returns:     The distance of :meth:`Style.GateReach <pyEDAA.Symbol.Style.Style.GateReach>`.
		"""
		return style.GateReach(self, port)


@export
class AndGate(Gate):
	"""An AND gate."""

	_FUNCTION: ClassVar[LogicFunction] = LogicFunction.And  #: The gate's logic function: AND.
	_INVERTED: ClassVar[bool] =          False              #: The output is not inverted.


@export
class NandGate(Gate):
	"""A NAND gate: an AND gate with an inverted output."""

	_FUNCTION: ClassVar[LogicFunction] = LogicFunction.And  #: The gate's logic function: AND.
	_INVERTED: ClassVar[bool] =          True               #: The output is inverted.


@export
class OrGate(Gate):
	"""An OR gate."""

	_FUNCTION: ClassVar[LogicFunction] = LogicFunction.Or  #: The gate's logic function: OR.
	_INVERTED: ClassVar[bool] =          False             #: The output is not inverted.


@export
class NorGate(Gate):
	"""A NOR gate: an OR gate with an inverted output."""

	_FUNCTION: ClassVar[LogicFunction] = LogicFunction.Or  #: The gate's logic function: OR.
	_INVERTED: ClassVar[bool] =          True              #: The output is inverted.


@export
class XorGate(Gate):
	"""An XOR gate."""

	_FUNCTION: ClassVar[LogicFunction] = LogicFunction.Xor  #: The gate's logic function: XOR.
	_INVERTED: ClassVar[bool] =          False              #: The output is not inverted.


@export
class XnorGate(Gate):
	"""An XNOR gate: an XOR gate with an inverted output."""

	_FUNCTION: ClassVar[LogicFunction] = LogicFunction.Xor  #: The gate's logic function: XOR.
	_INVERTED: ClassVar[bool] =          True               #: The output is inverted.


@export
class Buffer(Gate):
	"""A buffer: input ``a``, output ``y``."""

	_FUNCTION:   ClassVar[LogicFunction] = LogicFunction.Buffer  #: The gate's logic function: BUFFER.
	_INVERTED:   ClassVar[bool] =          False                 #: The output is not inverted.
	_MIN_INPUTS: ClassVar[int] =           1                     #: A buffer has a single input.

	def __init__(self, width: Nullable[int] = None) -> None:
		"""
		Initializes a buffer.

		:param width:       Optional, number of bits of the input and the output, or ``None`` for single-bit pins.
		                    Default: ``None``.
		:raises TypeError:  If parameter 'width' is not of type :class:`int`.
		:raises ValueError: If parameter 'width' isn't positive.
		"""
		super().__init__(1, width)


@export
class Inverter(Buffer):
	"""An inverter (NOT gate): a buffer with an inverted output."""

	_INVERTED: ClassVar[bool] = True  #: The output is inverted.


@export
class TristateBuffer(Symbol):
	"""
	A tristate buffer: input ``a``, output ``y``, and the output enable ``en`` on the north side.

	Its body is drawn like a buffer's (:meth:`Style.DrawGate <pyEDAA.Symbol.Style.Style.DrawGate>`).
	"""

	_FUNCTION: ClassVar[LogicFunction] = LogicFunction.Buffer  #: Logic function of the body.

	_bitWidth:  Nullable[int]  #: Number of bits of the input and the output, or ``None`` for single-bit pins.
	_activeLow: bool           #: If ``True``, the enable is active low.

	def __init__(self, width: Nullable[int] = None, *, activeLow: bool = False) -> None:
		"""
		Initializes a tristate buffer.

		:param width:       Optional, number of bits of the input and the output, or ``None`` for single-bit pins.
		                    Default: ``None``.
		:param activeLow:   Optional, if ``True``, the enable is active low. Default: ``False``.
		:raises TypeError:  If parameter 'width' is not of type :class:`int`.
		:raises ValueError: If parameter 'width' isn't positive.
		:raises TypeError:  If parameter 'activeLow' is not of type :class:`bool`.
		"""
		super().__init__()

		if width is not None:
			if not isinstance(width, int) or isinstance(width, bool):
				ex = TypeError("Parameter 'width' is not of type 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(width)}'.")
				raise ex
			elif width < 1:
				ex = ValueError("Parameter 'width' isn't positive.")
				ex.add_note(f"Got value '{width}'.")
				raise ex

		if not isinstance(activeLow, bool):
			ex = TypeError("Parameter 'activeLow' is not of type 'bool'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(activeLow)}'.")
			raise ex

		self._bitWidth =  width
		self._activeLow = activeLow

		lead =         self._LEAD
		self._width =  2 * lead + 22.0
		self._height = lead + 24.0
		self._body =   BoundingBox2D(lead, lead, lead + 22.0, lead + 24.0)

		SymbolPort("a", PortDirection.In, PortSide.West, lead + 12.0, width=width, parent=self)
		SymbolPort(
			"en", PortDirection.In, PortSide.North, lead + 11.0,
			kind=PortKind.Enable,
			inverted=activeLow,
			parent=self
		)
		SymbolPort("y", PortDirection.Out, PortSide.East, lead + 12.0, width=width, parent=self)

	@readonly
	def BitWidth(self) -> Nullable[int]:
		"""
		Read-only property to access the number of bits of the input and the output (:attr:`_bitWidth`).

		:returns: The number of bits, or ``None`` for single-bit pins.
		"""
		return self._bitWidth

	@readonly
	def ActiveLow(self) -> bool:
		"""
		Read-only property to access, if the enable is active low (:attr:`_activeLow`).

		:returns: ``True``, if the enable has a bubble.
		"""
		return self._activeLow

	def _DrawBody(self, style: Style) -> list[Element2D[float]]:
		"""
		Return the buffer's body in a style.

		:param style: The drawing style.
		:returns:     The shapes of :meth:`Style.DrawGate <pyEDAA.Symbol.Style.Style.DrawGate>`.
		"""
		return style.DrawGate(self)

	def _Reach(self, style: Style, port: SymbolPort) -> float:
		"""
		Return the distance from a port to the buffer's outline in a style.

		:param style: The drawing style.
		:param port:  The buffer's port.
		:returns:     The distance of :meth:`Style.GateReach <pyEDAA.Symbol.Style.Style.GateReach>`.
		"""
		return style.GateReach(self, port)


@export
class Multiplexer(Symbol):
	"""
	An N:1 multiplexer: data inputs ``d0``, ``d1``, ... on the west side, select ``sel`` on the south side, output ``y``
	on the east side.

	The select is ``ceil(log2(inputs))`` bits wide.
	"""

	_MIRRORED:  ClassVar[bool] = False    #: If ``True``, the single data port is on the west side (demultiplexer).
	_PARAMETER: ClassVar[str] =  "inputs" #: Name of the constructor's parameter giving the number of data ports.

	_dataCount: int            #: Number of data inputs, or of data outputs of a demultiplexer.
	_bitWidth:  Nullable[int]  #: Number of bits of each data port, or ``None`` for single-bit pins.

	def __init__(self, inputs: int = 2, width: Nullable[int] = None) -> None:
		"""
		Initializes a multiplexer.

		:param inputs:      Optional, number of data inputs. Default: ``2``.
		:param width:       Optional, number of bits of each data port, or ``None`` for single-bit pins. Default:
		                    ``None``.
		:raises ValueError: If parameter 'inputs' is None.
		:raises TypeError:  If parameter 'inputs' is not of type :class:`int`.
		:raises ValueError: If parameter 'inputs' is less than 2.
		:raises TypeError:  If parameter 'width' is not of type :class:`int`.
		:raises ValueError: If parameter 'width' isn't positive.
		"""
		super().__init__()

		if inputs is None:
			raise ValueError(f"Parameter '{self._PARAMETER}' is None.")
		elif not isinstance(inputs, int) or isinstance(inputs, bool):
			ex = TypeError(f"Parameter '{self._PARAMETER}' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(inputs)}'.")
			raise ex
		elif inputs < 2:
			ex = ValueError(f"Parameter '{self._PARAMETER}' is less than 2.")
			ex.add_note(f"Got value '{inputs}'.")
			raise ex

		if width is not None:
			if not isinstance(width, int) or isinstance(width, bool):
				ex = TypeError("Parameter 'width' is not of type 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(width)}'.")
				raise ex
			elif width < 1:
				ex = ValueError("Parameter 'width' isn't positive.")
				ex.add_note(f"Got value '{width}'.")
				raise ex

		self._dataCount = inputs
		self._bitWidth =  width
		self._Build()

	def _Build(self) -> None:
		"""Compute box, body and ports: the data ports on the wide side, the single data port on the narrow side."""
		pitch =        self._PITCH
		lead =         self._LEAD
		count =        self._dataCount
		height =       (count + 3) * pitch
		self._width =  2 * lead + 30.0
		self._height = height + lead
		self._body =   BoundingBox2D(lead, 0.0, lead + 30.0, height)
		wide =         PortSide.East if self._MIRRORED else PortSide.West
		narrow =       PortSide.West if self._MIRRORED else PortSide.East
		direction =    PortDirection.Out if self._MIRRORED else PortDirection.In
		if self._MIRRORED:
			SymbolPort("a", PortDirection.In, narrow, height / 2, width=self._bitWidth, parent=self)

		prefix = "y" if self._MIRRORED else "d"
		for index in range(count):
			offset = height / 2 + (index - (count - 1) / 2) * pitch
			SymbolPort(f"{prefix}{index}", direction, wide, offset, width=self._bitWidth, label=str(index), parent=self)

		SymbolPort(
			"sel", PortDirection.In, PortSide.South, lead + 15.0,
			kind=PortKind.Select,
			width=None if self._dataCount == 2 else self.SelectWidth,
			parent=self
		)
		if not self._MIRRORED:
			SymbolPort("y", PortDirection.Out, narrow, height / 2, width=self._bitWidth, parent=self)

	@readonly
	def DataCount(self) -> int:
		"""
		Read-only property to access the number of data inputs (:attr:`_dataCount`).

		:returns: The number of data inputs, or of data outputs of a demultiplexer.
		"""
		return self._dataCount

	@readonly
	def BitWidth(self) -> Nullable[int]:
		"""
		Read-only property to access the number of bits of each data port (:attr:`_bitWidth`).

		:returns: The number of bits, or ``None`` for single-bit pins.
		"""
		return self._bitWidth

	@readonly
	def SelectWidth(self) -> int:
		"""
		Read-only property to return the number of bits of the select.

		:returns: ``ceil(log2(n))`` for ``n`` data ports; the select of two data ports is a single-bit pin.
		"""
		return max(1, ceil(log2(self._dataCount)))

	def _DrawBody(self, style: Style) -> list[Element2D[float]]:
		"""
		Return the multiplexer's body in a style.

		:param style: The drawing style.
		:returns:     The shapes of :meth:`Style.DrawMultiplexer <pyEDAA.Symbol.Style.Style.DrawMultiplexer>`.
		"""
		return style.DrawMultiplexer(self, self._MIRRORED)

	def _Reach(self, style: Style, port: SymbolPort) -> float:
		"""
		Return the distance from a port to the multiplexer's outline in a style.

		:param style: The drawing style.
		:param port:  The multiplexer's port.
		:returns:     The distance of :meth:`Style.MultiplexerReach <pyEDAA.Symbol.Style.Style.MultiplexerReach>`.
		"""
		return style.MultiplexerReach(self, port)


@export
class Demultiplexer(Multiplexer):
	"""
	A 1:N demultiplexer: data input ``a`` on the west side, select ``sel`` on the south side, outputs ``y0``, ``y1``,
	... on the east side.
	"""

	_MIRRORED:  ClassVar[bool] = True       #: The single data port is on the west side.
	_PARAMETER: ClassVar[str] =  "outputs"  #: Name of the constructor's parameter giving the number of data outputs.

	def __init__(self, outputs: int = 2, width: Nullable[int] = None) -> None:
		"""
		Initializes a demultiplexer.

		:param outputs:     Optional, number of data outputs. Default: ``2``.
		:param width:       Optional, number of bits of each data port, or ``None`` for single-bit pins. Default:
		                    ``None``.
		:raises ValueError: If parameter 'outputs' is None.
		:raises TypeError:  If parameter 'outputs' is not of type :class:`int`.
		:raises ValueError: If parameter 'outputs' is less than 2.
		:raises TypeError:  If parameter 'width' is not of type :class:`int`.
		:raises ValueError: If parameter 'width' isn't positive.
		"""
		super().__init__(outputs, width)
