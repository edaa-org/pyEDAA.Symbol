.. _GLOSSARY:

Glossary
########

.. glossary::

   EDA
     Electronic Design Automation: software tools to design, simulate and verify electronic systems.

     Wikipedia: :wiki:`Electronic design automation <Electronic_design_automation>`

   ANSI symbols
   ANSIStyle
     Other names of the distinctive shapes of :term:`IEEE Std 91` (ANSI/IEEE Std 91, a revision of ANSI Y32.14) and
     of a style drawing them: :class:`~pyEDAA.Symbol.Style.IEEE91Style`.

     Wikipedia: :wiki:`Logic gate - Symbols <Logic_gate#Symbols>`

   Dependency notation
     The labels of :term:`IEC 60617-12` and :term:`IEEE Std 91`, by which an input controls others: ``C1`` (a clock)
     controls ``1D`` (a data input). Explained with examples in Texas Instruments'
     `Overview of IEEE Standard 91-1984 <https://www.ti.com/lit/ml/sdyz001a/sdyz001a.pdf>`__ (SDYZ001A).

   Distinctive shape
     The shapes of :term:`IEEE Std 91` for the basic logic gates: an AND gate with a flat back and a round front, an OR
     gate with a concave back and a pointed front.

     Wikipedia: :wiki:`Logic gate - Symbols <Logic_gate#Symbols>`

   Dynamic input indicator
     The wedge at an edge-triggered input, e.g. a flip-flop's clock; a symbol of :term:`IEC 60617-12` and
     :term:`IEEE Std 91`.

   IEC 60617-12
     *Graphical symbols for diagrams - Part 12: Binary logic elements*
     (`IEC 60617-12:1997 <https://webstore.iec.ch/en/publication/16985>`__); European and German adoption EN 60617-12
     and `DIN EN 60617-12:1999-04 <https://www.dinmedia.de/en/standard/din-en-60617-12/13197268>`__. The IEC edition
     is withdrawn; its symbols are maintained in the
     `IEC 60617 database <https://webstore.iec.ch/en/publication/2723>`__.

     Wikipedia: :wiki:`Logic gate - Symbols <Logic_gate#Symbols>`

   IEC symbols
   DINStyle
     Other names of the rectangular shapes of :term:`IEC 60617-12` (DIN EN 60617-12) and of a style drawing them:
     :class:`~pyEDAA.Symbol.Style.IEC60617Style`.

     Wikipedia: :wiki:`Logic gate - Symbols <Logic_gate#Symbols>`

   IEEE Std 91
     *IEEE Standard Graphic Symbols for Logic Functions* (IEEE Std 91-1984 and its supplement IEEE Std 91a-1991, also
     `ANSI/IEEE Std 91/91a-1991 <https://standards.ieee.org/ieee/91_91a/241/>`__); a revision of ANSI Y32.14-1973. It
     defines the distinctive shapes and the rectangular shapes compatible with IEC 617-12.

     Wikipedia: :wiki:`Logic gate - Symbols <Logic_gate#Symbols>`

   Qualifying symbol
     The text in a rectangular symbol of :term:`IEC 60617-12` and :term:`IEEE Std 91`, naming its function: ``&``
     (AND), ``≥1`` (OR), ``=1`` (XOR), ``1`` (buffer).

   Storage element
     An element storing its data inputs: a flip-flop, triggered by the clock's edge, or a latch, triggered by the
     clock's level (:class:`~pyEDAA.Symbol.Sequential.StorageElement`).

     Wikipedia: :wiki:`Flip-flop (electronics) <Flip-flop_(electronics)>`
