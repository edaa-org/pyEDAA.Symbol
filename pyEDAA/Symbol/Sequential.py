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
Sequential (clocked) symbols: flip-flops, latches, registers, counters and shift registers.

Flip-flops and latches are storage elements: a flip-flop is triggered by the clock's edge, a latch by the clock's level.
An edge-triggered clock input has a dynamic input indicator (a wedge), and a bubble, if the element is triggered by the
falling edge. Resets are on the south side, presets on the north side; both are asynchronous or synchronous. The
activity of each control input, high-active or low-active, is a parameter of its own.
"""
from __future__             import annotations

from enum                   import Enum
from typing                 import ClassVar, Optional as Nullable

from pyTooling.Common       import getFullyQualifiedName
from pyTooling.Decorators   import export, readonly
from pyTooling.MetaClasses  import ExtendedType, abstractclass, abstractmethod
from pyTooling.Graph.Layout import PortSide

from pyEDAA.Symbol          import Activity, PortDirection, PortKind, SymbolPort, BlockSymbol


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


@export
class CountDirection(Enum):
	"""Direction of a counter."""

	Up =     0  #: The counter increments.
	Down =   1  #: The counter decrements.
	UpDown = 2  #: Input ``updown`` selects the direction.


@export
class ShiftDirection(Enum):
	"""Direction of a shift register."""

	Left =  0  #: The serial input enters at the least significant bit.
	Right = 1  #: The serial input enters at the most significant bit.


# A class with a property named like a class - ``ClockEdge`` - can't name that class in the annotation of a field: the
# class body's namespace, where annotations are evaluated, binds the name to the property.
_ClockEdge = ClockEdge


@export
@abstractclass
class ClockedBlock(BlockSymbol):
	"""
	Abstract base-class of clocked block symbols, triggered by a clock's edge or level: bits and an optional reset.

	The reset ``rst`` is the only port on the south side (:meth:`_AddReset`).
	"""

	_bits:          Nullable[int]        #: Number of bits of the data ports, or ``None`` for single-bit pins.
	_reset:         Nullable[ResetKind]  #: Kind of the reset input, or ``None`` without reset.
	_resetActivity: Activity             #: Level, at which the reset input is active.

	def __init__(
		self,
		bits:          Nullable[int],
		reset:         Nullable[ResetKind],
		resetActivity: Activity,
		west:          int,
		east:          int,
		north:         int,
		bodyWidth:     float
	) -> None:
		"""
		Initializes a clocked block symbol with the box and body for its number of ports per side.

		The south side holds the reset, if the block has one.

		:param bits:          Number of bits of the data ports, or ``None`` for single-bit pins.
		:param reset:         Kind of the reset input, or ``None`` without reset.
		:param resetActivity: Level, at which the reset input is active.
		:param west:          Number of ports on the west side.
		:param east:          Number of ports on the east side.
		:param north:         Number of ports on the north side.
		:param bodyWidth:     Smallest width of the body.
		:raises TypeError:    If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:   If parameter 'bits' isn't positive.
		:raises TypeError:    If parameter 'reset' is not of type :class:`ResetKind`.
		:raises ValueError:   If parameter 'resetActivity' is None.
		:raises TypeError:    If parameter 'resetActivity' is not of type :class:`Activity`.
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

		if reset is not None and not isinstance(reset, ResetKind):
			ex = TypeError("Parameter 'reset' is not of type 'ResetKind'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(reset)}'.")
			raise ex

		if resetActivity is None:
			raise ValueError("Parameter 'resetActivity' is None.")
		elif not isinstance(resetActivity, Activity):
			ex = TypeError("Parameter 'resetActivity' is not of type 'Activity'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(resetActivity)}'.")
			raise ex

		super().__init__(west, east, north, 1 if reset is not None else 0, bodyWidth)

		self._bits =          bits
		self._reset =         reset
		self._resetActivity = resetActivity

	@readonly
	def Bits(self) -> Nullable[int]:
		"""
		Read-only property to access the number of bits of the data ports (:attr:`_bits`).

		:returns: The number of bits, or ``None`` for single-bit pins.
		"""
		return self._bits

	@readonly
	def Reset(self) -> Nullable[ResetKind]:
		"""
		Read-only property to access the kind of the reset input (:attr:`_reset`).

		:returns: The kind, or ``None``, if the element has no reset.
		"""
		return self._reset

	@readonly
	def ResetActivity(self) -> Activity:
		"""
		Read-only property to access the level, at which the reset input is active (:attr:`_resetActivity`).

		:returns: The level; a low-active reset has a bubble.
		"""
		return self._resetActivity

	def _AddReset(self, offset: float) -> None:
		"""
		Add the reset input ``rst`` on the south side, if the element has a reset.

		:param offset: The reset's offset.
		"""
		if self._reset is not None:
			SymbolPort(
				"rst", PortDirection.In, PortSide.South, offset,
				kind=PortKind.Reset,
				inverted=self._resetActivity is Activity.LowActive,
				label="R" if self._reset is ResetKind.Asynchronous else "SR",
				parent=self
			)


