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
Combinational symbols: logic gates, buffers, multiplexers, demultiplexers, decoders and encoders.

A gate's class names its logic function (:class:`AndGate`, :class:`NorGate`, ...), its parameters the number of
inputs, the inverted inputs and the number of bits. The shape comes from the drawing style: the distinctive shapes of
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

from pyEDAA.Symbol          import Activity, PortDirection, PortKind, Symbol, SymbolPort, BlockSymbol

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
	_bits:           Nullable[int]   #: Number of bits of each port, or ``None`` for single-bit pins.

	def __init__(
		self,
		inputs:         int = 2,
		bits:           Nullable[int] = None,
		*,
		invertedInputs: Nullable[Iterable[int]] = None
	) -> None:
		"""
		Initializes a logic gate.

		:param inputs:         Optional, number of inputs. Default: ``2``.
		:param bits:           Optional, number of bits of each port for a bitwise gate on buses, or ``None`` for
		                       single-bit pins. Default: ``None``.
		:param invertedInputs: Optional, indices of the inverted inputs. Default: ``None``, no input is inverted.
		:raises ValueError:    If parameter 'inputs' is None.
		:raises TypeError:     If parameter 'inputs' is not of type :class:`int`.
		:raises ValueError:    If parameter 'inputs' is less than the gate's smallest number of inputs.
		:raises TypeError:     If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:    If parameter 'bits' isn't positive.
		:raises TypeError:     If parameter 'invertedInputs' is not iterable.
		:raises TypeError:     If an element of parameter 'invertedInputs' is not of type :class:`int`.
		:raises ValueError:    If an element of parameter 'invertedInputs' is no input's index.
		"""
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

		if bits is not None:
			if not isinstance(bits, int) or isinstance(bits, bool):
				ex = TypeError("Parameter 'bits' is not of type 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(bits)}'.")
				raise ex
			elif bits < 1:
				ex = ValueError("Parameter 'bits' isn't positive.")
				ex.add_note(f"Got value '{bits}'.")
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

		pitch =  self._PITCH
		lead =   self._LEAD
		height = 24.0 if self._FUNCTION is LogicFunction.Buffer else max(30.0, (inputs + 1) * pitch)
		body =   22.0 if self._FUNCTION is LogicFunction.Buffer else max(30.0, height / 2 + 16)
		bubble = 2 * self._BUBBLE if self._INVERTED else 0.0
		super().__init__(2 * lead + body + bubble, height, BoundingBox2D(lead, 0.0, lead + body, height))

		self._invertedInputs = frozenset(inverted)
		self._bits =           bits

		for index in range(inputs):
			SymbolPort(
				f"i{index}" if inputs > 1 else "a",
				PortDirection.In,
				PortSide.West,
				height / 2 + (index - (inputs - 1) / 2) * pitch,
				inverted=index in inverted,
				bits=bits,
				parent=self
			)

		SymbolPort("y", PortDirection.Out, PortSide.East, height / 2, inverted=self._INVERTED, bits=bits, parent=self)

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
	def Bits(self) -> Nullable[int]:
		"""
		Read-only property to access the number of bits of each port (:attr:`_bits`).

		:returns: The number of bits, or ``None`` for single-bit pins.
		"""
		return self._bits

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

	def __init__(self, bits: Nullable[int] = None) -> None:
		"""
		Initializes a buffer.

		:param bits:        Optional, number of bits of the input and the output, or ``None`` for single-bit pins.
		                    Default: ``None``.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		"""
		super().__init__(1, bits)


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

	_bits:           Nullable[int]  #: Number of bits of the input and the output, or ``None`` for single-bit pins.
	_enableActivity: Activity       #: Level, at which the enable is active.

	def __init__(self, bits: Nullable[int] = None, *, enableActivity: Activity = Activity.HighActive) -> None:
		"""
		Initializes a tristate buffer.

		:param bits:           Optional, number of bits of the input and the output, or ``None`` for single-bit pins.
		                       Default: ``None``.
		:param enableActivity: Optional, level, at which the enable is active. Default: :attr:`Activity.HighActive`.
		:raises TypeError:     If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:    If parameter 'bits' isn't positive.
		:raises ValueError:    If parameter 'enableActivity' is None.
		:raises TypeError:     If parameter 'enableActivity' is not of type :class:`Activity`.
		"""
		if bits is not None:
			if not isinstance(bits, int) or isinstance(bits, bool):
				ex = TypeError("Parameter 'bits' is not of type 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(bits)}'.")
				raise ex
			elif bits < 1:
				ex = ValueError("Parameter 'bits' isn't positive.")
				ex.add_note(f"Got value '{bits}'.")
				raise ex

		if enableActivity is None:
			raise ValueError("Parameter 'enableActivity' is None.")
		elif not isinstance(enableActivity, Activity):
			ex = TypeError("Parameter 'enableActivity' is not of type 'Activity'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(enableActivity)}'.")
			raise ex

		lead = self._LEAD
		super().__init__(2 * lead + 22.0, lead + 24.0, BoundingBox2D(lead, lead, lead + 22.0, lead + 24.0))

		self._bits =           bits
		self._enableActivity = enableActivity

		SymbolPort("a", PortDirection.In, PortSide.West, lead + 12.0, bits=bits, parent=self)
		SymbolPort(
			"en", PortDirection.In, PortSide.North, lead + 11.0,
			kind=PortKind.Enable,
			inverted=enableActivity is Activity.LowActive,
			parent=self
		)
		SymbolPort("y", PortDirection.Out, PortSide.East, lead + 12.0, bits=bits, parent=self)

	@readonly
	def Bits(self) -> Nullable[int]:
		"""
		Read-only property to access the number of bits of the input and the output (:attr:`_bits`).

		:returns: The number of bits, or ``None`` for single-bit pins.
		"""
		return self._bits

	@readonly
	def EnableActivity(self) -> Activity:
		"""
		Read-only property to access the level, at which the enable is active (:attr:`_enableActivity`).

		:returns: The level; a low-active enable has a bubble.
		"""
		return self._enableActivity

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
class BidirectionalBuffer(Symbol):
	"""
	A bidirectional buffer: input ``a`` and output ``y`` on the west side, the bidirectional port ``io`` on the east
	side, and the output enable ``en`` on the north side.

	A bidirectional buffer drives an I/O pad, for example. The driver from ``a`` to ``io`` is enabled by ``en``; the
	receiver from ``io`` to ``y`` is always on. Port ``io`` is of direction
	:attr:`PortDirection.InOut <pyEDAA.Symbol.PortDirection.InOut>`.
	"""

	_bits:           Nullable[int]  #: Number of bits of all data ports, or ``None`` for single-bit pins.
	_enableActivity: Activity       #: Level, at which the enable is active.

	def __init__(self, bits: Nullable[int] = None, *, enableActivity: Activity = Activity.HighActive) -> None:
		"""
		Initializes a bidirectional buffer.

		:param bits:           Optional, number of bits of the ports ``a``, ``y`` and ``io``, or ``None`` for single-bit
		                       pins. Default: ``None``.
		:param enableActivity: Optional, level, at which the enable is active. Default: :attr:`Activity.HighActive`.
		:raises TypeError:     If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:    If parameter 'bits' isn't positive.
		:raises ValueError:    If parameter 'enableActivity' is None.
		:raises TypeError:     If parameter 'enableActivity' is not of type :class:`Activity`.
		"""
		if bits is not None:
			if not isinstance(bits, int) or isinstance(bits, bool):
				ex = TypeError("Parameter 'bits' is not of type 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(bits)}'.")
				raise ex
			elif bits < 1:
				ex = ValueError("Parameter 'bits' isn't positive.")
				ex.add_note(f"Got value '{bits}'.")
				raise ex

		if enableActivity is None:
			raise ValueError("Parameter 'enableActivity' is None.")
		elif not isinstance(enableActivity, Activity):
			ex = TypeError("Parameter 'enableActivity' is not of type 'Activity'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(enableActivity)}'.")
			raise ex

		lead = self._LEAD
		super().__init__(2 * lead + 22.0, lead + 48.0, BoundingBox2D(lead, lead, lead + 22.0, lead + 48.0))

		self._bits =           bits
		self._enableActivity = enableActivity

		SymbolPort("a", PortDirection.In, PortSide.West, lead + 12.0, bits=bits, parent=self)
		SymbolPort("y", PortDirection.Out, PortSide.West, lead + 36.0, bits=bits, parent=self)
		SymbolPort(
			"en", PortDirection.In, PortSide.North, lead + 11.0,
			kind=PortKind.Enable,
			inverted=enableActivity is Activity.LowActive,
			parent=self
		)
		SymbolPort("io", PortDirection.InOut, PortSide.East, lead + 24.0, bits=bits, parent=self)

	@readonly
	def Bits(self) -> Nullable[int]:
		"""
		Read-only property to access the number of bits of the ports ``a``, ``y`` and ``io`` (:attr:`_bits`).

		:returns: The number of bits, or ``None`` for single-bit pins.
		"""
		return self._bits

	@readonly
	def EnableActivity(self) -> Activity:
		"""
		Read-only property to access the level, at which the enable is active (:attr:`_enableActivity`).

		:returns: The level; a low-active enable has a bubble.
		"""
		return self._enableActivity

	def _DrawBody(self, style: Style) -> list[Element2D[float]]:
		"""
		Return the buffer's body in a style.

		:param style: The drawing style.
		:returns:     The shapes of :meth:`Style.DrawBidirectionalBuffer
		              <pyEDAA.Symbol.Style.Style.DrawBidirectionalBuffer>`.
		"""
		return style.DrawBidirectionalBuffer(self)

	def _Reach(self, style: Style, port: SymbolPort) -> float:
		"""
		Return the distance from a port to the buffer's outline in a style.

		:param style: The drawing style.
		:param port:  The buffer's port.
		:returns:     The distance of :meth:`Style.BidirectionalBufferReach
		              <pyEDAA.Symbol.Style.Style.BidirectionalBufferReach>`.
		"""
		return style.BidirectionalBufferReach(self, port)


