#!/usr/bin/env python3
"""Preview a sketch-width NeoCrystal volume control in a resizable GTK window."""

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk


def volume_slider(value):
    slider = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
    slider.set_draw_value(False)
    slider.set_value(value)
    # The source track is 53 pixels wide. NeoCrystal doubles the artwork and
    # adds 7 pixels of padding on either side.
    slider.set_size_request(2 * 53 + 2 * 7, -1)
    slider.set_halign(Gtk.Align.START)
    slider.set_hexpand(False)
    slider.get_accessible().set_name("Volume")
    return slider


def main():
    window = Gtk.Window(title="NeoCrystal — Volume", default_width=420)
    window.move(48, 64)
    window.connect("destroy", Gtk.main_quit)

    grid = Gtk.Grid(border_width=14, column_spacing=14, row_spacing=8)
    window.add(grid)
    for row, (label, value) in enumerate((("Minimum", 0), ("Middle", 50), ("Maximum", 100))):
        grid.attach(Gtk.Label(label=label, xalign=0), 0, row, 1, 1)
        # The box absorbs extra width. The slider keeps its natural allocation.
        slot = Gtk.Box(hexpand=True)
        slot.pack_start(volume_slider(value), False, False, 0)
        grid.attach(slot, 1, row, 1, 1)

    window.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
