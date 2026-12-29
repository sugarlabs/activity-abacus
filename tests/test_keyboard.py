"""Keyboard regression tests using GTK key values and mock sprites."""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock

import cairo
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
from gi.repository import Gdk

from abacus_window import Abacus, Bead, CURSOR, Rod


def make_rod(top=2, bottom=5, tristate=False):
    # Include unused beads to exercise the shared bead cache offset.
    beads = [Bead() for _ in range(3 + top + bottom)]
    rod = Rod(beads)
    rod.spr = Mock()
    rod.label = Mock()
    rod._bead_count = 3
    rod.top_beads = top
    rod.bot_beads = bottom
    rod.top_factor = 5
    rod.fade = False
    for i, bead in enumerate(beads[3:]):
        bead.spr = Mock()
        bead.value = 5 if i < top else 1
        bead.offset = 10
        bead.tristate = tristate and i >= top
        bead.max_fade_level = 0
    return rod


class KeyboardTests(unittest.TestCase):

    def setUp(self):
        self.abacus = Abacus.__new__(Abacus)
        self.abacus._keyboard_rod = None
        self.abacus.last = None
        self.abacus.mode = Mock()
        self.abacus.mode.num_rods = 3
        self.abacus.mode.rods = [make_rod() for _ in range(3)]
        self.abacus.generate_label = Mock(return_value='total')
        self.canvas = Mock()

    def key(self, key, modifiers=0):
        event = SimpleNamespace(keyval=Gdk.keyval_from_name(key),
                                state=modifiers)
        return self.abacus._keypress_cb(self.canvas, event)

    def test_navigation_stays_within_board(self):
        for _ in range(5):
            self.assertTrue(self.key('Left'))
        self.assertEqual(self.abacus._keyboard_rod, 0)
        for _ in range(5):
            self.assertTrue(self.key('Right'))
        self.assertEqual(self.abacus._keyboard_rod, 2)
        self.assertTrue(self.canvas.queue_draw.called)

    def test_selected_rod_only(self):
        self.key('Up')
        self.assertEqual([r.get_value() for r in self.abacus.mode.rods],
                         [0, 0, 1])
        self.key('Left')
        self.key('Up')
        self.assertEqual([r.get_value() for r in self.abacus.mode.rods],
                         [0, 1, 1])
        self.key('Down')
        self.assertEqual([r.get_value() for r in self.abacus.mode.rods],
                         [0, 0, 1])
        self.abacus.mode.label.assert_called_with('total')

    def test_lower_deck_limits(self):
        rod = self.abacus.mode.rods[-1]
        for _ in range(7):
            self.key('Up')
        self.assertEqual(rod.get_value(), 5)
        for _ in range(7):
            self.key('Down')
        self.assertEqual(rod.get_value(), 0)

    def test_shift_moves_all_lower_beads(self):
        rod = self.abacus.mode.rods[-1]
        self.key('Up', Gdk.ModifierType.SHIFT_MASK)
        self.assertEqual(rod.get_value(), 5)
        self.key('Down', Gdk.ModifierType.SHIFT_MASK)
        self.assertEqual(rod.get_value(), 0)

    def test_control_moves_upper_beads(self):
        rod = self.abacus.mode.rods[-1]
        ctrl = Gdk.ModifierType.CONTROL_MASK
        self.key('Down', ctrl)
        self.assertEqual(rod.get_value(), 5)
        self.key('Down', ctrl | Gdk.ModifierType.SHIFT_MASK)
        self.assertEqual(rod.get_value(), 10)
        self.key('Up', ctrl)
        self.assertEqual(rod.get_value(), 5)
        self.key('Up', ctrl | Gdk.ModifierType.SHIFT_MASK)
        self.assertEqual(rod.get_value(), 0)

    def test_no_upper_deck(self):
        rod = make_rod(top=0, bottom=1)
        self.abacus.mode.rods[-1] = rod
        self.key('Down', Gdk.ModifierType.CONTROL_MASK)
        self.assertEqual(rod.get_value(), 0)
        self.key('Up')
        self.assertEqual(rod.get_value(), 1)

    def test_tristate_beads(self):
        rod = make_rod(top=0, bottom=3, tristate=True)
        self.abacus.mode.rods[-1] = rod
        self.key('Down')
        self.assertEqual(rod.get_value(), -1)
        self.key('Up')
        self.assertEqual(rod.get_value(), 0)
        self.key('Up', Gdk.ModifierType.SHIFT_MASK)
        self.assertEqual(rod.get_value(), 3)
        self.key('Down', Gdk.ModifierType.SHIFT_MASK)
        self.assertEqual(rod.get_value(), -3)

    def test_numeric_input_and_shortcuts(self):
        self.abacus.last = self.abacus.mode.label_bar
        self.abacus._process_numeric_input = Mock()
        self.assertTrue(self.key('3'))
        self.abacus._process_numeric_input.assert_called_once_with(
            self.abacus.mode.label_bar, '3')
        self.assertFalse(self.key('c', Gdk.ModifierType.CONTROL_MASK))
        self.assertFalse(self.key('Tab'))
        self.assertTrue(self.key('Up'))
        self.assertIsNone(self.abacus.last)

    def test_escape_clears_and_focuses_number_entry(self):
        self.key('Up')
        rod = self.abacus.mode.rods[-1]
        self.abacus.mode.reset_mock()
        self.assertTrue(self.key('Escape'))
        self.assertIs(self.abacus.last, self.abacus.mode.label_bar)
        self.assertIsNone(self.abacus._keyboard_rod)
        self.abacus.mode.label.assert_called_once_with(CURSOR)
        self.abacus.mode.reset_abacus.assert_not_called()
        self.assertEqual(rod.get_value(), 1)
        self.abacus.mode.label_bar.labels = [CURSOR]
        self.abacus.decimal_point = '.'
        self.assertTrue(self.key('Return'))
        self.abacus.mode.reset_abacus.assert_not_called()
        self.assertTrue(self.key('3'))
        self.abacus.mode.label_bar.set_label.assert_called_with('3' + CURSOR)
        self.assertFalse(self.key('Escape', Gdk.ModifierType.CONTROL_MASK))

    def test_focus_outline(self):
        rod = self.abacus.mode.rods[-1]
        rod.spr.rect = [40, 10, 10, 80]
        rod.scale = 1
        self.abacus.sprites = Mock()
        self.abacus._keyboard_rod = 2
        self.canvas.has_focus.return_value = True
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 100, 100)
        context = cairo.Context(surface)
        self.abacus._Abacus__draw_cb(self.canvas, context)
        surface.flush()
        self.assertTrue(any(surface.get_data()))

        self.canvas.has_focus.return_value = False
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 100, 100)
        self.abacus._Abacus__draw_cb(self.canvas, cairo.Context(surface))
        surface.flush()
        self.assertFalse(any(surface.get_data()))

    def test_selection_clamps_after_layout_change(self):
        self.key('Up')
        self.abacus.mode.num_rods = 1
        self.key('Up')
        self.assertEqual(self.abacus._keyboard_rod, 0)
        self.assertEqual(self.abacus.mode.rods[0].get_value(), 1)


if __name__ == '__main__':
    unittest.main()