@export
@abstractclass
class MultiplexerBase(Symbol):
	"""
	Abstract base-class of multiplexers and demultiplexers: the data ports on the wide side, the single data port on the
	narrow side, and the select ``sel`` on the south side.

	The select is ``ceil(log2(n))`` bits wide for ``n`` data ports. A derived class names its constructor's parameter
	giving the number of data ports in :attr:`_COUNT_PARAMETER`, and adds the ports in its order.
	"""

	_COUNT_PARAMETER: ClassVar[str]  #: Name of the constructor's parameter giving the number of data ports.

	_dataCount: int            #: Number of data ports on the wide side.
	_bits:      Nullable[int]  #: Number of bits of each data port, or ``None`` for single-bit pins.

	def __init__(self, count: int, bits: Nullable[int]) -> None:
		"""
		Initializes a multiplexer or demultiplexer: the box and the body for its number of data ports.

		The messages of the checks name the derived class' parameter (:attr:`_COUNT_PARAMETER`).

		:param count:       Number of data ports on the wide side.
		:param bits:        Number of bits of each data port, or ``None`` for single-bit pins.
		:raises ValueError: If parameter 'count' is None.
		:raises TypeError:  If parameter 'count' is not of type :class:`int`.
		:raises ValueError: If parameter 'count' is less than 2.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		"""
		if count is None:
			raise ValueError(f"Parameter '{self._COUNT_PARAMETER}' is None.")
		elif not isinstance(count, int) or isinstance(count, bool):
			ex = TypeError(f"Parameter '{self._COUNT_PARAMETER}' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(count)}'.")
			raise ex
		elif count < 2:
			ex = ValueError(f"Parameter '{self._COUNT_PARAMETER}' is less than 2.")
			ex.add_note(f"Got value '{count}'.")
			raise ex

		if bits is not None:
			if not isinstance(bits, int) or isinstance(bits, bool):
				ex = TypeError("Parameter 'bits' is not of type 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(bits)}'.")
				raise ex
			elif bits < 1:
				ex = ValueError("Parameter 'bits' isn't positive.")
				ex.add_note(f"Got value '{bits}'.")
				raise ex

		lead =   self._LEAD
		height = (count + 3) * self._PITCH
		super().__init__(2 * lead + 30.0, height + lead, BoundingBox2D(lead, 0.0, lead + 30.0, height))

		self._dataCount = count
		self._bits =      bits

	@readonly
	def DataCount(self) -> int:
		"""
		Read-only property to access the number of data ports on the wide side (:attr:`_dataCount`).

		:returns: The number of data inputs of a multiplexer, or of data outputs of a demultiplexer.
		"""
		return self._dataCount

	@readonly
	def Bits(self) -> Nullable[int]:
		"""
		Read-only property to access the number of bits of each data port (:attr:`_bits`).

		:returns: The number of bits, or ``None`` for single-bit pins.
		"""
		return self._bits

	@readonly
	def SelectBits(self) -> int:
		"""
		Read-only property to return the number of bits of the select.

		:returns: ``ceil(log2(n))`` for ``n`` data ports; the select of two data ports is a single-bit pin.
		"""
		return max(1, ceil(log2(self._dataCount)))

	def _AddDataPorts(self, prefix: str, direction: PortDirection, side: PortSide) -> None:
		"""
		Add the data ports of the wide side, labeled by their index.

		:param prefix:    Prefix of the ports' names, followed by the index.
		:param direction: Direction of the data ports.
		:param side:      The wide side.
		"""
		count =  self._dataCount
		middle = self._body._maxY / 2
		for index in range(count):
			offset = middle + (index - (count - 1) / 2) * self._PITCH
			SymbolPort(f"{prefix}{index}", direction, side, offset, bits=self._bits, label=str(index), parent=self)

	def _AddSelect(self) -> None:
		"""Add the select ``sel`` on the south side."""
		SymbolPort(
			"sel", PortDirection.In, PortSide.South, self._LEAD + 15.0,
			kind=PortKind.Select,
			bits=None if self._dataCount == 2 else self.SelectBits,
			parent=self
		)

	def _Reach(self, style: Style, port: SymbolPort) -> float:
		"""
		Return the distance from a port to the outline in a style.

		:param style: The drawing style.
		:param port:  The port.
		:returns:     The distance of :meth:`Style.MultiplexerReach <pyEDAA.Symbol.Style.Style.MultiplexerReach>`.
		"""
		return style.MultiplexerReach(self, port)


