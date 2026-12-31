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
Parameterized schematic symbols for digital circuit diagrams.

A :class:`Symbol` computes its size and its ports from its parameters, like the number of inputs or the number of
bits. A layout sees it as a box with ports at fixed positions on the box' sides (:mod:`pyEDAA.Symbol.Layout`); a drawing
style (:mod:`pyEDAA.Symbol.Style`) draws its shape into the box.
"""
from __future__                   import annotations

__author__ =            "Patrick Lehmann"
__email__ =             "Paebbels@gmail.com"
__copyright__ =         "2026-2026, Electronic Design Automation Abstraction (EDA²)"
__license__ =           "Apache License, Version 2.0"
__version__ =           "0.1.0"
__keywords__ =          ["schematic", "symbol", "diagram", "logic gate", "flip-flop", "eda"]
__project_url__ =       "https://github.com/edaa-org/pyEDAA.Symbol"
__documentation_url__ = "https://edaa-org.github.io/pyEDAA.Symbol"
__issue_tracker_url__ = "https://GitHub.com/edaa-org/pyEDAA.Symbol/issues"

from enum                         import Enum
from typing                       import TYPE_CHECKING, ClassVar, Iterator, Optional as Nullable

from pyTooling.Common             import getFullyQualifiedName
from pyTooling.Decorators         import export, readonly
from pyTooling.MetaClasses        import ExtendedType, abstractclass, abstractmethod
from pyTooling.Cartesian2D        import Element2D, BoundingBox2D, Point2D, Size2D, Vector2D
from pyTooling.Graph.Layout       import Port, PortSide

if TYPE_CHECKING:
	from pyTooling.Cartesian2D.Groups import Group2D

	from pyEDAA.Symbol.Style        import Style


@export
class PortDirection(Enum):
	"""Direction of the data flowing through a symbol's port."""

	In =    0  #: The symbol reads the port.
	Out =   1  #: The symbol drives the port.
	InOut = 2  #: The symbol reads and drives the port.


@export
class Activity(Enum):
	"""Level, at which a control input like a reset or an enable is active."""

	HighActive = 0  #: The input is active at a high level.
	LowActive =  1  #: The input is active at a low level: the port has a bubble.


@export
class PortKind(Enum):
	"""
	Role of a symbol's port.

	The kind doesn't repeat the port's direction (:class:`PortDirection`): a carry input and a carry output are both of
	kind :attr:`Carry`. A drawing style decorates a port by its kind: a clock input gets a dynamic input indicator (a
	wedge). A style may also name a port by its kind and direction, e.g. ``C1`` for a clock in the dependency notation of
	IEC 60617-12, or ``CI`` and ``CO`` for a carry input and output.

	A single signal has one of the kinds from :attr:`Data` to :attr:`Error`; an interface, a bundle of signals, has one of
	:attr:`Stream`, :attr:`ConfigurationBus` and :attr:`MemoryBus`, where an input is the sink or subordinate and an
	output the source or manager.
	"""

	Data =             0   #: A data input or output.
	Clock =            1   #: A clock input; an inverted clock input is triggered by the falling edge.
	Enable =           2   #: An enable input, e.g. a clock enable or a latch's gate.
	Select =           3   #: A multiplexer's or demultiplexer's select input.
	Reset =            4   #: A reset input.
	Set =              5   #: A set input.
	Clear =            6   #: A clear input, e.g. of a counter or a FIFO.
	Load =             7   #: A load input, e.g. of a counter or a shift register.
	Carry =            8   #: A carry input or output, e.g. of an adder or a counter.
	Address =          9   #: An address input of a memory.
	WriteEnable =      10  #: A write enable input of a memory.
	ReadEnable =       11  #: A read enable input of a memory.
	Status =           12  #: A status output without a more specific kind, e.g. an ALU's zero flag.
	Interrupt =        13  #: An interrupt request.
	Start =            14  #: A start input or output of an operation.
	Finish =           15  #: A finish input or output of an operation.
	Busy =             16  #: A busy flag of an operation.
	Full =             17  #: A full flag, e.g. of a FIFO.
	Empty =            18  #: An empty flag, e.g. of a FIFO.
	Valid =            19  #: A valid flag of the data, e.g. of an encoder.
	Error =            20  #: An error flag.
	Stream =           21  #: A stream interface, e.g. AXI4-Stream.
	ConfigurationBus = 22  #: A configuration bus interface, e.g. AXI4-Lite.
	MemoryBus =        23  #: A memory bus interface, e.g. AXI4.