@export
class EdgeTriggeredMixin(metaclass=ExtendedType, mixin=True):
	"""
	Mixin-class of edge-triggered clocked block symbols: a clock edge, an optional clock enable and the clock ``clk``.

	The clock input has a dynamic input indicator (a wedge), and a bubble, if the element is triggered by the falling
	edge.
	"""

	_clockEdge:           _ClockEdge  #: Edge of the clock.
	_clockEnable:         bool        #: If ``True``, the element has a clock enable.
	_clockEnableActivity: Activity    #: Level, at which the clock enable is active.

	def __init__(self, clockEdge: ClockEdge, clockEnable: bool, clockEnableActivity: Activity) -> None:
		"""
		Initializes the clock edge and the clock enable.

		:param clockEdge:           Edge of the clock.
		:param clockEnable:         If ``True``, the element has a clock enable.
		:param clockEnableActivity: Level, at which the clock enable is active.
		:raises ValueError:         If parameter 'clockEdge' is None.
		:raises TypeError:          If parameter 'clockEdge' is not of type :class:`ClockEdge`.
		:raises TypeError:          If parameter 'clockEnable' is not of type :class:`bool`.
		:raises ValueError:         If parameter 'clockEnableActivity' is None.
		:raises TypeError:          If parameter 'clockEnableActivity' is not of type :class:`Activity`.
		"""
		if clockEdge is None:
			raise ValueError("Parameter 'clockEdge' is None.")
		elif not isinstance(clockEdge, ClockEdge):
			ex = TypeError("Parameter 'clockEdge' is not of type 'ClockEdge'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(clockEdge)}'.")
			raise ex

		if not isinstance(clockEnable, bool):
			ex = TypeError("Parameter 'clockEnable' is not of type 'bool'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(clockEnable)}'.")
			raise ex

		if clockEnableActivity is None:
			raise ValueError("Parameter 'clockEnableActivity' is None.")
		elif not isinstance(clockEnableActivity, Activity):
			ex = TypeError("Parameter 'clockEnableActivity' is not of type 'Activity'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(clockEnableActivity)}'.")
			raise ex

		self._clockEdge =           clockEdge
		self._clockEnable =         clockEnable
		self._clockEnableActivity = clockEnableActivity

	@readonly
	def ClockEdge(self) -> _ClockEdge:
		"""
		Read-only property to access the edge of the clock (:attr:`_clockEdge`).

		:returns: The clock edge.
		"""
		return self._clockEdge

	@readonly
	def HasClockEnable(self) -> bool:
		"""
		Read-only property to access, if the element has a clock enable (:attr:`_clockEnable`).

		:returns: ``True``, if port ``ce`` exists.
		"""
		return self._clockEnable

	@readonly
	def ClockEnableActivity(self) -> Activity:
		"""
		Read-only property to access the level, at which the clock enable is active (:attr:`_clockEnableActivity`).

		:returns: The level; a low-active clock enable has a bubble.
		"""
		return self._clockEnableActivity

	def _AddClock(self, offset: float) -> None:
		"""
		Add the clock input ``clk`` on the west side.

		:param offset: The clock's offset.
		"""
		SymbolPort(
			"clk", PortDirection.In, PortSide.West, offset,
			kind=PortKind.Clock,
			inverted=self._clockEdge is ClockEdge.Falling,
			parent=self
		)