@export
class Multiplexer(MultiplexerBase):
	"""
	An N:1 multiplexer: data inputs ``d0``, ``d1``, ... on the west side, select ``sel`` on the south side, output ``y``
	on the east side.
	"""

	_COUNT_PARAMETER: ClassVar[str] = "inputs"  #: The number of data inputs is parameter ``inputs``.

	def __init__(self, inputs: int = 2, bits: Nullable[int] = None) -> None:
		"""
		Initializes a multiplexer.

		:param inputs:      Optional, number of data inputs. Default: ``2``.
		:param bits:        Optional, number of bits of each data port, or ``None`` for single-bit pins. Default:
		                    ``None``.
		:raises ValueError: If parameter 'inputs' is None.
		:raises TypeError:  If parameter 'inputs' is not of type :class:`int`.
		:raises ValueError: If parameter 'inputs' is less than 2.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		"""
		super().__init__(inputs, bits)

		self._AddDataPorts("d", PortDirection.In, PortSide.West)
		self._AddSelect()
		SymbolPort("y", PortDirection.Out, PortSide.East, self._body._maxY / 2, bits=bits, parent=self)

	def _DrawBody(self, style: Style) -> list[Element2D[float]]:
		"""
		Return the multiplexer's body in a style.

		:param style: The drawing style.
		:returns:     The shapes of :meth:`Style.DrawMultiplexer <pyEDAA.Symbol.Style.Style.DrawMultiplexer>`.
		"""
		return style.DrawMultiplexer(self)