@export
class SymbolPort(metaclass=ExtendedType, slots=True):
	"""
	A port of a symbol: a point on a side of the symbol's box, with a direction, a kind, a number of bits and decorations.

	The port's position is given by the side and the offset from the side's first corner: the upper corner of the west
	and east side, the left corner of the north and south side, like a :class:`pyTooling.Graph.Layout.Port` at a fixed
	position.
	"""

	_parent:    Nullable[Symbol]  #: The symbol the port belongs to.
	_name:      str               #: Name of the port, unique within its symbol.
	_direction: PortDirection     #: Direction of the data flow.
	_side:      PortSide          #: Side of the symbol's box.
	_offset:    float             #: Distance from the side's first corner.
	_kind:      PortKind          #: Role of the port.
	_inverted:  bool              #: If ``True``, the port is active low or inverted (a bubble).
	_bits:      Nullable[int]     #: Number of bits of a bus, or ``None`` for a single-bit pin.
	_label:     Nullable[str]     #: Text written inside the symbol next to the port, or ``None``.

	def __init__(
		self,
		name:      str,
		direction: PortDirection,
		side:      PortSide,
		offset:    float,
		*,
		kind:      PortKind = PortKind.Data,
		inverted:  bool = False,
		bits:      Nullable[int] = None,
		label:     Nullable[str] = None,
		parent:    Nullable[Symbol] = None
	) -> None:
		"""
		Initializes a port of a symbol.

		:param name:        Name of the port, unique within its symbol.
		:param direction:   Direction of the data flow.
		:param side:        Side of the symbol's box.
		:param offset:      Distance from the side's first corner.
		:param kind:        Optional, role of the port. Default: :attr:`PortKind.Data`.
		:param inverted:    Optional, if ``True``, the port is active low or inverted. Default: ``False``.
		:param bits:        Optional, number of bits of a bus (``1`` .. ``N``), or ``None`` for a single-bit pin. Default:
		                    ``None``.
		:param label:       Optional, text written inside the symbol next to the port. Default: ``None``, no label.
		:param parent:      Optional, the symbol the port is added to. Default: ``None``.
		:raises ValueError: If parameter 'name' is None.
		:raises TypeError:  If parameter 'name' is not of type :class:`str`.
		:raises ValueError: If parameter 'name' is empty.
		:raises ValueError: If parameter 'direction' is None.
		:raises TypeError:  If parameter 'direction' is not of type :class:`PortDirection`.
		:raises ValueError: If parameter 'side' is None.
		:raises TypeError:  If parameter 'side' is not of type :class:`~pyTooling.Graph.Layout.PortSide`.
		:raises ValueError: If parameter 'offset' is None.
		:raises TypeError:  If parameter 'offset' is not of type :class:`float` or :class:`int`.
		:raises ValueError: If parameter 'offset' is negative.
		:raises ValueError: If parameter 'kind' is None.
		:raises TypeError:  If parameter 'kind' is not of type :class:`PortKind`.
		:raises TypeError:  If parameter 'inverted' is not of type :class:`bool`.
		:raises TypeError:  If parameter 'bits' is not of type :class:`int`.
		:raises ValueError: If parameter 'bits' isn't positive.
		:raises TypeError:  If parameter 'label' is not of type :class:`str`.
		:raises TypeError:  If parameter 'parent' is not of type :class:`Symbol`.
		:raises ValueError: If parameter 'parent' has a port of the same name already.
		"""
		if name is None:
			raise ValueError("Parameter 'name' is None.")
		elif not isinstance(name, str):
			ex = TypeError("Parameter 'name' is not of type 'str'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(name)}'.")
			raise ex
		elif name == "":
			raise ValueError("Parameter 'name' is empty.")

		if direction is None:
			raise ValueError("Parameter 'direction' is None.")
		elif not isinstance(direction, PortDirection):
			ex = TypeError("Parameter 'direction' is not of type 'PortDirection'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(direction)}'.")
			raise ex

		if side is None:
			raise ValueError("Parameter 'side' is None.")
		elif not isinstance(side, PortSide):
			ex = TypeError("Parameter 'side' is not of type 'PortSide'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(side)}'.")
			raise ex

		if offset is None:
			raise ValueError("Parameter 'offset' is None.")
		elif not isinstance(offset, (float, int)):
			ex = TypeError("Parameter 'offset' is not of type 'float' or 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(offset)}'.")
			raise ex
		elif offset < 0:
			ex = ValueError("Parameter 'offset' is negative.")
			ex.add_note(f"Got value '{offset}'.")
			raise ex

		if kind is None:
			raise ValueError("Parameter 'kind' is None.")
		elif not isinstance(kind, PortKind):
			ex = TypeError("Parameter 'kind' is not of type 'PortKind'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(kind)}'.")
			raise ex

		if not isinstance(inverted, bool):
			ex = TypeError("Parameter 'inverted' is not of type 'bool'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(inverted)}'.")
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

		if label is not None and not isinstance(label, str):
			ex = TypeError("Parameter 'label' is not of type 'str'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(label)}'.")
			raise ex

		self._parent =    None
		self._name =      name
		self._direction = direction
		self._side =      side
		self._offset =    float(offset)
		self._kind =      kind
		self._inverted =  inverted
		self._bits =      bits
		self._label =     label

		if parent is not None:
			if not isinstance(parent, Symbol):
				ex = TypeError("Parameter 'parent' is not of type 'Symbol'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(parent)}'.")
				raise ex
			elif name in parent._ports:
				ex = ValueError("Parameter 'parent' has a port of the same name already.")
				ex.add_note(f"Got port name '{name}'.")
				raise ex

			self._parent = parent
			parent._AddPort(self)

	@readonly
	def Parent(self) -> Nullable[Symbol]:
		"""
		Read-only property to access the symbol the port belongs to (:attr:`_parent`).

		:returns: The symbol, or ``None``, if the port wasn't added to a symbol.
		"""
		return self._parent

	@readonly
	def Name(self) -> str:
		"""
		Read-only property to access the port's name (:attr:`_name`).

		:returns: The name, unique within the port's symbol.
		"""
		return self._name

	@readonly
	def Direction(self) -> PortDirection:
		"""
		Read-only property to access the direction of the data flow (:attr:`_direction`).

		:returns: The direction.
		"""
		return self._direction

	@readonly
	def Side(self) -> PortSide:
		"""
		Read-only property to access the side of the symbol's box (:attr:`_side`).

		:returns: The side.
		"""
		return self._side

	@readonly
	def Offset(self) -> float:
		"""
		Read-only property to access the distance from the side's first corner (:attr:`_offset`).

		:returns: The distance.
		"""
		return self._offset

	@readonly
	def Kind(self) -> PortKind:
		"""
		Read-only property to access the role of the port (:attr:`_kind`).

		:returns: The kind.
		"""
		return self._kind

	@readonly
	def Inverted(self) -> bool:
		"""
		Read-only property to access, if the port is active low or inverted (:attr:`_inverted`).

		:returns: ``True``, if the port is drawn with a bubble.
		"""
		return self._inverted

	@readonly
	def Bits(self) -> Nullable[int]:
		"""
		Read-only property to access the number of bits (:attr:`_bits`).

		:returns: The number of bits of a bus, or ``None`` for a single-bit pin.
		"""
		return self._bits

	@readonly
	def IsBus(self) -> bool:
		"""
		Read-only property to return, if the port is a bus.

		:returns: ``True``, if the port has a number of bits (:attr:`_bits`), even ``1``; ``False`` for a single-bit pin.
		"""
		return self._bits is not None

	@readonly
	def Label(self) -> Nullable[str]:
		"""
		Read-only property to access the text written next to the port (:attr:`_label`).

		:returns: The label, or ``None``, if the port has no label.
		"""
		return self._label

	@readonly
	def Outward(self) -> Vector2D[float]:
		"""
		Read-only property to return the unit vector pointing out of the symbol's box at the port.

		:returns: The direction of a connection leaving the port, in the symbol's coordinates (y-axis pointing down).
		"""
		side = self._side
		if side is PortSide.West:
			return Vector2D(-1.0, 0.0)
		elif side is PortSide.East:
			return Vector2D(1.0, 0.0)
		elif side is PortSide.North:
			return Vector2D(0.0, -1.0)

		return Vector2D(0.0, 1.0)

	def Position(self) -> Point2D[float]:
		"""
		Return the port's point on the box of its symbol.

		:returns:           The point in the symbol's coordinates: the origin is the box' upper left corner, the y-axis
		                    points down.
		:raises ValueError: If the port belongs to no symbol.
		"""
		if self._parent is None:
			raise ValueError(f"Port '{self._name}' belongs to no symbol.")

		side = self._side
		if side is PortSide.West:
			return Point2D(0.0, self._offset)
		elif side is PortSide.East:
			return Point2D(self._parent._width, self._offset)
		elif side is PortSide.North:
			return Point2D(self._offset, 0.0)

		return Point2D(self._offset, self._parent._height)

	def LayoutPort(self) -> Port:
		"""
		Return the port as a port of a graph layout.

		The layout port has no label, as the symbol's drawing writes the label.

		:returns: A port on the same side at a fixed position
		          (:attr:`~pyTooling.Graph.Layout.PortConstraint.FixedPosition`).
		"""
		return Port(self._side, offset=self._offset)

	def __repr__(self) -> str:
		"""
		Return a detailed string representation of the port.

		:returns: Name, bit range of a bus, direction, side and offset.
		"""
		bus = "" if self._bits is None else f"[{self._bits - 1}:0]"
		return f"<SymbolPort {self._name}{bus} {self._direction.name} {self._side.name}@{self._offset:g}>"


