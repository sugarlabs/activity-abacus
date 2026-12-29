What is this?
=============

Abacus is a tool for simple arithmetic calculations.

How to use?
===========

Abacus is not part of the Sugar desktop, but can be added.  Please refer to;

* [How to Get Sugar on sugarlabs.org](https://sugarlabs.org/),
* [How to use Sugar](https://help.sugarlabs.org/),
* [Download Abacus using Browse]((https://v4.activities.sugarlabs.org/app/org.sugarlabs.AbacusActivity.html) and;
* [How to use Abacus](https://help.sugarlabs.org/abacus.html)

Keyboard controls
-----------------

When the abacus canvas has keyboard focus, use the arrow keys:

* Left and Right select a column (starting from the rightmost column).
* Up and Down move one lower bead in the selected column.
* Hold Shift to move all eligible beads in that direction.
* Hold Ctrl to move upper beads instead, if the column has upper beads.
* Hold Ctrl and Shift together to move all eligible upper beads.
* Press Escape to clear and focus number entry without moving any beads.

An outline identifies the selected column. Arrow keys leave number entry
and discard any unsubmitted text; the board is unchanged until a bead
is moved.

How to upgrade?
===============

On Sugar desktop systems;
* use [My Settings](https://help.sugarlabs.org/my_settings.html), [Software Update](https://help.sugarlabs.org/my_settings.html#software-update), or;
* use Browse to open [v4.activities.sugarlabs.org](https://v4.activities.sugarlabs.org/), search for `Abacus`, then download.

How to integrate?
=================

On Fedora systems;

```
dnf install sugar-abacus
```

Abacus depends on Python, GTK+ 3, and the Sugar Toolkit.

Abacus is started by [Sugar](https://github.com/sugarlabs/sugar).