@export
@abstractclass
class StorageElement(ClockedBlock):
	"""
	Abstract base-class of storage elements (flip-flops and latches): data inputs and the clock on the west side, output
	``q`` and optional inverted output ``qn`` on the east side, preset ``set`` on the north side and reset ``rst`` on
	the south side.

	A derived class names its data inputs in :attr:`_DATA_INPUTS` and its clock in :attr:`_CLOCK`, and adds the clock
	and further control inputs below the data inputs (:meth:`_AddControlInputs`). Each data input and output is
	a bus of :attr:`Bits` bits, or a single-bit pin.
	"""

	_QUALIFIER: ClassVar[str] = ""  #: No qualifying symbol: the labels of the ports name the storage element.

	_DATA_INPUTS: ClassVar[tuple[str, ...]]  #: Names of the data inputs; the labels are their upper case.
	_CLOCK:       ClassVar[str]              #: Name of the clock input: a flip-flop's clock, a latch's gate.
	_BODY_WIDTH:  ClassVar[float] = 36.0     #: Smallest width of the body.

	_preset:         Nullable[ResetKind]  #: Kind of the preset input, or ``None`` without preset.
	_presetActivity: Activity             #: Level, at which the preset input is active.
	_invertedOutput: bool                 #: If ``True``, the element has the inverted output ``qn``.

	def __init__(
		self,
		bits:           Nullable[int],
		reset:          Nullable[ResetKind],
		resetActivity:  Activity,
		preset:         Nullable[ResetKind],
		presetActivity: Activity,
		invertedOutput: bool,
		controls:       int
	) -> None:
		"""
		Initializes a storage element with the box and body for its data inputs, control inputs and outputs.

		A derived class adds the ports (:meth:`_AddPorts`).

		:param bits:           Number of bits of the data inputs and outputs, or ``None`` for single-bit pins.
		:param reset:          Kind of the reset input, or ``None`` without reset.
		:param resetActivity:  Level, at which the reset input is active.
		:param preset:         Kind of the preset input, or ``None`` without preset.
		:param presetActivity: Level, at which the preset input is active.
		:param invertedOutput: If ``True``, the element has the inverted output ``qn``.
		:param controls:       Number of control inputs below the data inputs, the clock included.
		:raises TypeError:     If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:    If parameter 'bits' isn't positive.
		:raises TypeError:     If parameter 'reset' is not of type :class:`ResetKind`.
		:raises ValueError:    If parameter 'resetActivity' is None.
		:raises TypeError:     If parameter 'resetActivity' is not of type :class:`Activity`.
		:raises TypeError:     If parameter 'preset' is not of type :class:`ResetKind`.
		:raises ValueError:    If parameter 'presetActivity' is None.
		:raises TypeError:     If parameter 'presetActivity' is not of type :class:`Activity`.
		:raises TypeError:     If parameter 'invertedOutput' is not of type :class:`bool`.
		"""
		if preset is not None and not isinstance(preset, ResetKind):
			ex = TypeError("Parameter 'preset' is not of type 'ResetKind'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(preset)}'.")
			raise ex

		if presetActivity is None:
			raise ValueError("Parameter 'presetActivity' is None.")
		elif not isinstance(presetActivity, Activity):
			ex = TypeError("Parameter 'presetActivity' is not of type 'Activity'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(presetActivity)}'.")
			raise ex

		if not isinstance(invertedOutput, bool):
			ex = TypeError("Parameter 'invertedOutput' is not of type 'bool'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(invertedOutput)}'.")
			raise ex

		super().__init__(
			bits,
			reset,
			resetActivity,
			len(self._DATA_INPUTS) + controls,
			2 if invertedOutput else 1,
			1 if preset is not None else 0,
			self._BODY_WIDTH
		)

		self._preset =         preset
		self._presetActivity = presetActivity
		self._invertedOutput = invertedOutput

	@readonly
	def Preset(self) -> Nullable[ResetKind]:
		"""
		Read-only property to access the kind of the preset input (:attr:`_preset`).

		:returns: The kind, or ``None``, if the element has no preset.
		"""
		return self._preset

	@readonly
	def PresetActivity(self) -> Activity:
		"""
		Read-only property to access the level, at which the preset input is active (:attr:`_presetActivity`).

		:returns: The level; a low-active preset has a bubble.
		"""
		return self._presetActivity

	@readonly
	def HasInvertedOutput(self) -> bool:
		"""
		Read-only property to access, if the element has the inverted output ``qn`` (:attr:`_invertedOutput`).

		:returns: ``True``, if port ``qn`` exists.
		"""
		return self._invertedOutput

	def _AddPorts(self, controls: int) -> None:
		"""
		Add the storage element's ports: data inputs, control inputs, outputs, preset and reset.

		:param controls: Number of control inputs below the data inputs, the clock included.
		"""
		west = len(self._DATA_INPUTS) + controls
		east = 2 if self._invertedOutput else 1

		for index, name in enumerate(self._DATA_INPUTS):
			offset = self._Offset(PortSide.West, index, west)
			SymbolPort(name, PortDirection.In, PortSide.West, offset, bits=self._bits, label=name.upper(), parent=self)

		self._AddControlInputs(west)

		offset = self._Offset(PortSide.East, 0, east)
		SymbolPort("q", PortDirection.Out, PortSide.East, offset, bits=self._bits, label="Q", parent=self)
		if self._invertedOutput:
			offset = self._Offset(PortSide.East, 1, east)
			SymbolPort(
				"qn", PortDirection.Out, PortSide.East, offset,
				inverted=True,
				bits=self._bits,
				label="Q",
				parent=self
			)

		if self._preset is not None:
			SymbolPort(
				"set", PortDirection.In, PortSide.North, self._Offset(PortSide.North, 0, 1),
				kind=PortKind.Set,
				inverted=self._presetActivity is Activity.LowActive,
				label="S" if self._preset is ResetKind.Asynchronous else "SS",
				parent=self
			)

		self._AddReset(self._Offset(PortSide.South, 0, 1))

	@abstractmethod
	def _AddControlInputs(self, west: int) -> None:
		"""
		Add the control inputs at the last positions of the west side; the clock is the last one.

		:param west: Number of ports on the west side.
		"""


