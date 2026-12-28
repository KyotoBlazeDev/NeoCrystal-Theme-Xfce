#!/usr/bin/env python3
"""Preview the NeoCrystal switch with a fixed-size thumb on a full-width track."""

from pathlib import Path

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, Gtk


ASSETS = Path(__file__).resolve().parents[1] / "NeoCrystal" / "gtk-3.0" / "assets"


class PixelToggle(Gtk.ToggleButton):
    def __init__(self, active=False):
        super().__init__(active=active)
        self.position = float(active)
        self.tick = None
        self.art = {
            name: GdkPixbuf.Pixbuf.new_from_file(str(ASSETS / f"switch-{name}.png"))
            for name in ("track-left", "track-center", "track-right", "thumb", "mark-on", "mark-off")
        }
        self.thumb_width = self.art["thumb"].get_width()
        self.track_height = self.art["thumb"].get_height()
        self.set_size_request(2 * self.thumb_width, self.track_height)
        self.get_style_context().add_class("flat")
        self.connect("toggled", self.settle)
        self.drag = Gtk.GestureDrag.new(self)
        self.drag.set_button(1)
        self.drag.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
        self.drag.connect("drag-begin", self.begin_drag)
        self.drag.connect("drag-update", self.update_drag)
        self.drag.connect("drag-end", self.end_drag)

    def travel(self):
        return max(1, self.get_allocated_width() - self.thumb_width)

    def stop_animation(self):
        if self.tick is not None:
            self.remove_tick_callback(self.tick)
            self.tick = None

    def begin_drag(self, gesture, _x, _y):
        self.grab_focus()
        gesture.set_state(Gtk.EventSequenceState.CLAIMED)
        self.stop_animation()
        self.drag_origin = self.position

    def update_drag(self, _gesture, offset, _y):
        self.position = max(0.0, min(1.0, self.drag_origin + offset / self.travel()))
        self.queue_draw()

    def end_drag(self, gesture, offset, y):
        self.update_drag(gesture, offset, y)
        active = not self.get_active() if abs(offset) < 3 else self.position >= 0.5
        if active == self.get_active():
            self.settle()
        else:
            self.set_active(active)

    def settle(self, *_args):
        self.stop_animation()
        start = self.position
        end = float(self.get_active())
        clock = self.get_frame_clock()
        if clock is None or start == end or not self.get_settings().get_property("gtk-enable-animations"):
            self.position = end
            self.queue_draw()
            return
        start_time = clock.get_frame_time()

        def animate(_widget, clock):
            progress = min(1.0, (clock.get_frame_time() - start_time) / 140_000)
            self.position = end + (start - end) * (1 - progress) ** 2
            self.queue_draw()
            if progress == 1.0:
                self.tick = None
                return False
            return True

        self.tick = self.add_tick_callback(animate)

    def do_draw(self, cr):
        w = self.get_allocated_width()
        h = self.get_allocated_height()
        y = (h - self.track_height) // 2
        left_cap = self.art["track-left"].get_width()
        right_cap = self.art["track-right"].get_width()

        def paint(name, x, py):
            Gdk.cairo_set_source_pixbuf(cr, self.art[name], x, py)
            cr.paint()

        cr.save()
        cr.rectangle(left_cap, y, w - left_cap - right_cap, self.track_height)
        cr.clip()
        Gdk.cairo_set_source_pixbuf(cr, self.art["track-center"], left_cap, y)
        cr.get_source().set_extend(cairo.EXTEND_REPEAT)
        cr.paint()
        cr.restore()
        paint("track-left", 0, y)
        paint("track-right", w - right_cap, y)
        for name, x in (("mark-on", 10), ("mark-off", w - 16)):
            paint(name, x, y + (self.track_height - self.art[name].get_height()) // 2)
        paint("thumb", round(self.position * self.travel()), y)
        if self.has_visible_focus():
            Gtk.render_focus(self.get_style_context(), cr, 0, y, w, self.track_height)
        return False


def main():
    window = Gtk.Window(title="NeoCrystal — Fixed thumb", default_width=545)
    window.move(60, 65)
    window.connect("destroy", Gtk.main_quit)
    grid = Gtk.Grid(border_width=12, column_spacing=14, row_spacing=12)
    window.add(grid)
    for row, (label, active, wide, rtl) in enumerate((
        ("Expanded · right to left", True, True, False),
        ("Expanded · left to right", False, True, False),
        ("RTL · on", True, False, True),
        ("RTL · off", False, False, True),
    )):
        grid.attach(Gtk.Label(label=label, xalign=0, width_chars=24), 0, row, 1, 1)
        toggle = PixelToggle(active)
        toggle.get_accessible().set_name(label)
        toggle.set_hexpand(wide)
        toggle.set_halign(Gtk.Align.FILL if wide else Gtk.Align.START)
        if rtl:
            toggle.set_direction(Gtk.TextDirection.RTL)
        grid.attach(toggle, 1, row, 1, 1)
    window.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()
