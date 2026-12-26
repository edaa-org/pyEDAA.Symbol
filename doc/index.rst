.. image:: _static/logo.svg
   :height: 90 px
   :align: center
   :target: https://GitHub.com/edaa-org/pyEDAA.Symbol

.. raw:: html

    <br>

.. raw:: latex

   \part{Introduction}

.. shields::
   :github:                edaa-org/pyEDAA.Symbol
   :pypi:                  pyEDAA.Symbol
   :source-license:        Apache-2.0 github:LICENSE.md
   :documentation-license: CC-BY-4.0 github:doc/Doc-License.rst
   :github-action:         Pipeline.yml
   :documentation:         github-pages

   github, src-license, ghp-doc, doc-license
   pypi-tag, pypi-status, pypi-python
   github-action, lib-status, codecov-coverage

The pyEDAA.Symbol Documentation
###############################

Schematic symbols: parameterized symbols for digital circuit diagrams.


.. _GOALS:

Main Goals
**********

* Provide schematic symbols of digital circuits, like gates, multiplexers, flip-flops, arithmetic units and memories.
* Compute a symbol's size and its ports from its parameters (input count, number of bits, polarity, optional ports).
* Place and route symbols with the graph layouts of :gh:`pyTooling <pyTooling/pyTooling>`, which see a symbol as a box
  with ports at fixed positions.
* Draw symbols with :mod:`pyTooling.Cartesian2D` as SVG, TikZ or Matplotlib figures.


.. _FEATURES:

Features
********

* :ref:`Symbols <SYMBOL>`: a box, ports on the box' sides and a body, computed from the symbol's parameters.
* :ref:`Drawing styles <STYLE>`: the distinctive shapes of IEEE Std 91 and the rectangular shapes of IEC 60617-12; the
  style is chosen when drawing, so one layout can be drawn in both.
* Catalogue: :ref:`combinational <COMBINATIONAL>`, :ref:`sequential <SEQUENTIAL>`, :ref:`arithmetic <ARITHMETIC>` and
  :ref:`memory <MEMORY>` symbols.
* :ref:`Layout <LAYOUT>`: adapters for :class:`~pyTooling.Graph.Layout.Layered.LayeredLayout` and a canvas builder
  drawing the symbols in a style.


.. _EXAMPLES:

Examples
********

.. pytooling:canvas::
   :caption: A 4:1 multiplexer of 8 bits and a D flip-flop with asynchronous reset in both styles.
   :margin:  4
   :show-code:

   from pyEDAA.Symbol.Combinational import Multiplexer
   from pyEDAA.Symbol.Sequential    import DFlipFlop, ResetKind
   from pyEDAA.Symbol.Style         import IEEE91Style, IEC60617Style

   canvas =   Canvas2D(YAxisDirection.Down)
   mux =      Multiplexer(4, bits=8)
   flipflop = DFlipFlop(8, reset=ResetKind.Asynchronous)
   x =        0.0
   for style in (IEEE91Style(), IEC60617Style()):
     canvas.AddChild(mux.Draw(style, x, 12, name="u_mux"))
     canvas.AddChild(flipflop.Draw(style, x + 70, 12, name="u_reg"))
     x += 170


.. _CONTRIBUTORS:

Contributors
************

* :gh:`Patrick Lehmann <Paebbels>` (Maintainer)
* `and more... <https://GitHub.com/edaa-org/pyEDAA.Symbol/graphs/contributors>`__


.. _LICENSE:

License
*******

This Python package (source code) is licensed under :ref:`Apache License 2.0 <CODELICENSE>`. |br|
The accompanying documentation is licensed under :ref:`Creative Commons - Attribution 4.0 (CC-BY 4.0) <DOCLICENSE>`.


.. toctree::
   :hidden:

   Used as a layer of EDA² ➚ <https://edaa-org.github.io/>


.. toctree::
   :caption: Introduction
   :hidden:

   News
   Installation
   Dependency


.. raw:: latex

   \part{Main Documentation}

.. toctree::
   :caption: Main Documentation
   :hidden:

   Symbols/index
   Symbols/Styles
   Symbols/Combinational
   Symbols/Sequential
   Symbols/Arithmetic
   Symbols/Memory
   Symbols/Layout

.. raw:: latex

   \part{References and Reports}

.. toctree::
   :caption: References and Reports
   :hidden:

   Python Class Reference <pyEDAA.Symbol/pyEDAA.Symbol>
   unittests/index
   coverage/index
   Doc. Coverage Report <doccoverage/index>
   Static Type Check Report ➚ <typing/index>

.. raw:: latex

   \part{Appendix}

.. toctree::
   :caption: Appendix
   :hidden:

   License
   Doc-License
   Glossary
   genindex
   Python Module Index <modindex>
   TODO