@export
class Demultiplexer(MultiplexerBase):
	"""
	A 1:N demultiplexer: data input ``a`` on the west side, select ``sel`` on the south side, outputs ``y0``, ``y1``,
	... on the east side.
	"""

	_COUNT_PARAMETER: ClassVar[str] = "outputs"  #: The number of data outputs is parameter ``outputs``.

	def __init__(self, outputs: int = 2, bits: Nullable[int] = None) -> None:
		"""
		Initializes a demultiplexer.

		:param outputs:     Optional, number of data outputs. Default: ``2``.
		:param bits:        Optional, number of bits of each data port, or ``None`` for single-bit pins. Default:
		                    ``None``.
		:raises ValueError: If parameter 'outputs' is None.
		:raises TypeError:  If parameter 'outputs' is not of type :class:`int`.
		:raises ValueError: If parameter 'outputs' is less than 2.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		"""
		super().__init__(outputs, bits)

		SymbolPort("a", PortDirection.In, PortSide.West, self._body._maxY / 2, bits=bits, parent=self)
		self._AddDataPorts("y", PortDirection.Out, PortSide.East)
		self._AddSelect()

	def _DrawBody(self, style: Style) -> list[Element2D[float]]:
		"""
		Return the demultiplexer's body in a style.

		:param style: The drawing style.
		:returns:     The shapes of :meth:`Style.DrawDemultiplexer <pyEDAA.Symbol.Style.Style.DrawDemultiplexer>`.
		"""
		return style.DrawDemultiplexer(self)


