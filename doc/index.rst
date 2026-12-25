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
* Compute a symbol's size and its ports from its parameters (input count, bit width, polarity, optional ports).
* Place and route symbols with the graph layouts of :gh:`pyTooling <pyTooling/pyTooling>`, which see a symbol as a box
  with ports at fixed positions.
* Draw symbols with :mod:`pyTooling.Cartesian2D` as SVG, TikZ or Matplotlib figures.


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