@export
@abstractclass
class FlipFlop(StorageElement, EdgeTriggeredMixin):
	"""
	Abstract base-class of flip-flops, storage elements triggered by the clock's edge: data inputs, optional clock
	enable ``ce`` and clock ``clk`` on the west side.
	"""

	_CLOCK: ClassVar[str] = "clk"  #: Name of the clock input.

	def __init__(
		self,
		bits:                Nullable[int] = None,
		*,
		clockEdge:           ClockEdge = ClockEdge.Rising,
		clockEnable:         bool = False,
		clockEnableActivity: Activity = Activity.HighActive,
		reset:               Nullable[ResetKind] = None,
		resetActivity:       Activity = Activity.HighActive,
		preset:              Nullable[ResetKind] = None,
		presetActivity:      Activity = Activity.HighActive,
		invertedOutput:      bool = False
	) -> None:
		"""
		Initializes a flip-flop.

		:param bits:                Optional, number of bits of the data inputs and outputs, or ``None`` for single-bit
		                            pins. Default: ``None``.
		:param clockEdge:           Optional, edge of the clock. Default: :attr:`ClockEdge.Rising`.
		:param clockEnable:         Optional, if ``True``, the flip-flop has a clock enable. Default: ``False``.
		:param clockEnableActivity: Optional, level, at which the clock enable is active. Default:
		                            :attr:`Activity.HighActive`.
		:param reset:               Optional, kind of the reset input. Default: ``None``, no reset.
		:param resetActivity:       Optional, level, at which the reset is active. Default: :attr:`Activity.HighActive`.
		:param preset:              Optional, kind of the preset input. Default: ``None``, no preset.
		:param presetActivity:      Optional, level, at which the preset is active. Default: :attr:`Activity.HighActive`.
		:param invertedOutput:      Optional, if ``True``, the flip-flop has the inverted output ``qn``. Default: ``False``.
		:raises TypeError:          If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:         If parameter 'bits' isn't positive.
		:raises ValueError:         If parameter 'clockEdge' is None.
		:raises TypeError:          If parameter 'clockEdge' is not of type :class:`ClockEdge`.
		:raises TypeError:          If parameter 'clockEnable' is not of type :class:`bool`.
		:raises ValueError:         If parameter 'clockEnableActivity' is None.
		:raises TypeError:          If parameter 'clockEnableActivity' is not of type :class:`Activity`.
		:raises TypeError:          If parameter 'reset' is not of type :class:`ResetKind`.
		:raises ValueError:         If parameter 'resetActivity' is None.
		:raises TypeError:          If parameter 'resetActivity' is not of type :class:`Activity`.
		:raises TypeError:          If parameter 'preset' is not of type :class:`ResetKind`.
		:raises ValueError:         If parameter 'presetActivity' is None.
		:raises TypeError:          If parameter 'presetActivity' is not of type :class:`Activity`.
		:raises TypeError:          If parameter 'invertedOutput' is not of type :class:`bool`.
		"""
		EdgeTriggeredMixin.__init__(self, clockEdge, clockEnable, clockEnableActivity)

		controls = 2 if clockEnable else 1
		super().__init__(bits, reset, resetActivity, preset, presetActivity, invertedOutput, controls)

		self._AddPorts(controls)

	def _AddControlInputs(self, west: int) -> None:
		"""
		Add the optional clock enable ``ce`` and the clock ``clk`` at the last positions of the west side.

		:param west: Number of ports on the west side.
		"""
		if self._clockEnable:
			SymbolPort(
				"ce", PortDirection.In, PortSide.West, self._Offset(PortSide.West, west - 2, west),
				kind=PortKind.Enable,
				inverted=self._clockEnableActivity is Activity.LowActive,
				label="CE",
				parent=self
			)

		self._AddClock(self._Offset(PortSide.West, west - 1, west))


@export
class DFlipFlop(FlipFlop):
	"""A D flip-flop: data input ``d``."""

	_DATA_INPUTS: ClassVar[tuple[str, ...]] = ("d", )  #: The data input ``d``.


@export
class TFlipFlop(FlipFlop):
	"""A T flip-flop: toggle input ``t``."""

	_DATA_INPUTS: ClassVar[tuple[str, ...]] = ("t", )  #: The toggle input ``t``.


@export
class JKFlipFlop(FlipFlop):
	"""A JK flip-flop: inputs ``j`` and ``k``."""

	_DATA_INPUTS: ClassVar[tuple[str, ...]] = ("j", "k")  #: The inputs ``j`` and ``k``.


