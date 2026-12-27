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
Symbols of the internal cells of `Yosys <https://yosyshq.readthedocs.io/projects/yosys/>`__.

:data:`YOSYS_CELLS` maps a cell type of a Yosys netlist, e.g. ``$and`` or ``$adff``, to the symbol class drawing it. The
cell's parameters (``Y_WIDTH``, ``CLK_POLARITY``, ...) give the symbol's parameters: :data:`YOSYS_BITS_PARAMETERS` names
the parameter giving the symbol's number of bits (parameter ``bits``) per coarse-grain cell. A gate-level cell has no
parameters; its symbol has single-bit pins (``bits=None``).
"""
from pyEDAA.Symbol               import Symbol
from pyEDAA.Symbol.Combinational import AndGate, NandGate, OrGate, NorGate, XorGate, XnorGate, Buffer, Inverter, \
                                        TristateBuffer, Multiplexer, Demultiplexer
from pyEDAA.Symbol.Sequential    import DFlipFlop, Latch

__all__ = ["YOSYS_CELLS", "YOSYS_BITS_PARAMETERS"]

YOSYS_CELLS: dict[str, type[Symbol]] = {
	"$not":    Inverter,
	"$pos":    Buffer,
	"$and":    AndGate,
	"$or":     OrGate,
	"$xor":    XorGate,
	"$xnor":   XnorGate,
	"$_BUF_":  Buffer,
	"$_NOT_":  Inverter,
	"$_AND_":  AndGate,
	"$_NAND_": NandGate,
	"$_OR_":   OrGate,
	"$_NOR_":  NorGate,
	"$_XOR_":  XorGate,
	"$_XNOR_": XnorGate,
	"$_TBUF_": TristateBuffer,
	"$mux":    Multiplexer,
	"$_MUX_":  Multiplexer,
	"$bmux":   Multiplexer,
	"$demux":  Demultiplexer,
	"$dff":    DFlipFlop,
	"$dffe":   DFlipFlop,
	"$adff":   DFlipFlop,
	"$adffe":  DFlipFlop,
	"$sdff":   DFlipFlop,
	"$sdffe":  DFlipFlop,
	"$dffsr":  DFlipFlop,
	"$dlatch": Latch
}
"""Symbol classes by the type of Yosys' internal cells, coarse-grain (``$...``) and gate-level (``$_..._``)."""

YOSYS_BITS_PARAMETERS: dict[str, str] = {
	"$not":    "Y_WIDTH",
	"$pos":    "Y_WIDTH",
	"$and":    "Y_WIDTH",
	"$or":     "Y_WIDTH",
	"$xor":    "Y_WIDTH",
	"$xnor":   "Y_WIDTH",
	"$mux":    "WIDTH",
	"$bmux":   "WIDTH",
	"$demux":  "WIDTH",
	"$dff":    "WIDTH",
	"$dffe":   "WIDTH",
	"$adff":   "WIDTH",
	"$adffe":  "WIDTH",
	"$sdff":   "WIDTH",
	"$sdffe":  "WIDTH",
	"$dffsr":  "WIDTH",
	"$dlatch": "WIDTH"
}
"""
Parameter of a coarse-grain Yosys cell, which gives the number of bits (``bits``) of its symbol.

The bitwise operators (``$and``, ``$not``, ...) give the result's width ``Y_WIDTH``; multiplexers, flip-flops and
latches their data width ``WIDTH``. A ``$bmux`` of ``WIDTH`` and ``S_WIDTH`` is a multiplexer of ``2 ** S_WIDTH`` data
inputs, a ``$demux`` a demultiplexer of ``2 ** S_WIDTH`` data outputs.
"""