@export
class Decoder(BlockSymbol):
	"""
	A binary decoder: input ``a`` of ``n`` bits, optional enable ``en``, outputs ``y0`` ... ``y(2^n - 1)``.

	Output ``y<k>`` is active, if ``a`` equals ``k`` (and the decoder is enabled).
	"""

	_QUALIFIER: ClassVar[str] =  "DEC"   #: Qualifying symbol of a decoder.
	_HEADER:    ClassVar[bool] = True    #: The qualifier is written in a row at the top.

	_inputBits:      int       #: Number of bits of the input.
	_enable:         bool      #: If ``True``, the decoder has an enable input.
	_enableActivity: Activity  #: Level, at which the enable is active.

	def __init__(
		self,
		bits:           int,
		*,
		enable:         bool = False,
		enableActivity: Activity = Activity.HighActive
	) -> None:
		"""
		Initializes a binary decoder.

		:param bits:           Number of bits of the input.
		:param enable:         Optional, if ``True``, the decoder has an enable input. Default: ``False``.
		:param enableActivity: Optional, level, at which the enable is active. Default: :attr:`Activity.HighActive`.
		:raises ValueError:    If parameter 'bits' is None.
		:raises TypeError:     If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:    If parameter 'bits' is out of range 1..8.
		:raises TypeError:     If parameter 'enable' is not of type :class:`bool`.
		:raises ValueError:    If parameter 'enableActivity' is None.
		:raises TypeError:     If parameter 'enableActivity' is not of type :class:`Activity`.
		"""
		if bits is None:
			raise ValueError("Parameter 'bits' is None.")
		elif not isinstance(bits, int) or isinstance(bits, bool):
			ex = TypeError("Parameter 'bits' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(bits)}'.")
			raise ex
		elif not 1 <= bits <= 8:
			ex = ValueError("Parameter 'bits' is out of range 1..8.")
			ex.add_note(f"Got value '{bits}'.")
			raise ex

		if not isinstance(enable, bool):
			ex = TypeError("Parameter 'enable' is not of type 'bool'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(enable)}'.")
			raise ex

		if enableActivity is None:
			raise ValueError("Parameter 'enableActivity' is None.")
		elif not isinstance(enableActivity, Activity):
			ex = TypeError("Parameter 'enableActivity' is not of type 'Activity'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(enableActivity)}'.")
			raise ex

		outputs = 2 ** bits
		west =    2 if enable else 1
		super().__init__(west, outputs, 0, 0, 30.0)

		self._inputBits =      bits
		self._enable =         enable
		self._enableActivity = enableActivity

		offset = self._Offset(PortSide.West, 0, west)
		SymbolPort("a", PortDirection.In, PortSide.West, offset, bits=None if bits == 1 else bits, parent=self)
		if enable:
			SymbolPort(
				"en", PortDirection.In, PortSide.West, self._Offset(PortSide.West, 1, west),
				kind=PortKind.Enable,
				inverted=enableActivity is Activity.LowActive,
				label="EN",
				parent=self
			)

		for index in range(outputs):
			offset = self._Offset(PortSide.East, index, outputs)
			SymbolPort(f"y{index}", PortDirection.Out, PortSide.East, offset, label=str(index), parent=self)

	@readonly
	def InputBits(self) -> int:
		"""
		Read-only property to access the number of bits of the input (:attr:`_inputBits`).

		:returns: The number of bits; the decoder has ``2 ** bits`` outputs.
		"""
		return self._inputBits

	@readonly
	def HasEnable(self) -> bool:
		"""
		Read-only property to access, if the decoder has an enable input (:attr:`_enable`).

		:returns: ``True``, if port ``en`` exists.
		"""
		return self._enable

	@readonly
	def EnableActivity(self) -> Activity:
		"""
		Read-only property to access the level, at which the enable is active (:attr:`_enableActivity`).

		:returns: The level; a low-active enable has a bubble.
		"""
		return self._enableActivity


