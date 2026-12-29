#!/usr/bin/env python3
"""Extract the theme artwork from the original concept PNG."""

from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
THEME = ROOT / "NeoCrystal"
SCALES = {"NeoCrystal": (1, 1), "NeoCrystal-hdpi": (3, 2), "NeoCrystal-xhdpi": (2, 1)}
ORIGINAL = Image.open(ROOT / "assets" / "NeoCrystal_XFCE_GUI.png").convert("RGBA")
HEIGHT = 20
EDGE = 5
TRANSPARENT = (0, 0, 0, 0)


def scaled(value, numerator, denominator):
    return (value * numerator + denominator // 2) // denominator


def write_xpm(path, image):
    palette = dict.fromkeys(image.getdata())
    symbols = " .+@#$%&*=-:;>abcdefghijklmnop"
    codes = dict(zip(palette, symbols[:len(palette)], strict=True))
    colors = []
    for pixel, symbol in codes.items():
        value = "None" if pixel[3] == 0 else "#%02x%02x%02x" % pixel[:3]
        colors.append(f'"{symbol} c {value}"')
    rows = [
        '"' + "".join(codes[image.getpixel((x, y))] for x in range(image.width)) + '"'
        for y in range(image.height)
    ]
    records = [f'"{image.width} {image.height} {len(colors)} 1"', *colors, *rows]
    path.write_text(
        "/* XPM */\nstatic const char *pixmap[] = {\n"
        + ",\n".join(records)
        + "\n};\n",
        encoding="ascii",
    )


def hdpi_corner(image, name):
    # Redraw the original three-step triangle on a five-pixel grid. The
    # nearest-neighbor result supplies every purple pixel around the accent.
    right = "-right-" in name
    bottom = name.startswith("bottom-")
    edge_x = image.width - 1 if right else 0
    edge_y = image.height - 1 if bottom else 0
    step_x = -1 if right else 1
    step_y = -1 if bottom else 1
    accent = image.getpixel((edge_x, edge_y))
    for depth in range(5):
        y = edge_y + depth * step_y
        row = [(edge_x + distance * step_x, y) for distance in range(image.width)]
        bevel = next(image.getpixel(point) for point in row if image.getpixel(point) != accent)
        for distance, point in enumerate(row):
            if distance < 5 - depth:
                image.putpixel(point, accent)
            elif image.getpixel(point) == accent:
                image.putpixel(point, bevel)


def write(name, image):
    for variant, (numerator, denominator) in SCALES.items():
        size = tuple(scaled(value, numerator, denominator) for value in image.size)
        path = ROOT / variant / "xfwm4" / f"{name}.xpm"
        resized = image.resize(size, Image.Resampling.NEAREST)
        if variant == "NeoCrystal-hdpi" and name.startswith(
            ("top-left-", "top-right-", "bottom-left-", "bottom-right-")
        ):
            hdpi_corner(resized, name)
        write_xpm(path, resized)


def build_variants():
    panel_bevel = Image.open(THEME / "gtk-3.0" / "assets" / "panel-bevel.png")
    offsets = {"button_offset", "button_spacing", "title_horizontal_offset"}
    settings = (THEME / "xfwm4" / "themerc").read_text(encoding="ascii").splitlines()
    index = (THEME / "index.theme").read_text(encoding="ascii")

    for name, (numerator, denominator) in SCALES.items():
        variant = ROOT / name
        if variant == THEME:
            continue

        def scale_setting(line):
            key, separator, value = line.partition("=")
            if key in offsets:
                return key + separator + str(scaled(int(value), numerator, denominator))
            return line

        (variant / "xfwm4" / "themerc").write_text(
            "\n".join(map(scale_setting, settings)) + "\n", encoding="ascii"
        )
        (variant / "index.theme").write_text(index.replace("=NeoCrystal", f"={name}"), encoding="ascii")
        gtk = variant / "gtk-3.0"
        gtk.mkdir(exist_ok=True)
        height = scaled(panel_bevel.height, numerator, denominator)
        panel_bevel.resize((1, height), Image.Resampling.NEAREST).save(gtk / "panel-bevel.png")
        (gtk / "gtk.css").write_text(
            '@import url("../../NeoCrystal/gtk-3.0/gtk.css");\n\n'
            '.xfce4-panel.background:not(.vertical):not(.deskbar) {\n'
            '  background-image: url("panel-bevel.png");\n'
            '}\n',
            encoding="ascii",
        )
        notify = variant / "xfce-notify-4.0"
        notify.mkdir(exist_ok=True)
        (notify / "gtk.css").write_text(
            '@import url("../../NeoCrystal/xfce-notify-4.0/gtk.css");\n',
            encoding="ascii",
        )


# Only the right-hand edges are drawn in the concept. Mirror those slices
# for the left side and repeat the straight pieces at the window's live size.
FRAME_RIGHT = {"active": 101, "inactive": 174}


def title_strip(left, right):
    top = ORIGINAL.crop((left, 177, right, 185))
    middle = ORIGINAL.crop((left, 181, right, 182))
    separator = ORIGINAL.crop((left, 185, right, 186))

    image = Image.new("RGBA", (right - left, HEIGHT))
    image.paste(top, (0, 0))
    image.paste(
        middle.resize((image.width, HEIGHT - top.height - 1), Image.Resampling.NEAREST),
        (0, top.height),
    )
    image.paste(separator, (0, HEIGHT - 1))
    return image


def build_frame(state):
    right = FRAME_RIGHT[state]
    center = right - EDGE - 4
    strip = title_strip(center, center + 4)
    for number in range(1, 6):
        write(f"title-{number}-{state}", strip)

    top = title_strip(right - EDGE, right)
    edge = ORIGINAL.crop((right - EDGE, 193, right, 197))
    corner = ORIGINAL.crop((right - EDGE, 210 - EDGE, right, 210))
    for side in ("left", "right"):
        pieces = (top, edge, corner)
        if side == "left":
            pieces = tuple(image.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for image in pieces)
        for name, image in zip((f"top-{side}", side, f"bottom-{side}"), pieces, strict=True):
            write(f"{name}-{state}", image)

    write(f"bottom-{state}", ORIGINAL.crop((center, 210 - EDGE, center + 4, 210)))


def build_buttons():
    columns = {"menu": 231, "stick": 250, "shade": 269,
               "hide": 288, "maximize": 307, "close": 325}
    states = {
        "active": (132, 16),
        "inactive": (22, 16),
        "prelight": (113, 16),
        "pressed": (93, 15),
    }
    toggled = {
        "stick": ((250, 75), (231, 75), (250, 57), (250, 40)),
        "shade": ((269, 75), (231, 40), (269, 57), (269, 40)),
        "maximize": ((213, 39), (213, 22), (195, 22), (195, 40)),
    }
    for name, left in columns.items():
        for index, (state, (top, height)) in enumerate(states.items()):
            frame_right = FRAME_RIGHT["inactive" if state == "inactive" else "active"]
            center = frame_right - EDGE - 1
            strip = title_strip(center, center + 1).resize((20, HEIGHT), Image.Resampling.NEAREST)
            face = ORIGINAL.crop((left, top, left + 16, top + height))
            image = strip.copy()
            image.paste(face, (2, (HEIGHT - 16) // 2), face)
            write(f"{name}-{state}", image)
            if name in toggled:
                x, y = toggled[name][index]
                face = ORIGINAL.crop((x, y, x + 16, y + height))
                strip.paste(face, (2, (HEIGHT - 16) // 2), face)
                write(f"{name}-toggled-{state}", strip)


def build_scrollbar_artwork(assets):
    for suffix, top, height in (("", 144, 11), ("-pressed", 157, 10), ("-hover", 169, 11)):
        for direction, left in (("down", 2), ("up", 14), ("right", 26), ("left", 38)):
            stepper = ORIGINAL.crop((left, top, left + 10, top + height))
            stepper.resize((20, 2 * height), Image.Resampling.NEAREST).save(
                assets / f"scrollbar-{direction}{suffix}.png"
            )

    # Both orientations share the face and bottom bevel. Sample one column.
    for suffix, left in (("", 1), ("-hover", 6), ("-pressed", 11)):
        thumb = ORIGINAL.crop((left, 220, left + 1, 222))
        thumb.resize((2, 4), Image.Resampling.NEAREST).save(
            assets / f"scrollbar-thumb{suffix}.png"
        )


def large_button_corners(image):
    frame = image.resize((2 * image.width, 2 * image.height), Image.Resampling.NEAREST)
    center = image.width // 2
    shadow = image.getpixel((center, image.height - 1))
    height = next(
        depth for depth in range(1, image.height)
        if image.getpixel((center, image.height - 1 - depth)) != shadow
    )
    face = image.getpixel((center, image.height - 1 - height))
    # Keep the original bevel depth while preserving the doubled accent pixels.
    top = frame.height - 2 * height
    band = frame.crop((0, top, frame.width, frame.height - height))
    band.putdata([face if pixel == shadow else pixel for pixel in band.getdata()])
    frame.paste(band, (0, top))
    return frame


def build_gtk_artwork():
    theme = THEME
    assets = theme / "gtk-3.0" / "assets"
    build_scrollbar_artwork(assets)
    slices = {
        "button": (61, 113, 115, 129),
        "button-hover": (173, 113, 227, 129),
        "button-pressed": (117, 113, 171, 129),
        "button-disabled": (2, 113, 56, 129),
        "tab-selected": (151, 157, 178, 171),
        "tab-hover": (204, 159, 229, 171),
    }
    for name, bounds in slices.items():
        image = ORIGINAL.crop(bounds)
        if name in {"button", "button-disabled", "tab-selected"}:
            # Toolkit labels occupy the same space as the lettering in the sketch.
            face = (132, 59, 133, 255) if name == "button-disabled" else (163, 73, 164, 255)
            image.putdata([face if pixel == (255, 255, 255, 255) else pixel
                           for pixel in image.getdata()])
        image.save(assets / f"{name}.png")
        if name in {"button-hover", "button-pressed"}:
            large_button_corners(image).save(assets / f"{name}-large-corners.png")
        if name in {"tab-selected", "tab-hover"}:
            image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(assets / f"{name}-bottom.png")
            image.transpose(Image.Transpose.ROTATE_90).save(assets / f"{name}-left.png")
            image.transpose(Image.Transpose.ROTATE_270).save(assets / f"{name}-right.png")

    # Keep four-pixel corners and a single center column. GTK slices this
    # strip in both directions so the frame can grow around live text.
    for name, (left, top) in {
        "segment": (61, 48),
        "segment-hover": (117, 48),
        "segment-selected": (117, 67),
        "segment-disabled": (61, 29),
        "segment-disabled-selected": (117, 29),
    }.items():
        face = ORIGINAL.crop((left, top, left + 54, top + 16))
        strip = Image.new("RGBA", (9, 16))
        for offset, start, end in ((0, 0, 4), (4, 27, 28), (5, 50, 54)):
            strip.paste(face.crop((start, 0, end, 16)), (offset, 0))
        strip.save(assets / f"{name}-frame.png")
        if name == "segment-selected":
            accents = {strip.getpixel((0, 0)), strip.getpixel((2, 1))}
            corners = Image.new("RGBA", strip.size)
            corners.putdata([pixel if pixel in accents else TRANSPARENT for pixel in strip.getdata()])
            # Keep the stretched edge slices clear of the corner pixels.
            frame = Image.new("RGBA", (11, 18))
            for x, dest_x in ((0, 0), (5, 7)):
                frame.paste(corners.crop((x, 0, x + 4, 5)), (dest_x, 0))
                frame.paste(corners.crop((x, 10, x + 4, 16)), (dest_x, 12))
            frame.resize((22, 36), Image.Resampling.NEAREST).save(assets / "row-selected-frame.png")

    dropdown_faces = {
        "dropdown": (288, 75, 342, 91),
        "dropdown-hover": (288, 57, 342, 73),
        "dropdown-pressed": (288, 40, 342, 55),
        "dropdown-open": (344, 75, 398, 91),
        "dropdown-disabled": (344, 57, 398, 73),
    }
    for name, bounds in dropdown_faces.items():
        face = ORIGINAL.crop(bounds)
        # Replace only the baked arrow with the original face color.
        ImageDraw.Draw(face).rectangle((42, 5, 50, 9), fill=face.getpixel((40, 5)))
        face.save(assets / f"{name}.png")

    arrow = ORIGINAL.crop((330, 45, 339, 50))
    arrow.putdata([(255, 255, 255, 255) if pixel == (185, 83, 186, 255)
                   else TRANSPARENT for pixel in arrow.getdata()])
    arrow.save(assets / "dropdown-arrow.png")

    # Use the original control sprites at an integer scale for desktop legibility.
    controls = {
        "switch-thumb": (92, 133, 106, 143),
        "switch-track-left": (108, 133, 110, 143),
        "switch-track-center": (120, 133, 121, 143),
        "switch-track-right": (134, 133, 136, 143),
        "switch-mark-on": (68, 136, 69, 140),
        "switch-mark-off": (80, 150, 84, 154),
        "switch-thumb-disabled": (119, 145, 133, 155),
        "switch-track-left-disabled": (135, 145, 137, 155),
        "switch-track-center-disabled": (147, 145, 148, 155),
        "switch-track-right-disabled": (161, 145, 163, 155),
        "volume-thumb": (209, 95, 218, 104),
        "volume-thumb-hover": (209, 84, 218, 93),
        "volume-thumb-disabled": (185, 64, 194, 73),
        "check-off": (61, 161, 71, 170),
        "check-on": (73, 161, 83, 170),
        "check-off-disabled": (121, 161, 131, 170),
        "check-on-disabled": (132, 161, 142, 170),
        "radio-off": (139, 133, 146, 140),
        "radio-on": (148, 133, 155, 140),
        "radio-off-disabled": (176, 133, 183, 140),
        "radio-on-disabled": (185, 133, 192, 140),
    }
    for name, bounds in controls.items():
        image = ORIGINAL.crop(bounds)
        if name == "switch-mark-off":
            # The square's plum center belongs to the track underneath it.
            image.putdata([pixel if pixel == (255, 255, 255, 255)
                           else TRANSPARENT for pixel in image.getdata()])
        image = image.resize((2 * image.width, 2 * image.height), Image.Resampling.NEAREST)
        image.save(assets / f"{name}.png")
    # The upper track is the inactive version. The active track is sampled
    # before the thumb, so it can tile independently of the slider position.
    for suffix, y in (("", 97), ("-disabled", 75)):
        for name, x in (("cap", 174), ("center", 175)):
            strip = ORIGINAL.crop((x, y, x + 1, y + 5))
            strip = strip.resize((2, 10), Image.Resampling.NEAREST)
            strip.save(assets / f"volume-track-{name}{suffix}.png")
            strip.transpose(Image.Transpose.ROTATE_90).save(
                assets / f"volume-track-{name}{suffix}-vertical.png"
            )

    # Reuse the active frame's top bevel and one-pixel divider on both panels.
    ORIGINAL.crop((80, 177, 81, 179)).save(assets / "panel-bevel.png")
    divider = ORIGINAL.crop((80, 185, 81, 186))
    divider.resize((3, 3), Image.Resampling.NEAREST).save(assets / "panel-divider.png")

    card = ORIGINAL.crop((231, 153, 444, 209))
    ImageDraw.Draw(card).rectangle((3, 4, 62, 11), fill="#a349a4")
    # Keep the original RGB and corner shape while making only the card translucent.
    card.putalpha(card.getchannel("A").point(lambda alpha: round(alpha * 0.88)))
    card.save(theme / "xfce-notify-4.0" / "card.png")


if __name__ == "__main__":
    for name in SCALES:
        (ROOT / name / "xfwm4").mkdir(parents=True, exist_ok=True)
    build_frame("active")
    build_frame("inactive")
    build_buttons()
    build_gtk_artwork()
    build_variants()
