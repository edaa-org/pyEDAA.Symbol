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
Sequential (clocked) symbols: flip-flops, latches and registers.

The clock input has a dynamic input indicator (a wedge), and a bubble, if the element is triggered by the falling
edge. Resets are on the south side, presets on the north side; both are asynchronous or synchronous, and active high or
active low.
"""
from __future__             import annotations

from enum                   import Enum
from typing                 import ClassVar, Optional as Nullable

from pyTooling.Common       import getFullyQualifiedName
from pyTooling.Decorators   import export, readonly
from pyTooling.MetaClasses  import abstractclass
from pyTooling.Graph.Layout import PortSide

from pyEDAA.Symbol          import PortDirection, PortKind, SymbolPort, BlockSymbol


@export
class ClockEdge(Enum):
	"""Edge of the clock, at which a clocked element takes its inputs."""

	Rising =  0  #: The rising edge.
	Falling = 1  #: The falling edge: the clock input has a bubble.


@export
class ResetKind(Enum):
	"""Timing of a reset or preset input."""

	Asynchronous = 0  #: The input acts at once (label ``R`` or ``S``).
	Synchronous =  1  #: The input acts at the clock's edge (label ``SR`` or ``SS``).


# A class with a property named like a class - ``ClockEdge`` - can't name that class in the annotation of a field: the
# class body's namespace, where annotations are evaluated, binds the name to the property.
_ClockEdge = ClockEdge


@export
@abstractclass
class ClockedBlock(BlockSymbol):
	"""
	Abstract base-class of clocked block symbols: a bit width, a clock edge, an optional enable and an optional reset.
	"""

	_bitWidth:  int                  #: Number of bits of the data ports.
	_clockEdge: _ClockEdge           #: Edge of the clock.
	_enable:    bool                 #: If ``True``, the element has a clock enable.
	_reset:     Nullable[ResetKind]  #: Kind of the reset input, or ``None`` without reset.
	_activeLow: bool                 #: If ``True``, the reset and preset inputs are active low.

	def __init__(
		self,
		width:     int,
		clockEdge: ClockEdge,
		enable:    bool,
		reset:     Nullable[ResetKind],
		activeLow: bool
	) -> None:
		"""
		Initializes a clocked block symbol.

		:param width:       Number of bits of the data ports.
		:param clockEdge:   Edge of the clock.
		:param enable:      If ``True``, the element has a clock enable.
		:param reset:       Kind of the reset input, or ``None`` without reset.
		:param activeLow:   If ``True``, the reset and preset inputs are active low.
		:raises ValueError: If parameter 'width' is None.
		:raises TypeError:  If parameter 'width' is not of type :class:`int`.
		:raises ValueError: If parameter 'width' isn't positive.
		:raises ValueError: If parameter 'clockEdge' is None.
		:raises TypeError:  If parameter 'clockEdge' is not of type :class:`ClockEdge`.
		:raises TypeError:  If parameter 'enable' is not of type :class:`bool`.
		:raises TypeError:  If parameter 'reset' is not of type :class:`ResetKind`.
		:raises TypeError:  If parameter 'activeLow' is not of type :class:`bool`.
		"""
		super().__init__()

		if width is None:
			raise ValueError("Parameter 'width' is None.")
		elif not isinstance(width, int) or isinstance(width, bool):
			ex = TypeError("Parameter 'width' is not of type 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(width)}'.")
			raise ex
		elif width < 1:
			ex = ValueError("Parameter 'width' isn't positive.")
			ex.add_note(f"Got value '{width}'.")
			raise ex

		if clockEdge is None:
			raise ValueError("Parameter 'clockEdge' is None.")
		elif not isinstance(clockEdge, ClockEdge):
			ex = TypeError("Parameter 'clockEdge' is not of type 'ClockEdge'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(clockEdge)}'.")
			raise ex

		if not isinstance(enable, bool):
			ex = TypeError("Parameter 'enable' is not of type 'bool'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(enable)}'.")
			raise ex

		if reset is not None and not isinstance(reset, ResetKind):
			ex = TypeError("Parameter 'reset' is not of type 'ResetKind'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(reset)}'.")
			raise ex

		if not isinstance(activeLow, bool):
			ex = TypeError("Parameter 'activeLow' is not of type 'bool'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(activeLow)}'.")
			raise ex

		self._bitWidth =  width
		self._clockEdge = clockEdge
		self._enable =    enable
		self._reset =     reset
		self._activeLow = activeLow

	@readonly
	def BitWidth(self) -> int:
		"""
		Read-only property to access the number of bits of the data ports (:attr:`_bitWidth`).

		:returns: The bit width.
		"""
		return self._bitWidth

	@readonly
	def ClockEdge(self) -> _ClockEdge:
		"""
		Read-only property to access the edge of the clock (:attr:`_clockEdge`).

		:returns: The clock edge.
		"""
		return self._clockEdge

	@readonly
	def HasEnable(self) -> bool:
		"""
		Read-only property to access, if the element has a clock enable (:attr:`_enable`).

		:returns: ``True``, if port ``en`` exists.
		"""
		return self._enable

	@readonly
	def Reset(self) -> Nullable[ResetKind]:
		"""
		Read-only property to access the kind of the reset input (:attr:`_reset`).

		:returns: The kind, or ``None``, if the element has no reset.
		"""
		return self._reset

	@readonly
	def ActiveLow(self) -> bool:
		"""
		Read-only property to access, if the reset and preset inputs are active low (:attr:`_activeLow`).

		:returns: ``True``, if reset and preset have a bubble.
		"""
		return self._activeLow

	def _AddReset(self, offset: float) -> None:
		"""
		Add the reset input ``rst`` on the south side, if the element has a reset.

		:param offset: The reset's offset.
		"""
		if self._reset is not None:
			SymbolPort(
				"rst", PortDirection.In, PortSide.South, offset,
				kind=PortKind.Reset,
				inverted=self._activeLow,
				label="R" if self._reset is ResetKind.Asynchronous else "SR",
				parent=self
			)


@export
@abstractclass
class FlipFlop(ClockedBlock):
	"""
	Abstract base-class of flip-flops: data inputs, optional enable ``en`` and clock ``clk`` on the west side, output
	``q`` and optional inverted output ``qn`` on the east side, preset ``set`` on the north side and reset ``rst`` on
	the south side.

	A derived class names its data inputs in :attr:`_DATA_INPUTS`. Each data input and output is :attr:`BitWidth` bits
	wide.
	"""

	_QUALIFIER = ""

	_DATA_INPUTS: ClassVar[tuple[str, ...]]          #: Names of the data inputs; the labels are their upper case.
	_CLOCK:       ClassVar[str] =      "clk"         #: Name of the clock input.
	_CLOCK_KIND:  ClassVar[PortKind] = PortKind.Clock  #: Kind of the clock input.
	_BODY_WIDTH:  ClassVar[float] =    36.0          #: Smallest width of the body.

	_preset:         Nullable[ResetKind]  #: Kind of the preset input, or ``None`` without preset.
	_invertedOutput: bool                 #: If ``True``, the flip-flop has the inverted output ``qn``.

	def __init__(
		self,
		width:          int = 1,
		*,
		clockEdge:      ClockEdge = ClockEdge.Rising,
		enable:         bool = False,
		reset:          Nullable[ResetKind] = None,
		preset:         Nullable[ResetKind] = None,
		activeLow:      bool = False,
		invertedOutput: bool = False
	) -> None:
		"""
		Initializes a flip-flop.

		:param width:          Optional, number of bits of the data inputs and outputs. Default: ``1``.
		:param clockEdge:      Optional, edge of the clock. Default: :attr:`ClockEdge.Rising`.
		:param enable:         Optional, if ``True``, the flip-flop has a clock enable. Default: ``False``.
		:param reset:          Optional, kind of the reset input. Default: ``None``, no reset.
		:param preset:         Optional, kind of the preset input. Default: ``None``, no preset.
		:param activeLow:      Optional, if ``True``, reset and preset are active low. Default: ``False``.
		:param invertedOutput: Optional, if ``True``, the flip-flop has the inverted output ``qn``. Default: ``False``.
		:raises ValueError:    If parameter 'width' is None.
		:raises TypeError:     If parameter 'width' is not of type :class:`int`.
		:raises ValueError:    If parameter 'width' isn't positive.
		:raises ValueError:    If parameter 'clockEdge' is None.
		:raises TypeError:     If parameter 'clockEdge' is not of type :class:`ClockEdge`.
		:raises TypeError:     If parameter 'enable' is not of type :class:`bool`.
		:raises TypeError:     If parameter 'reset' is not of type :class:`ResetKind`.
		:raises TypeError:     If parameter 'preset' is not of type :class:`ResetKind`.
		:raises TypeError:     If parameter 'activeLow' is not of type :class:`bool`.
		:raises TypeError:     If parameter 'invertedOutput' is not of type :class:`bool`.
		"""
		super().__init__(width, clockEdge, enable, reset, activeLow)

		if preset is not None and not isinstance(preset, ResetKind):
			ex = TypeError("Parameter 'preset' is not of type 'ResetKind'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(preset)}'.")
			raise ex

		if not isinstance(invertedOutput, bool):
			ex = TypeError("Parameter 'invertedOutput' is not of type 'bool'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(invertedOutput)}'.")
			raise ex

		self._preset =         preset
		self._invertedOutput = invertedOutput

		west = len(self._DATA_INPUTS) + (2 if enable else 1)
		east = 2 if invertedOutput else 1
		self._Arrange(west, east, 1 if preset is not None else 0, 1 if reset is not None else 0, self._BODY_WIDTH)

		for index, name in enumerate(self._DATA_INPUTS):
			offset = self._Offset(PortSide.West, index, west)
			SymbolPort(name, PortDirection.In, PortSide.West, offset, width=width, label=name.upper(), parent=self)

		if enable:
			offset = self._Offset(PortSide.West, west - 2, west)
			SymbolPort("en", PortDirection.In, PortSide.West, offset, kind=PortKind.Enable, label="EN", parent=self)

		offset = self._Offset(PortSide.West, west - 1, west)
		SymbolPort(
			self._CLOCK, PortDirection.In, PortSide.West, offset,
			kind=self._CLOCK_KIND,
			inverted=clockEdge is ClockEdge.Falling,
			label="G" if self._CLOCK_KIND is PortKind.Enable else None,
			parent=self
		)

		offset = self._Offset(PortSide.East, 0, east)
		SymbolPort("q", PortDirection.Out, PortSide.East, offset, width=width, label="Q", parent=self)
		if invertedOutput:
			offset = self._Offset(PortSide.East, 1, east)
			SymbolPort("qn", PortDirection.Out, PortSide.East, offset, inverted=True, width=width, label="Q", parent=self)

		if preset is not None:
			SymbolPort(
				"set", PortDirection.In, PortSide.North, self._Offset(PortSide.North, 0, 1),
				kind=PortKind.Set,
				inverted=activeLow,
				label="S" if preset is ResetKind.Asynchronous else "SS",
				parent=self
			)

		self._AddReset(self._Offset(PortSide.South, 0, 1))

	@readonly
	def Preset(self) -> Nullable[ResetKind]:
		"""
		Read-only property to access the kind of the preset input (:attr:`_preset`).

		:returns: The kind, or ``None``, if the flip-flop has no preset.
		"""
		return self._preset

	@readonly
	def HasInvertedOutput(self) -> bool:
		"""
		Read-only property to access, if the flip-flop has the inverted output ``qn`` (:attr:`_invertedOutput`).

		:returns: ``True``, if port ``qn`` exists.
		"""
		return self._invertedOutput


@export
class DFlipFlop(FlipFlop):
	"""A D flip-flop: data input ``d``."""

	_DATA_INPUTS = ("d", )


@export
class TFlipFlop(FlipFlop):
	"""A T flip-flop: toggle input ``t``."""

	_DATA_INPUTS = ("t", )


@export
class JKFlipFlop(FlipFlop):
	"""A JK flip-flop: inputs ``j`` and ``k``."""

	_DATA_INPUTS = ("j", "k")


@export
class Register(DFlipFlop):
	"""A register: a D flip-flop of several bits, by default eight."""

	def __init__(
		self,
		width:          int = 8,
		*,
		clockEdge:      ClockEdge = ClockEdge.Rising,
		enable:         bool = False,
		reset:          Nullable[ResetKind] = None,
		preset:         Nullable[ResetKind] = None,
		activeLow:      bool = False,
		invertedOutput: bool = False
	) -> None:
		"""
		Initializes a register.

		:param width:          Optional, number of bits. Default: ``8``.
		:param clockEdge:      Optional, edge of the clock. Default: :attr:`ClockEdge.Rising`.
		:param enable:         Optional, if ``True``, the register has a clock enable. Default: ``False``.
		:param reset:          Optional, kind of the reset input. Default: ``None``, no reset.
		:param preset:         Optional, kind of the preset input. Default: ``None``, no preset.
		:param activeLow:      Optional, if ``True``, reset and preset are active low. Default: ``False``.
		:param invertedOutput: Optional, if ``True``, the register has the inverted output ``qn``. Default: ``False``.
		:raises ValueError:    If parameter 'width' is None.
		:raises TypeError:     If parameter 'width' is not of type :class:`int`.
		:raises ValueError:    If parameter 'width' isn't positive.
		:raises ValueError:    If parameter 'clockEdge' is None.
		:raises TypeError:     If parameter 'clockEdge' is not of type :class:`ClockEdge`.
		:raises TypeError:     If parameter 'enable' is not of type :class:`bool`.
		:raises TypeError:     If parameter 'reset' is not of type :class:`ResetKind`.
		:raises TypeError:     If parameter 'preset' is not of type :class:`ResetKind`.
		:raises TypeError:     If parameter 'activeLow' is not of type :class:`bool`.
		:raises TypeError:     If parameter 'invertedOutput' is not of type :class:`bool`.
		"""
		super().__init__(
			width,
			clockEdge=clockEdge,
			enable=enable,
			reset=reset,
			preset=preset,
			activeLow=activeLow,
			invertedOutput=invertedOutput
		)


@export
class Latch(FlipFlop):
	"""
	A D latch: data input ``d`` and gate ``g`` (an enable without wedge) on the west side, output ``q`` on the east side.

	The latch is transparent while the gate is active.
	"""

	_DATA_INPUTS = ("d", )
	_CLOCK =       "g"
	_CLOCK_KIND =  PortKind.Enable

	def __init__(
		self,
		width:          int = 1,
		*,
		gateActiveLow:  bool = False,
		reset:          Nullable[ResetKind] = None,
		preset:         Nullable[ResetKind] = None,
		activeLow:      bool = False,
		invertedOutput: bool = False
	) -> None:
		"""
		Initializes a D latch.

		:param width:          Optional, number of bits of the data input and output. Default: ``1``.
		:param gateActiveLow:  Optional, if ``True``, the latch is transparent while the gate is low. Default: ``False``.
		:param reset:          Optional, kind of the reset input. Default: ``None``, no reset.
		:param preset:         Optional, kind of the preset input. Default: ``None``, no preset.
		:param activeLow:      Optional, if ``True``, reset and preset are active low. Default: ``False``.
		:param invertedOutput: Optional, if ``True``, the latch has the inverted output ``qn``. Default: ``False``.
		:raises ValueError:    If parameter 'width' is None.
		:raises TypeError:     If parameter 'width' is not of type :class:`int`.
		:raises ValueError:    If parameter 'width' isn't positive.
		:raises TypeError:     If parameter 'gateActiveLow' is not of type :class:`bool`.
		:raises TypeError:     If parameter 'reset' is not of type :class:`ResetKind`.
		:raises TypeError:     If parameter 'preset' is not of type :class:`ResetKind`.
		:raises TypeError:     If parameter 'activeLow' is not of type :class:`bool`.
		:raises TypeError:     If parameter 'invertedOutput' is not of type :class:`bool`.
		"""
		super().__init__(
			width,
			clockEdge=ClockEdge.Falling if gateActiveLow is True else ClockEdge.Rising,
			reset=reset,
			preset=preset,
			activeLow=activeLow,
			invertedOutput=invertedOutput
		)

		if not isinstance(gateActiveLow, bool):
			ex = TypeError("Parameter 'gateActiveLow' is not of type 'bool'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(gateActiveLow)}'.")
			raise ex
