# NeoCrystal™ for Xfce

<p align="center">
  <img src="assets/neocrystal-readme-wordmark.svg" alt="NeoCrystal™" width="708"><br>
  <a href="TRADEMARKS.md"><img src="assets/trademark-label.svg" alt="Trademark Guidelines" width="708"></a><br>
  <img src="assets/xfce-theme-label.svg" alt="Xfce Theme" width="708">
</p>

[Logo license](LOGO-LICENSE.md)

Who designed this?! A KyotoBlazeDev made this image using Microsoft Paint.

![Raw NeoCrystal sprite sheet](assets/NeoCrystal_XFCE_GUI.png)

NeoCrystal is a GTK theme for Xfce. Maybe you should read trademark guidelines; yes, you should. I'd make NeoCrystal theme variants for its repository, NeoCrystal-Theme-Xfce.

NeoCrystal Dark is planned for release on January 3, 2027.

## GUI features

![NeoCrystal GTK 3 controls, list and tree selections, and Xfce taskbar buttons](assets/neocrystal-gtk-preview.png)

- **GTK 3 controls** include pixel-art buttons, dropdowns, segmented controls, tabs, switches, checkboxes, radio buttons, sliders, and scrollbars. The theme also styles entries, progress bars, menus, and popovers.
- **Button states** use larger pixel corners on hover and press. Normal and hovered buttons keep a two-pixel bottom shadow at 1× GTK scale, and flat buttons keep their size when hovered.
- **Selection** uses corner markers on GTK list rows. Standard tree views keep a selection background when focus moves elsewhere. In Power Manager, device rows use corner markers and selected detail rows keep their fill.
- **Xfce panel** styling adds the pixel bevel and divider. Taskbar buttons and launchers keep their icon alignment when pressed.
- **Xfwm and notifications** include active and inactive title bars, pixel-art window controls, and a translucent notification card. HDPI and XHDPI variants are included.

### Power Manager device selection

The Original theme shows the SMP L19M4PF7 battery and AC adapter selected, with focus on the device list and on the details pane for each device.

![Power Manager Devices in Original with the SMP L19M4PF7 battery and AC adapter selected, each with focus on the device list and the details pane](assets/neocrystal-battery-ac-focus.png)

## Install and enable

Run this from the project directory as your normal desktop user.

```sh
./install.sh
```

Select **NeoCrystal** in these Xfce settings.

| Setting | Where to select the theme |
| --- | --- |
| Appearance | **Style**, for GTK 3 controls |
| Window Manager | **Style**, for Xfwm decorations |
| Notifications | **Theme**, for notification popups |

The installer copies the theme into `~/.themes` by default. You can also pass a destination theme directory. It does not change your current settings.

GTK 4, libadwaita, Qt, and GTK 2 applications can retain their own widget styling. The window decorations apply to windows managed and decorated by Xfwm on X11.

> [!NOTE]
> Don't worry, the theme is installable for your local account in `~/.themes` by default _(spoiler warning: btw i use Debian for dev)_

## Edit the design

The regular GTK buttons and dropdown faces use slices from the original artwork. The dropdown paints the white arrow separately, so the triangle stays intact as the header widens. The toggle, volume track and thumb, and checkbox sprites come directly from the original drawing and use nearest-neighbor scaling (still yet to I'd learn something hilarious, now i'm dumb)

The updated sheet also supplies the inactive Xfwm controls and disabled GTK button, dropdown, switch, slider, checkbox, radio, and joined-segment artwork.

Edit `NeoCrystal/gtk-3.0/gtk.css` for GTK and `NeoCrystal/xfce-notify-4.0/gtk.css` for notifications. Edit `tools/build-xfwm.py` to change the artwork extraction or Xfwm frame geometry, then regenerate the included assets with `python3 tools/build-xfwm.py`. Regeneration requires Pillow. The installer uses the included assets directly.

## Preview the compact volume slider

Run `GTK_THEME=NeoCrystal python3 tools/preview-volume.py` after installing the theme. The GTK 3 preview keeps the slider at the original 53-pixel track width at 2× while the window grows. The preview uses PyGObject.

GTK 3 applications control the width they allocate to a scale. To keep this width in an application, use the layout in `tools/preview-volume.py`. The theme's track still tiles cleanly when an application allocates a wider control.

## Preview the fixed-width toggle

Run `GTK_THEME=NeoCrystal python3 tools/preview-toggle.py` after installing the theme. This GTK 3 control uses PyGObject and Pycairo. It keeps the original 14-pixel thumb at 2× while allowing that thumb to travel the full length of the track. Stock GTK 3 switches allocate half the control's width to the drag handle, so applications must adopt the preview control to get its fixed-width behavior.

## HDPI and XHDPI

The installer includes **NeoCrystal-hdpi** (1.5× Xfwm decorations) and **NeoCrystal-xhdpi** (2× Xfwm decorations). Their title bars are 30 and 40 pixels tall, respectively. Both use nearest-neighbor resizing so the original pixel palette stays intact. The matching Appearance styles share NeoCrystal's GTK assets and add a thicker panel bevel while keeping the existing one-pixel panel border at 1× GTK scaling.

Choose a variant in **Window Manager → Style** and, for its panel bevel, in **Appearance → Style**. GTK application and font scaling remain separate Xfce settings. Keep all three theme folders together if you install them by copying instead of running the installer.

## Easter egg
Maybe you will find the hidden wallpapers stored in the second commit, and yeah.