@export
class Register(DFlipFlop):
	"""A register: a D flip-flop of a given number of bits."""

	def __init__(
		self,
		bits:                int,
		*,
		clockEdge:           ClockEdge = ClockEdge.Rising,
		clockEnable:         bool = False,
		clockEnableActivity: Activity = Activity.HighActive,
		reset:               Nullable[ResetKind] = None,
		resetActivity:       Activity = Activity.HighActive,
		preset:              Nullable[ResetKind] = None,
		presetActivity:      Activity = Activity.HighActive,
		invertedOutput:      bool = False
	) -> None:
		"""
		Initializes a register.

		:param bits:                Number of bits of the data input and the outputs.
		:param clockEdge:           Optional, edge of the clock. Default: :attr:`ClockEdge.Rising`.
		:param clockEnable:         Optional, if ``True``, the register has a clock enable. Default: ``False``.
		:param clockEnableActivity: Optional, level, at which the clock enable is active. Default:
		                            :attr:`Activity.HighActive`.
		:param reset:               Optional, kind of the reset input. Default: ``None``, no reset.
		:param resetActivity:       Optional, level, at which the reset is active. Default: :attr:`Activity.HighActive`.
		:param preset:              Optional, kind of the preset input. Default: ``None``, no preset.
		:param presetActivity:      Optional, level, at which the preset is active. Default: :attr:`Activity.HighActive`.
		:param invertedOutput:      Optional, if ``True``, the register has the inverted output ``qn``. Default: ``False``.
		:raises ValueError:         If parameter 'bits' is None.
		:raises TypeError:          If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:         If parameter 'bits' isn't positive.
		:raises ValueError:         If parameter 'clockEdge' is None.
		:raises TypeError:          If parameter 'clockEdge' is not of type :class:`ClockEdge`.
		:raises TypeError:          If parameter 'clockEnable' is not of type :class:`bool`.
		:raises ValueError:         If parameter 'clockEnableActivity' is None.
		:raises TypeError:          If parameter 'clockEnableActivity' is not of type :class:`Activity`.
		:raises TypeError:          If parameter 'reset' is not of type :class:`ResetKind`.
		:raises ValueError:         If parameter 'resetActivity' is None.
		:raises TypeError:          If parameter 'resetActivity' is not of type :class:`Activity`.
		:raises TypeError:          If parameter 'preset' is not of type :class:`ResetKind`.
		:raises ValueError:         If parameter 'presetActivity' is None.
		:raises TypeError:          If parameter 'presetActivity' is not of type :class:`Activity`.
		:raises TypeError:          If parameter 'invertedOutput' is not of type :class:`bool`.
		"""
		if bits is None:
			raise ValueError("Parameter 'bits' is None.")

		super().__init__(
			bits,
			clockEdge=clockEdge,
			clockEnable=clockEnable,
			clockEnableActivity=clockEnableActivity,
			reset=reset,
			resetActivity=resetActivity,
			preset=preset,
			presetActivity=presetActivity,
			invertedOutput=invertedOutput
		)


@export
class Latch(StorageElement):
	"""
	A D latch, a storage element triggered by the clock's level: data input ``d`` and gate ``g`` (a clock without wedge)
	on the west side.

	The latch is transparent while the gate is active.
	"""

	_DATA_INPUTS: ClassVar[tuple[str, ...]] = ("d", )  #: The data input ``d``.
	_CLOCK:       ClassVar[str] =             "g"      #: Name of the gate: the clock input of a level-triggered element.

	_gateActivity: Activity  #: Level of the gate, at which the latch is transparent.

	def __init__(
		self,
		bits:           Nullable[int] = None,
		*,
		gateActivity:   Activity = Activity.HighActive,
		reset:          Nullable[ResetKind] = None,
		resetActivity:  Activity = Activity.HighActive,
		preset:         Nullable[ResetKind] = None,
		presetActivity: Activity = Activity.HighActive,
		invertedOutput: bool = False
	) -> None:
		"""
		Initializes a D latch.

		:param bits:           Optional, number of bits of the data input and output, or ``None`` for single-bit pins.
		                       Default: ``None``.
		:param gateActivity:   Optional, level of the gate, at which the latch is transparent. Default:
		                       :attr:`Activity.HighActive`.
		:param reset:          Optional, kind of the reset input. Default: ``None``, no reset.
		:param resetActivity:  Optional, level, at which the reset is active. Default: :attr:`Activity.HighActive`.
		:param preset:         Optional, kind of the preset input. Default: ``None``, no preset.
		:param presetActivity: Optional, level, at which the preset is active. Default: :attr:`Activity.HighActive`.
		:param invertedOutput: Optional, if ``True``, the latch has the inverted output ``qn``. Default: ``False``.
		:raises TypeError:     If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:    If parameter 'bits' isn't positive.
		:raises ValueError:    If parameter 'gateActivity' is None.
		:raises TypeError:     If parameter 'gateActivity' is not of type :class:`Activity`.
		:raises TypeError:     If parameter 'reset' is not of type :class:`ResetKind`.
		:raises ValueError:    If parameter 'resetActivity' is None.
		:raises TypeError:     If parameter 'resetActivity' is not of type :class:`Activity`.
		:raises TypeError:     If parameter 'preset' is not of type :class:`ResetKind`.
		:raises ValueError:    If parameter 'presetActivity' is None.
		:raises TypeError:     If parameter 'presetActivity' is not of type :class:`Activity`.
		:raises TypeError:     If parameter 'invertedOutput' is not of type :class:`bool`.
		"""
		if gateActivity is None:
			raise ValueError("Parameter 'gateActivity' is None.")
		elif not isinstance(gateActivity, Activity):
			ex = TypeError("Parameter 'gateActivity' is not of type 'Activity'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(gateActivity)}'.")
			raise ex

		super().__init__(bits, reset, resetActivity, preset, presetActivity, invertedOutput, 1)

		self._gateActivity = gateActivity

		self._AddPorts(1)

	@readonly
	def GateActivity(self) -> Activity:
		"""
		Read-only property to access the level of the gate, at which the latch is transparent (:attr:`_gateActivity`).

		:returns: The level; a low-active gate has a bubble.
		"""
		return self._gateActivity

	def _AddControlInputs(self, west: int) -> None:
		"""
		Add the gate ``g`` at the last position of the west side.

		:param west: Number of ports on the west side.
		"""
		SymbolPort(
			"g", PortDirection.In, PortSide.West, self._Offset(PortSide.West, west - 1, west),
			kind=PortKind.Enable,
			inverted=self._gateActivity is Activity.LowActive,
			label="G",
			parent=self
		)