@export
@abstractclass
class Symbol(metaclass=ExtendedType, slots=True):
	"""
	Abstract base-class of schematic symbols.

	A symbol has a box (:attr:`Width`, :attr:`Height`), ports on the box' sides (:attr:`Ports`) and a body: the area of
	the box the symbol's outline is drawn in (:attr:`Body`). The area between the body and the box holds the ports'
	leads and bubbles. Box, body and ports follow from the symbol's parameters only, never from a drawing style: a symbol
	laid out once can be drawn in any style.

	A derived class computes its box, body and ports in its constructor and implements :meth:`_DrawBody` by calling the
	style's method for its family of symbols, e.g. :meth:`Style.DrawGate <pyEDAA.Symbol.Style.Style.DrawGate>`.
	"""

	_PITCH:  ClassVar[float] = 12.0  #: Distance of two neighbouring ports on a side.
	_LEAD:   ClassVar[float] = 8.0   #: Length of a lead between the box and the body.
	_BUBBLE: ClassVar[float] = 3.0   #: Radius of an inversion bubble.

	_width:       float                  #: Width of the symbol's box.
	_height:      float                  #: Height of the symbol's box.
	_body:        BoundingBox2D[float]   #: The area of the box, the outline is drawn in.
	_ports:       dict[str, SymbolPort]  #: The ports, by name, in the order they were added.
	_inputPorts:  list[SymbolPort]       #: The ports of direction ``In``, in the order they were added.
	_outputPorts: list[SymbolPort]       #: The ports of direction ``Out``, in the order they were added.
	_inOutPorts:  list[SymbolPort]       #: The ports of direction ``InOut``, in the order they were added.

	def __init__(self, width: float, height: float, body: BoundingBox2D[float]) -> None:
		"""
		Initializes a symbol with its box and body, and without ports.

		A derived class checks its parameters, computes the box and the body from them, and passes them to this
		initializer; then it adds the ports.

		:param width:       Width of the symbol's box.
		:param height:      Height of the symbol's box.
		:param body:        The area of the box, the outline is drawn in.
		:raises ValueError: If parameter 'width' is None.
		:raises TypeError:  If parameter 'width' is not of type :class:`float` or :class:`int`.
		:raises ValueError: If parameter 'width' is negative.
		:raises ValueError: If parameter 'height' is None.
		:raises TypeError:  If parameter 'height' is not of type :class:`float` or :class:`int`.
		:raises ValueError: If parameter 'height' is negative.
		:raises ValueError: If parameter 'body' is None.
		:raises TypeError:  If parameter 'body' is not of type :class:`~pyTooling.Cartesian2D.BoundingBox2D`.
		:raises ValueError: If parameter 'body' isn't inside the box.
		"""
		for name, size in (
			("width",  width),
			("height", height)
		):
			if size is None:
				raise ValueError(f"Parameter '{name}' is None.")
			elif not isinstance(size, (float, int)) or isinstance(size, bool):
				ex = TypeError(f"Parameter '{name}' is not of type 'float' or 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(size)}'.")
				raise ex
			elif size < 0:
				ex = ValueError(f"Parameter '{name}' is negative.")
				ex.add_note(f"Got value '{size}'.")
				raise ex

		if body is None:
			raise ValueError("Parameter 'body' is None.")
		elif not isinstance(body, BoundingBox2D):
			ex = TypeError("Parameter 'body' is not of type 'BoundingBox2D'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(body)}'.")
			raise ex
		elif not (0 <= body._minX <= body._maxX <= width and 0 <= body._minY <= body._maxY <= height):
			ex = ValueError("Parameter 'body' isn't inside the box.")
			ex.add_note(f"Got body from ({body._minX:g}, {body._minY:g}) to ({body._maxX:g}, {body._maxY:g}).")
			ex.add_note(f"Got box of {width:g}x{height:g}.")
			raise ex

		self._width =       float(width)
		self._height =      float(height)
		self._body =        body
		self._ports =       {}
		self._inputPorts =  []
		self._outputPorts = []
		self._inOutPorts =  []

	@readonly
	def Width(self) -> float:
		"""
		Read-only property to access the width of the symbol's box (:attr:`_width`).

		:returns: The width.
		"""
		return self._width

	@readonly
	def Height(self) -> float:
		"""
		Read-only property to access the height of the symbol's box (:attr:`_height`).

		:returns: The height.
		"""
		return self._height

	@readonly
	def Size(self) -> Size2D[float]:
		"""
		Read-only property to return the size of the symbol's box.

		:returns: A new size from :attr:`_width` and :attr:`_height`.
		"""
		return Size2D(self._width, self._height)

	@readonly
	def Body(self) -> BoundingBox2D[float]:
		"""
		Read-only property to access the area of the box, the outline is drawn in (:attr:`_body`).

		:returns: The body's bounding box in the symbol's coordinates.
		"""
		return self._body

	@readonly
	def Ports(self) -> dict[str, SymbolPort]:
		"""
		Read-only property to access the ports by name (:attr:`_ports`).

		:returns: The ports, in the order the symbol added them.
		"""
		return self._ports

	@readonly
	def InputPorts(self) -> tuple[SymbolPort, ...]:
		"""
		Read-only property to return the input ports (:attr:`_inputPorts`).

		:returns: The ports of direction :attr:`PortDirection.In <pyEDAA.Symbol.PortDirection.In>`, in the order the
		          symbol added them.
		"""
		return tuple(self._inputPorts)

	@readonly
	def OutputPorts(self) -> tuple[SymbolPort, ...]:
		"""
		Read-only property to return the output ports (:attr:`_outputPorts`).

		:returns: The ports of direction :attr:`PortDirection.Out <pyEDAA.Symbol.PortDirection.Out>`, in the order the
		          symbol added them.
		"""
		return tuple(self._outputPorts)

	@readonly
	def InOutPorts(self) -> tuple[SymbolPort, ...]:
		"""
		Read-only property to return the bidirectional ports (:attr:`_inOutPorts`).

		:returns: The ports of direction :attr:`PortDirection.InOut <pyEDAA.Symbol.PortDirection.InOut>`, in the order
		          the symbol added them.
		"""
		return tuple(self._inOutPorts)

	@readonly
	def InputCount(self) -> int:
		"""
		Read-only property to return the number of input ports.

		:returns: The number of ports in :attr:`_inputPorts`.
		"""
		return len(self._inputPorts)

	@readonly
	def OutputCount(self) -> int:
		"""
		Read-only property to return the number of output ports.

		:returns: The number of ports in :attr:`_outputPorts`.
		"""
		return len(self._outputPorts)

	@readonly
	def InOutCount(self) -> int:
		"""
		Read-only property to return the number of bidirectional ports.

		:returns: The number of ports in :attr:`_inOutPorts`.
		"""
		return len(self._inOutPorts)

	def __getitem__(self, name: str) -> SymbolPort:
		"""
		Return a port by name.

		:param name:      The port's name.
		:returns:         The port.
		:raises KeyError: If the symbol has no port of that name.
		"""
		return self._ports[name]

	def __contains__(self, name: str) -> bool:
		"""
		Return, if the symbol has a port of the given name.

		:param name: The port's name.
		:returns:    ``True``, if a port of that name exists.
		"""
		return name in self._ports

	def __iter__(self) -> Iterator[SymbolPort]:
		"""
		Return an iterator over the ports.

		:returns: An iterator in the order the symbol added the ports.
		"""
		return iter(self._ports.values())

	def __len__(self) -> int:
		"""
		Return the number of ports.

		:returns: The number of ports.
		"""
		return len(self._ports)

	def _AddPort(self, port: SymbolPort) -> None:
		"""
		Register a port, which names the symbol as its parent: by name and in the list of its direction.

		:param port: The port.
		"""
		self._ports[port._name] = port

		direction = port._direction
		if direction is PortDirection.In:
			self._inputPorts.append(port)
		elif direction is PortDirection.Out:
			self._outputPorts.append(port)
		else:
			self._inOutPorts.append(port)

	def LayoutSize(self) -> Size2D[float]:
		"""
		Return the size of the symbol's box for a graph layout.

		:returns: The box' size, for parameter ``size`` of :class:`~pyTooling.Graph.Layout.Layered.LayeredLayout`.
		"""
		return Size2D(self._width, self._height)

	def LayoutPorts(self) -> dict[str, Port]:
		"""
		Return the symbol's ports as ports of a graph layout.

		:returns: The ports by name at fixed positions, for parameter ``ports`` of
		          :class:`~pyTooling.Graph.Layout.Layered.LayeredLayout`.
		"""
		return {name: port.LayoutPort() for name, port in self._ports.items()}

	def Draw(self, style: Style, x: float = 0.0, y: float = 0.0, *, name: Nullable[str] = None) -> Group2D[float]:
		"""
		Draw the symbol in a style.

		:param style: The drawing style.
		:param x:     Optional, x-coordinate of the box' upper left corner. Default: ``0.0``.
		:param y:     Optional, y-coordinate of the box' upper left corner. Default: ``0.0``.
		:param name:  Optional, instance name written above the box. Default: ``None``, no name.
		:returns:     A group of the symbol's shapes, with a port per symbol port (see
		              :meth:`Style.Draw <pyEDAA.Symbol.Style.Style.Draw>`).
		"""
		return style.Draw(self, x, y, name=name)

	@abstractmethod
	def _DrawBody(self, style: Style) -> list[Element2D[float]]:
		"""
		Return the shapes of the symbol's body in a style.

		A derived class calls the style's method for its family of symbols.

		:param style: The drawing style.
		:returns:     The outline and the texts inside the body, in the symbol's coordinates.
		"""

	def _Reach(self, style: Style, port: SymbolPort) -> float:
		"""
		Return the distance from a port to the outline in a style.

		The default is the distance to the body's bounding box. A derived class with an outline not touching its body's
		bounding box at every port calls the style's method for its family of symbols.

		:param style: The drawing style.
		:param port:  The port.
		:returns:     The length of the port's lead and bubble.
		"""
		return style.Reach(self, port)

	def __repr__(self) -> str:
		"""
		Return a detailed string representation of the symbol.

		:returns: Class name, box size and the number of ports.
		"""
		return f"<{self.__class__.__name__} {self._width:g}x{self._height:g}, {len(self._ports)} ports>"


