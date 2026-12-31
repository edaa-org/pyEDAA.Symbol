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
"""Unit tests of :mod:`pyEDAA.Symbol.Layout`."""
from pyTooling.Cartesian2D.Groups   import Group2D
from pyTooling.Cartesian2D.Drawing  import CircleMarker, Rectangle
from pyTooling.Graph                import Graph, Vertex
from pyTooling.Graph.Layout         import LayoutDirection
from pyTooling.Graph.Layout.Layered import LayeredLayout

from pyEDAA.Symbol.Combinational    import Multiplexer
from pyEDAA.Symbol.Sequential       import Register
from pyEDAA.Symbol.Layout           import LayoutAdapter, SymbolCanvasBuilder
from pyEDAA.Symbol.Style            import IEC60617Style

from tests.unit                     import SymbolTestcase


if __name__ == "__main__":  # pragma: no cover
	print("ERROR: you called a testcase declaration file as an executable module.")
	print("Use: 'python -m unittest <testcase module>'")
	exit(1)


class Layout(SymbolTestcase):
	def _Graph(self) -> tuple[Graph, Vertex, Vertex, Vertex]:
		graph = Graph()
		mux =   Vertex(vertexID="u_mux", value=Multiplexer(2, bits=8), graph=graph)
		reg =   Vertex(vertexID="u_reg", value=Register(8), graph=graph)
		other = Vertex(vertexID="other", graph=graph)
		mux.EdgeToVertex(reg, keyValuePairs={"sourcePort": "y", "destinationPort": "d"})
		reg.EdgeToVertex(other, keyValuePairs={"sourcePort": "q"})
		return graph, mux, reg, other

	def test_Adapter(self) -> None:
		graph, mux, reg, other = self._Graph()
		edge =    next(iter(mux.IterateOutboundEdges()))
		adapter = LayoutAdapter()

		self.assertEqual("sourcePort", adapter.SourcePortKey)
		self.assertEqual("destinationPort", adapter.DestinationPortKey)
		self.assertEqual("", adapter.Label(mux))
		self.assertEqual("other", adapter.Label(other))
		self.assertEqual(mux.Value.Width, adapter.Size(mux).Width)
		self.assertIsNone(adapter.Size(other))
		self.assertListEqual(["d0", "d1", "sel", "y"], list(adapter.Ports(mux)))
		self.assertIsNone(adapter.Ports(other))
		self.assertEqual("y", adapter.EdgePort(mux, edge))
		self.assertEqual("d", adapter.EdgePort(reg, edge))

	def test_Adapter_Keys(self) -> None:
		graph =   Graph()
		mux =     Vertex(vertexID="u_mux", value=Multiplexer(), graph=graph)
		reg =     Vertex(vertexID="u_reg", value=Register(8), graph=graph)
		edge =    mux.EdgeToVertex(reg, keyValuePairs={"from": "y", "to": "d", "sourcePort": "d0"})
		adapter = LayoutAdapter(sourcePortKey="from", destinationPortKey="to")

		self.assertEqual("y", adapter.EdgePort(mux, edge))
		self.assertEqual("d", adapter.EdgePort(reg, edge))

	def test_Adapter_Derived(self) -> None:
		class LabeledAdapter(LayoutAdapter):
			def Label(self, vertex: Vertex) -> str:
				return str(vertex.ID)

		graph, mux, reg, other = self._Graph()

		self.assertEqual("u_mux", LabeledAdapter().Label(mux))

	def test_LayeredLayout(self) -> None:
		graph, mux, reg, other = self._Graph()
		adapter = LayoutAdapter()
		layout =  LayeredLayout(
			direction=LayoutDirection.LeftToRight,
			label=adapter.Label,
			size=adapter.Size,
			ports=adapter.Ports,
			edgePort=adapter.EdgePort
		).Compute(graph)

		for vertex in (mux, reg):
			with self.subTest(vertex=vertex.ID):
				box = layout.GetPlacement(vertex).BoundingBox
				self.assertEqual((vertex.Value.Width, vertex.Value.Height), (box.Width, box.Height))

		canvas = SymbolCanvasBuilder(IEC60617Style()).Build(layout)
		groups = [child for child in canvas.Children if isinstance(child, Group2D) and isinstance(child.Value, Vertex)]
		boxes =  [child for child in canvas.Children if isinstance(child, Rectangle) and child.Value is other]

		self.assertSetEqual({"u_mux", "u_reg"}, {group.Value.ID for group in groups})
		self.assertEqual(1, len(boxes))

	def test_EdgeMarkers(self) -> None:
		"""The markers of the edges are passed on to the canvas builder."""
		marker =  CircleMarker()
		builder = SymbolCanvasBuilder(IEC60617Style(), edgeStartMarker=marker, edgeEndMarker=None)

		self.assertIs(marker, builder.EdgeStartMarker)
		self.assertIsNone(builder.EdgeEndMarker)

	def test_ParameterChecks(self) -> None:
		for argument, exception, message in (
			(None,  ValueError, "Parameter 'style' is None."),
			("iec", TypeError,  "Parameter 'style' is not of type 'Style'."),
		):
			with self.subTest(message=message):
				with self.assertRaises(exception) as context:
					SymbolCanvasBuilder(argument)

				self.assertEqual(message, str(context.exception))

	def test_Adapter_ParameterChecks(self) -> None:
		for name in ("sourcePortKey", "destinationPortKey"):
			for argument, exception, message in (
				(None, ValueError, f"Parameter '{name}' is None."),
				(1,    TypeError,  f"Parameter '{name}' is not of type 'str'."),
				("",   ValueError, f"Parameter '{name}' is empty.")
			):
				with self.subTest(message=message):
					with self.assertRaises(exception) as context:
						LayoutAdapter(**{name: argument})

					self.assertEqual(message, str(context.exception))