@export
class Counter(ClockedBlock, EdgeTriggeredMixin):
	"""
	A binary counter: optional load ``load`` with data ``d``, optional direction ``updown``, optional clock enable ``ce``
	and clock ``clk`` on the west side, count ``q`` and optional carry ``co`` on the east side, reset ``rst`` on the south
	side.
	"""

	_QUALIFIER: ClassVar[str] =  "CTR"   #: Qualifying symbol of a counter.
	_HEADER:    ClassVar[bool] = True    #: The qualifier is written in a row at the top.

	_direction:    CountDirection  #: Direction of counting.
	_load:         bool            #: If ``True``, the counter can be loaded with ``d``.
	_loadActivity: Activity        #: Level, at which the load input is active.
	_carryOut:     bool            #: If ``True``, the counter has the carry output ``co``.

	def __init__(
		self,
		bits:                int,
		*,
		direction:           CountDirection = CountDirection.Up,
		load:                bool = False,
		loadActivity:        Activity = Activity.HighActive,
		clockEnable:         bool = False,
		clockEnableActivity: Activity = Activity.HighActive,
		carryOut:            bool = False,
		clockEdge:           ClockEdge = ClockEdge.Rising,
		reset:               Nullable[ResetKind] = None,
		resetActivity:       Activity = Activity.HighActive
	) -> None:
		"""
		Initializes a binary counter.

		:param bits:                Number of bits of the count.
		:param direction:           Optional, direction of counting. Default: :attr:`CountDirection.Up`.
		:param load:                Optional, if ``True``, the counter can be loaded with ``d``. Default: ``False``.
		:param loadActivity:        Optional, level, at which the load input is active. Default:
		                            :attr:`Activity.HighActive`.
		:param clockEnable:         Optional, if ``True``, the counter has a clock enable. Default: ``False``.
		:param clockEnableActivity: Optional, level, at which the clock enable is active. Default:
		                            :attr:`Activity.HighActive`.
		:param carryOut:            Optional, if ``True``, the counter has the carry output ``co``. Default: ``False``.
		:param clockEdge:           Optional, edge of the clock. Default: :attr:`ClockEdge.Rising`.
		:param reset:               Optional, kind of the reset input. Default: ``None``, no reset.
		:param resetActivity:       Optional, level, at which the reset is active. Default: :attr:`Activity.HighActive`.
		:raises ValueError:         If parameter 'bits' is None.
		:raises TypeError:          If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:         If parameter 'bits' isn't positive.
		:raises ValueError:         If parameter 'direction' is None.
		:raises TypeError:          If parameter 'direction' is not of type :class:`CountDirection`.
		:raises TypeError:          If parameter 'load' is not of type :class:`bool`.
		:raises ValueError:         If parameter 'loadActivity' is None.
		:raises TypeError:          If parameter 'loadActivity' is not of type :class:`Activity`.
		:raises TypeError:          If parameter 'clockEnable' is not of type :class:`bool`.
		:raises ValueError:         If parameter 'clockEnableActivity' is None.
		:raises TypeError:          If parameter 'clockEnableActivity' is not of type :class:`Activity`.
		:raises TypeError:          If parameter 'carryOut' is not of type :class:`bool`.
		:raises ValueError:         If parameter 'clockEdge' is None.
		:raises TypeError:          If parameter 'clockEdge' is not of type :class:`ClockEdge`.
		:raises TypeError:          If parameter 'reset' is not of type :class:`ResetKind`.
		:raises ValueError:         If parameter 'resetActivity' is None.
		:raises TypeError:          If parameter 'resetActivity' is not of type :class:`Activity`.
		"""
		EdgeTriggeredMixin.__init__(self, clockEdge, clockEnable, clockEnableActivity)

		if bits is None:
			raise ValueError("Parameter 'bits' is None.")

		if direction is None:
			raise ValueError("Parameter 'direction' is None.")
		elif not isinstance(direction, CountDirection):
			ex = TypeError("Parameter 'direction' is not of type 'CountDirection'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(direction)}'.")
			raise ex

		for name, flag in (
			("load",     load),
			("carryOut", carryOut)
		):
			if not isinstance(flag, bool):
				ex = TypeError(f"Parameter '{name}' is not of type 'bool'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(flag)}'.")
				raise ex

		if loadActivity is None:
			raise ValueError("Parameter 'loadActivity' is None.")
		elif not isinstance(loadActivity, Activity):
			ex = TypeError("Parameter 'loadActivity' is not of type 'Activity'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(loadActivity)}'.")
			raise ex

		west = []
		if load:
			west.extend((
				("load", PortKind.Load, loadActivity, None, "LD"),
				("d",    PortKind.Data, Activity.HighActive, bits, "D")
			))

		if direction is CountDirection.UpDown:
			west.append(("updown", PortKind.Data, Activity.HighActive, None, "U/D"))

		if clockEnable:
			west.append(("ce", PortKind.Enable, clockEnableActivity, None, "CE"))

		count = len(west) + 1
		east =  2 if carryOut else 1
		super().__init__(bits, reset, resetActivity, count, east, 0, 48.0)

		self._direction =    direction
		self._load =         load
		self._loadActivity = loadActivity
		self._carryOut =     carryOut

		for index, (name, kind, activity, portBits, label) in enumerate(west):
			SymbolPort(
				name, PortDirection.In, PortSide.West, self._Offset(PortSide.West, index, count),
				kind=kind,
				inverted=activity is Activity.LowActive,
				bits=portBits,
				label=label,
				parent=self
			)

		self._AddClock(self._Offset(PortSide.West, count - 1, count))
		offset = self._Offset(PortSide.East, 0, east)
		SymbolPort("q", PortDirection.Out, PortSide.East, offset, bits=bits, label="Q", parent=self)
		if carryOut:
			offset = self._Offset(PortSide.East, 1, east)
			SymbolPort("co", PortDirection.Out, PortSide.East, offset, kind=PortKind.Carry, parent=self)

		self._AddReset(self._Offset(PortSide.South, 0, 1))

	@readonly
	def Direction(self) -> CountDirection:
		"""
		Read-only property to access the direction of counting (:attr:`_direction`).

		:returns: The direction.
		"""
		return self._direction

	@readonly
	def HasLoad(self) -> bool:
		"""
		Read-only property to access, if the counter can be loaded (:attr:`_load`).

		:returns: ``True``, if ports ``load`` and ``d`` exist.
		"""
		return self._load

	@readonly
	def LoadActivity(self) -> Activity:
		"""
		Read-only property to access the level, at which the load input is active (:attr:`_loadActivity`).

		:returns: The level; a low-active load input has a bubble.
		"""
		return self._loadActivity

	@readonly
	def HasCarryOut(self) -> bool:
		"""
		Read-only property to access, if the counter has a carry output (:attr:`_carryOut`).

		:returns: ``True``, if port ``co`` exists.
		"""
		return self._carryOut


