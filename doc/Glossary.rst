.. _GLOSSARY:

Glossary
########

.. glossary::

   EDA
     Electronic Design Automation: software tools to design, simulate and verify electronic systems.

   ANSI symbols
   ANSIStyle
     Other names of the distinctive shapes of :term:`IEEE Std 91` (ANSI/IEEE Std 91, a revision of ANSI Y32.14) and
     of a style drawing them: :class:`~pyEDAA.Symbol.Style.IEEE91Style`.

   Dependency notation
     The labels of IEC 60617-12, by which an input controls others: ``C1`` (a clock) controls ``1D`` (a data input).

   Distinctive shape
     The shapes of IEEE Std 91 for the basic logic gates: an AND gate with a flat back and a round front, an OR gate
     with a concave back and a pointed front.

   Dynamic input indicator
     The wedge at an edge-triggered input, e.g. a flip-flop's clock.

   IEC 60617-12
     *Graphical symbols for diagrams - Part 12: Binary logic elements*; European and German adoption EN 60617-12 and
     DIN EN 60617-12. Withdrawn; the symbols are maintained in the IEC 60617 database.

   IEC symbols
   DINStyle
     Other names of the rectangular shapes of :term:`IEC 60617-12` (DIN EN 60617-12) and of a style drawing them:
     :class:`~pyEDAA.Symbol.Style.IEC60617Style`.

   IEEE Std 91
     *IEEE Standard Graphic Symbols for Logic Functions* (IEEE Std 91-1984 and its supplement IEEE Std 91a-1991, also
     ANSI/IEEE Std 91/91a-1991); a revision of ANSI Y32.14-1973. It defines the distinctive shapes and the rectangular
     shapes compatible with IEC 617-12.

   Qualifying symbol
     The text in a rectangular symbol, naming its function: ``&`` (AND), ``≥1`` (OR), ``=1`` (XOR), ``1`` (buffer).

   Storage element
     An element storing its data inputs: a flip-flop, triggered by the clock's edge, or a latch, triggered by the
     clock's level (:class:`~pyEDAA.Symbol.Sequential.StorageElement`).