@export
@abstractclass
class BlockSymbol(Symbol):
	"""
	Abstract base-class of symbols drawn as a rectangle with a qualifying symbol, like flip-flops, adders and memories.

	The qualifier is the class' :attr:`_QUALIFIER`, which a style may replace (:meth:`Style.Qualifier
	<pyEDAA.Symbol.Style.Style.Qualifier>`). It is written in a row at the top of the body (:attr:`_HEADER`), or in the
	middle of the body.
	"""

	_QUALIFIER: ClassVar[str]          #: Qualifying symbol of the block, or an empty text.
	_HEADER:    ClassVar[bool] = False #: If ``True``, the qualifier is written in a row at the top, else in the middle.

	_rowStart:  float                   #: Offset of the row above the first west and east port.

	def __init__(self, west: int, east: int, north: int, south: int, bodyWidth: float) -> None:
		"""
		Initializes a block symbol with the box and body for its number of ports per side, and without ports.

		West and east ports are one :attr:`_PITCH` apart, starting one pitch below the body's top; north and south ports
		divide the body's width evenly. A side with ports gets a lead of :attr:`_LEAD` between box and body. The body
		reserves a row of one pitch for the qualifier (:attr:`_HEADER`), and a row for the labels of north and of south
		ports. A derived class checks its parameters, counts its ports per side and passes the counts to this initializer;
		then it adds the ports at the offsets of :meth:`_Offset`.

		:param west:        Number of ports on the west side.
		:param east:        Number of ports on the east side.
		:param north:       Number of ports on the north side.
		:param south:       Number of ports on the south side.
		:param bodyWidth:   Smallest width of the body.
		:raises ValueError: If parameter 'west' is None.
		:raises TypeError:  If parameter 'west' is not of type :class:`int`.
		:raises ValueError: If parameter 'west' is negative.
		:raises ValueError: If parameter 'east' is None.
		:raises TypeError:  If parameter 'east' is not of type :class:`int`.
		:raises ValueError: If parameter 'east' is negative.
		:raises ValueError: If parameter 'north' is None.
		:raises TypeError:  If parameter 'north' is not of type :class:`int`.
		:raises ValueError: If parameter 'north' is negative.
		:raises ValueError: If parameter 'south' is None.
		:raises TypeError:  If parameter 'south' is not of type :class:`int`.
		:raises ValueError: If parameter 'south' is negative.
		:raises ValueError: If parameter 'bodyWidth' is None.
		:raises TypeError:  If parameter 'bodyWidth' is not of type :class:`float` or :class:`int`.
		:raises ValueError: If parameter 'bodyWidth' is negative.
		"""
		for name, count in (
			("west",  west),
			("east",  east),
			("north", north),
			("south", south)
		):
			if count is None:
				raise ValueError(f"Parameter '{name}' is None.")
			elif not isinstance(count, int) or isinstance(count, bool):
				ex = TypeError(f"Parameter '{name}' is not of type 'int'.")
				ex.add_note(f"Got type '{getFullyQualifiedName(count)}'.")
				raise ex
			elif count < 0:
				ex = ValueError(f"Parameter '{name}' is negative.")
				ex.add_note(f"Got value '{count}'.")
				raise ex

		if bodyWidth is None:
			raise ValueError("Parameter 'bodyWidth' is None.")
		elif not isinstance(bodyWidth, (float, int)) or isinstance(bodyWidth, bool):
			ex = TypeError("Parameter 'bodyWidth' is not of type 'float' or 'int'.")
			ex.add_note(f"Got type '{getFullyQualifiedName(bodyWidth)}'.")
			raise ex
		elif bodyWidth < 0:
			ex = ValueError("Parameter 'bodyWidth' is negative.")
			ex.add_note(f"Got value '{bodyWidth}'.")
			raise ex

		pitch =   self._PITCH
		lead =    self._LEAD
		rows =    max(west, east, 1)
		columns = max(north, south)
		top =     lead if north > 0 else 0.0
		bottom =  lead if south > 0 else 0.0
		header =  pitch if self._HEADER or north > 0 else 0.0
		footer =  pitch if south > 0 else 0.0
		width =   max(bodyWidth, (columns + 1) * pitch)
		height =  header + (rows + 1) * pitch + footer
		super().__init__(2 * lead + width, top + height + bottom, BoundingBox2D(lead, top, lead + width, top + height))

		self._rowStart = top + header

	@readonly
	def Qualifier(self) -> str:
		"""
		Read-only property to access the qualifying symbol of the block (:attr:`_QUALIFIER`).

		:returns: The qualifier, or an empty text.
		"""
		return self._QUALIFIER

	def _Offset(self, side: PortSide, index: int, count: int) -> float:
		"""
		Return the offset of a port on a side of the block, arranged by :meth:`__init__`.

		:param side:  The side.
		:param index: Index of the port among the side's ports.
		:param count: Number of ports on the side.
		:returns:     The distance from the side's first corner.
		"""
		if side is PortSide.West or side is PortSide.East:
			return self._rowStart + (index + 1) * self._PITCH

		body = self._body
		return body._minX + (body._maxX - body._minX) * (index + 1) / (count + 1)

	def _DrawBody(self, style: Style) -> list[Element2D[float]]:
		"""
		Return the block's rectangle and qualifier in a style.

		:param style: The drawing style.
		:returns:     The shapes of :meth:`Style.DrawBlock <pyEDAA.Symbol.Style.Style.DrawBlock>`.
		"""
		return style.DrawBlock(self)
