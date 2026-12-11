# super-cool-sofle-config

ZMK firmware config for my wireless Sofle split keyboard (nice!nano v2, OLEDs, two rotary encoders).

## Keymap

![Sofle keymap](docs/keymap.png)

- **Knobs:** left = volume, right = mouse-wheel scroll (one notch per click). Hold **LOWER** for horizontal scroll.
- **Layers:** BASE, LOWER (symbols / F-keys), RAISE (Bluetooth, navigation, editing), ADJUST (hold LOWER + RAISE: RGB, bootloader).
- **RAISE:** terminal copy/paste (Ctrl+Shift+C / V) sits directly above the regular COPY / PASTE keys.
- **BOOT:** on ADJUST, in the bottom-outer corner of each half. Puts that half into bootloader mode for flashing.

## Config highlights

- ZMK Studio enabled on the left half (unlocked), so keys can be remapped live at [zmk.studio](https://zmk.studio).
- Battery percentage on the OLEDs, and both halves' battery levels reported to the host.
- Deep sleep after 15 minutes idle (first keypress wakes it).

## Building and flashing

Push to `main` and GitHub Actions builds the firmware. Download the `firmware` artifact from the Actions tab.

To flash a half, plug it in over USB, enter the bootloader (ADJUST + **BOOT**, or double-tap reset), then copy the matching `.uf2` onto the `NICENANO` drive. Flash the right half first, then the left.

After changes that add mouse/scroll support, forget the keyboard in your Bluetooth settings, press **BTCLR** (RAISE layer), and pair again.

## Editing the keymap

The keymap is in `config/sofle.keymap`. After editing it, regenerate the aligned comment tables and the image:

```sh
python3 scripts/keymap_tool.py format   # realign the per-layer tables
python3 scripts/keymap_tool.py draw     # redraw docs/keymap.svg
google-chrome --headless=new --hide-scrollbars --force-device-scale-factor=2 \
  --window-size=856,1516 --screenshot=$PWD/docs/keymap.png file://$PWD/docs/keymap.svg
```