@export
class ShiftRegister(ClockedBlock, EdgeTriggeredMixin):
	"""
	A shift register: optional serial input ``si``, optional load ``load`` with data ``d``, optional clock enable ``ce``
	and clock ``clk`` on the west side, optional parallel output ``q`` and serial output ``so`` on the east side, reset
	``rst`` on the south side.
	"""

	_QUALIFIER: ClassVar[str] =  "SRG"   #: Qualifying symbol of a shift register.
	_HEADER:    ClassVar[bool] = True    #: The qualifier is written in a row at the top.

	_direction:      ShiftDirection  #: Direction of shifting.
	_serialInput:    bool            #: If ``True``, the register has the serial input ``si``.
	_parallelLoad:   bool            #: If ``True``, the register can be loaded with ``d``.
	_loadActivity:   Activity        #: Level, at which the load input is active.
	_parallelOutput: bool            #: If ``True``, the register has the parallel output ``q``.

	def __init__(
		self,
		bits:                int,
		*,
		direction:           ShiftDirection = ShiftDirection.Left,
		serialInput:         bool = True,
		parallelLoad:        bool = False,
		loadActivity:        Activity = Activity.HighActive,
		parallelOutput:      bool = True,
		clockEnable:         bool = False,
		clockEnableActivity: Activity = Activity.HighActive,
		clockEdge:           ClockEdge = ClockEdge.Rising,
		reset:               Nullable[ResetKind] = None,
		resetActivity:       Activity = Activity.HighActive
	) -> None:
		"""
		Initializes a shift register.

		:param bits:                Number of bits of the register.
		:param direction:           Optional, direction of shifting. Default: :attr:`ShiftDirection.Left`.
		:param serialInput:         Optional, if ``True``, the register has the serial input ``si``. Default: ``True``.
		:param parallelLoad:        Optional, if ``True``, the register can be loaded with ``d``. Default: ``False``.
		:param loadActivity:        Optional, level, at which the load input is active. Default:
		                            :attr:`Activity.HighActive`.
		:param parallelOutput:      Optional, if ``True``, the register has the parallel output ``q``. Default: ``True``.
		:param clockEnable:         Optional, if ``True``, the register has a clock enable. Default: ``False``.
		:param clockEnableActivity: Optional, level, at which the clock enable is active. Default:
		                            :attr:`Activity.HighActive`.
		:param clockEdge:           Optional, edge of the clock. Default: :attr:`ClockEdge.Rising`.
		:param reset:               Optional, kind of the reset input. Default: ``None``, no reset.
		:param resetActivity:       Optional, level, at which the reset is active. Default: :attr:`Activity.HighActive`.
		:raises ValueError:         If parameter 'bits' is None.
		:raises TypeError:          If parameter 'bits' is not of type :class:`int`.
		:raises ValueError:         If parameter 'bits' isn't positive.
		:raises ValueError:         If parameter 'direction' is None.
		:raises TypeError:          If parameter 'direction' is not of type :class:`ShiftDirection`.
		:raises TypeError:          If parameter 'serialInput' is not of type :class:`bool`.
		:raises TypeError:          If parameter 'parallelLoad' is not of type :class:`bool`.
		:raises ValueError:         If parameter 'loadActivity' is None.
		:raises TypeError:          If parameter 'loadActivity' is not of type :class:`Activity`.
		:raises TypeError:          If parameter 'parallelOutput' is not of type :class:`bool`.
		:raises ValueError:         If parameters 'serialInput' and 'parallelLoad' are both ``False``. |br|
		                            A shift register needs an input.
		:raises TypeError:          If parameter 'clockEnable' is not of type :class:`bool`.
		:raises ValueError:         If parameter 'clockEnableActivity' is None.
		:raises TypeError:          If parameter 'clockEnableActivity' is not of type :class:`Activity`.
		:raises ValueError:         If parameter 'clockEdge' is None.
		:raises TypeError:          If parameter 'clockEdge' is not of type :class:`ClockEdge`.
		:raises TypeError:          If parameter 'reset' is not of type :class:`ResetKind`.
		:raises ValueError:         If parameter 'resetActivity' is None.
		:raises TypeError:          If parameter 'resetActivity' is not of type :class:`Activity`.
		"""
		EdgeTriggeredMixin.__init__(self, clockEdge, clockEnable, clockEnableActivity)

		if bits is None:
			raise ValueError("Parameter 'bits' is None.")

		if direction is None:
			raise ValueError("Parameter 'direction' is None.")
		elif not isinstance(direction, ShiftDirection):
			ex = TypeError("Parameter 'direction' is not of type 'ShiftDirection'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(direction)}'.")
			raise ex

		for name, flag in (
			("serialInput",    serialInput),
			("parallelLoad",   parallelLoad),
			("parallelOutput", parallelOutput)
		):
			if not isinstance(flag, bool):
				ex = TypeError(f"Parameter '{name}' is not of type 'bool'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(flag)}'.")
				raise ex

		if not serialInput and not parallelLoad:
			ex = ValueError("Parameters 'serialInput' and 'parallelLoad' are both 'False'.")
			ex.add_note("A shift register needs an input.")
			raise ex

		if loadActivity is None:
			raise ValueError("Parameter 'loadActivity' is None.")
		elif not isinstance(loadActivity, Activity):
			ex = TypeError("Parameter 'loadActivity' is not of type 'Activity'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(loadActivity)}'.")
			raise ex

		west = []
		if serialInput:
			west.append(("si", PortKind.Data, Activity.HighActive, None, "SI"))

		if parallelLoad:
			west.extend((
				("load", PortKind.Load, loadActivity, None, "LD"),
				("d",    PortKind.Data, Activity.HighActive, bits, "D")
			))

		if clockEnable:
			west.append(("ce", PortKind.Enable, clockEnableActivity, None, "CE"))

		count = len(west) + 1
		east =  2 if parallelOutput else 1
		super().__init__(bits, reset, resetActivity, count, east, 0, 48.0)

		self._direction =      direction
		self._serialInput =    serialInput
		self._parallelLoad =   parallelLoad
		self._loadActivity =   loadActivity
		self._parallelOutput = parallelOutput

		for index, (name, kind, activity, portBits, label) in enumerate(west):
			SymbolPort(
				name, PortDirection.In, PortSide.West, self._Offset(PortSide.West, index, count),
				kind=kind,
				inverted=activity is Activity.LowActive,
				bits=portBits,
				label=label,
				parent=self
			)

		self._AddClock(self._Offset(PortSide.West, count - 1, count))
		if parallelOutput:
			offset = self._Offset(PortSide.East, 0, east)
			SymbolPort("q", PortDirection.Out, PortSide.East, offset, bits=bits, label="Q", parent=self)

		offset = self._Offset(PortSide.East, east - 1, east)
		SymbolPort("so", PortDirection.Out, PortSide.East, offset, label="SO", parent=self)
		self._AddReset(self._Offset(PortSide.South, 0, 1))

	@readonly
	def Direction(self) -> ShiftDirection:
		"""
		Read-only property to access the direction of shifting (:attr:`_direction`).

		:returns: The direction.
		"""
		return self._direction

	@readonly
	def HasSerialInput(self) -> bool:
		"""
		Read-only property to access, if the register has a serial input (:attr:`_serialInput`).

		:returns: ``True``, if port ``si`` exists.
		"""
		return self._serialInput

	@readonly
	def HasParallelLoad(self) -> bool:
		"""
		Read-only property to access, if the register can be loaded (:attr:`_parallelLoad`).

		:returns: ``True``, if ports ``load`` and ``d`` exist.
		"""
		return self._parallelLoad

	@readonly
	def LoadActivity(self) -> Activity:
		"""
		Read-only property to access the level, at which the load input is active (:attr:`_loadActivity`).

		:returns: The level; a low-active load input has a bubble.
		"""
		return self._loadActivity

	@readonly
	def HasParallelOutput(self) -> bool:
		"""
		Read-only property to access, if the register has a parallel output (:attr:`_parallelOutput`).

		:returns: ``True``, if port ``q`` exists.
		"""
		return self._parallelOutput