@export
class Encoder(BlockSymbol):
	"""
	A priority encoder: inputs ``i0`` ... ``i(n - 1)``, output ``y`` of ``ceil(log2(n))`` bits, and output ``valid``.

	Output ``y`` is the index of the highest active input; ``valid`` is active, if any input is active.
	"""

	_QUALIFIER: ClassVar[str] =  "ENC"   #: Qualifying symbol of an encoder.
	_HEADER:    ClassVar[bool] = True    #: The qualifier is written in a row at the top.

	def __init__(self, inputs: int) -> None:
		"""
		Initializes a priority encoder.

		:param inputs:      Number of inputs.
		:raises ValueError: If parameter 'inputs' is None.
		:raises TypeError:  If parameter 'inputs' is not of type :class:`int`.
		:raises ValueError: If parameter 'inputs' is less than 2.
		"""
		if inputs is None:
			raise ValueError("Parameter 'inputs' is None.")
		elif not isinstance(inputs, int) or isinstance(inputs, bool):
			ex = TypeError("Parameter 'inputs' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(inputs)}'.")
			raise ex
		elif inputs < 2:
			ex = ValueError("Parameter 'inputs' is less than 2.")
			ex.add_note(f"Got value '{inputs}'.")
			raise ex

		super().__init__(inputs, 2, 0, 0, 30.0)

		for index in range(inputs):
			offset = self._Offset(PortSide.West, index, inputs)
			SymbolPort(f"i{index}", PortDirection.In, PortSide.West, offset, label=str(index), parent=self)

		offset = self._Offset(PortSide.East, 0, 2)
		bits =   None if inputs == 2 else self.OutputBits
		SymbolPort("y", PortDirection.Out, PortSide.East, offset, bits=bits, parent=self)
		offset = self._Offset(PortSide.East, 1, 2)
		SymbolPort("valid", PortDirection.Out, PortSide.East, offset, kind=PortKind.Valid, label="V", parent=self)

	@readonly
	def OutputBits(self) -> int:
		"""
		Read-only property to return the number of bits of output ``y``.

		:returns: ``ceil(log2(n))`` for ``n`` inputs (:attr:`InputCount <pyEDAA.Symbol.Symbol.InputCount>`); the output
		          of two inputs is a single-bit pin.
		"""
		return max(1, ceil(log2(len(self._inputPorts))))
