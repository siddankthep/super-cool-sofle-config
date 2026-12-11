#!/usr/bin/env python3
"""Sofle keymap helper.

  python3 scripts/keymap_tool.py format   # realign bindings + regenerate the comment table per layer
  python3 scripts/keymap_tool.py draw     # write docs/keymap.svg (all layers)
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEYMAP = ROOT / "config" / "sofle.keymap"
SVG_OUT = ROOT / "docs" / "keymap.svg"

# Sofle has 60 bindings. Grid: 14 columns = 6 left keys, left knob, right knob, 6 right keys.
# Rows 0-2: 12 keys (no knob columns). Row 3: 14 keys (knob presses in the middle).
# Row 4 (thumbs): 10 keys under columns 2..11.
ROW_COLS = [
    [0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13],
    [0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13],
    [0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13],
    list(range(14)),
    [2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
]
NCOLS = 14

KEY_LABELS = {
    **{f"N{i}": str(i) for i in range(10)},
    "ESC": "ESC", "TAB": "TAB", "BSPC": "BKSPC", "BACKSPACE": "BKSPC", "DEL": "DEL",
    "RET": "ENTER", "ENTER": "ENTER", "SPACE": "SPACE", "SPC": "SPACE",
    "LSHFT": "SHIFT", "RSHFT": "SHIFT", "LSHIFT": "SHIFT", "RSHIFT": "SHIFT",
    "LCTRL": "CTRL", "RCTRL": "CTRL", "LALT": "ALT", "RALT": "ALT",
    "LGUI": "GUI", "RGUI": "GUI", "LWIN": "GUI", "RWIN": "GUI", "LCMD": "GUI", "RCMD": "GUI",
    "GRAVE": "`", "MINUS": "-", "EQUAL": "=", "LBKT": "[", "RBKT": "]", "BSLH": "\\",
    "SEMI": ";", "SQT": "'", "COMMA": ",", "DOT": ".", "FSLH": "/",
    "EXCL": "!", "AT": "@", "HASH": "#", "DLLR": "$", "PRCNT": "%", "CARET": "^",
    "AMPS": "&", "ASTRK": "*", "LPAR": "(", "RPAR": ")", "PIPE": "|", "PLUS": "+",
    "LBRC": "{", "RBRC": "}", "COLON": ":", "TILDE": "~", "UNDER": "_", "DQT": '"',
    "LT": "<", "GT": ">", "QMARK": "?",
    "UP": "↑", "DOWN": "↓", "LEFT": "←", "RIGHT": "→",
    "PG_UP": "PGUP", "PG_DN": "PGDN", "HOME": "HOME", "END": "END", "INS": "INS",
    "PSCRN": "PSCR", "CLCK": "CAPS", "CAPS": "CAPS", "K_CMENU": "MENU",
    "K_UNDO": "UNDO", "K_CUT": "CUT", "K_COPY": "COPY", "K_PASTE": "PASTE",
    "C_MUTE": "MUTE", "C_VOL_UP": "VOL+", "C_VOL_DN": "VOL-",
    "C_PP": "PLAY", "C_NEXT": "NEXT", "C_PREV": "PREV",
}
MOD_FUNCS = {"LS": "SHIFT", "RS": "SHIFT", "LC": "CTRL", "RC": "CTRL",
             "LA": "ALT", "RA": "ALT", "LG": "GUI", "RG": "GUI"}
RGB_LABELS = {"RGB_TOG": "RGB ON/OFF", "RGB_HUI": "HUE+", "RGB_HUD": "HUE-",
              "RGB_SAI": "SAT+", "RGB_SAD": "SAT-", "RGB_BRI": "BRIGHT+", "RGB_BRD": "BRIGHT-",
              "RGB_EFF": "EFFECT+", "RGB_EFR": "EFFECT-", "RGB_SPI": "SPEED+", "RGB_SPD": "SPEED-"}
SHIFTED = {"N1": "!", "N2": "@", "N3": "#", "N4": "$", "N5": "%", "N6": "^", "N7": "&",
           "N8": "*", "N9": "(", "N0": ")", "BSLH": "|", "EQUAL": "+", "LBKT": "{",
           "RBKT": "}", "SEMI": ":", "GRAVE": "~", "MINUS": "_", "SQT": '"', "COMMA": "<",
           "DOT": ">", "FSLH": "?"}
MOD_KEYS = {"SHIFT", "CTRL", "ALT", "GUI"}


SHORTCUT_LABELS = {"LC(LS(C))": "TERM COPY", "LC(LS(V))": "TERM PASTE", "LC(LA(T))": "TERMINAL",
                   "LC(Z)": "UNDO", "LC(X)": "CUT", "LC(C)": "COPY", "LC(V)": "PASTE"}


def key_label(code):
    if code in SHORTCUT_LABELS:
        return SHORTCUT_LABELS[code]
    m = re.fullmatch(r"(\w\w)\((.+)\)", code)
    if m and m.group(1) in MOD_FUNCS:
        return MOD_FUNCS[m.group(1)] + "+" + key_label(m.group(2))
    if code in KEY_LABELS:
        return KEY_LABELS[code]
    return code


def binding_label(b):
    """Short human label for one binding, e.g. '&kp LG(SPACE)' -> 'GUI+SPACE'."""
    parts = b.split()
    beh, args = parts[0], parts[1:]
    if beh == "&kp":
        return key_label(args[0])
    if beh == "&sym":
        return SHIFTED.get(args[0], "SHIFT+" + key_label(args[0]))
    if beh in ("&trans", "&none"):
        return ""
    if beh in ("&mo", "&to", "&tog", "&sl"):
        return args[0] if beh == "&mo" else f"{beh[1:].upper()} {args[0]}"
    if beh == "&mt":
        return f"{key_label(args[1])}/{key_label(args[0])}"
    if beh == "&lt":
        return f"{key_label(args[1])}/{args[0]}"
    if beh == "&bt":
        if args[0] == "BT_SEL":
            return f"BT{int(args[1]) + 1}"
        return args[0].replace("BT_", "BT")
    if beh == "&rgb_ug":
        return RGB_LABELS.get(args[0], args[0])
    if beh == "&ext_power":
        return "EXTPWR"
    if beh == "&inc_dec_kp":
        return f"{key_label(args[0])} / {key_label(args[1])}"
    if beh == "&scroll_enc":
        return "SCROLL ↑ / ↓"
    if beh == "&hscroll_enc":
        return "SCROLL → / ←"
    if beh == "&bootloader":
        return "BOOT"
    if beh == "&sys_reset":
        return "RESET"
    return b.lstrip("&")


def split_bindings(text):
    return [t.strip() for t in re.split(r"\s+(?=&)", text.strip()) if t.strip()]


def to_grid(bindings):
    assert len(bindings) == sum(map(len, ROW_COLS)), f"expected 60 bindings, got {len(bindings)}"
    grid, i = [], 0
    for cols in ROW_COLS:
        row = [None] * NCOLS
        for c in cols:
            row[c] = bindings[i]
            i += 1
        grid.append(row)
    return grid


LAYER_RE = re.compile(r"(\n(\s*)(\w+)\s*\{\n)(.*?)(\n\s*bindings = <\n)(.*?)(\n\s*>;)", re.S)


def parse_layers(src):
    """Yield (name, display_name, bindings, sensor_bindings) for each layer in the keymap node."""
    body = src[src.index("compatible = \"zmk,keymap\""):]
    for m in LAYER_RE.finditer(body):
        name, pre, blk = m.group(3), m.group(4), m.group(6)
        rest = body[m.end():]
        nxt = re.search(r"\n\s*\w+\s*\{\n|\n\s*\};\s*\n\s*\};", rest)
        tail = rest[: nxt.start()] if nxt else rest
        dn = re.search(r'display-name = "([^"]*)"', pre + tail)
        sb = re.search(r"sensor-bindings = <(.*?)>;", tail)
        yield name, dn.group(1) if dn else name, split_bindings(blk), (
            re.findall(r"&\w+(?:\s+[^&\s]+)*", sb.group(1)) if sb else None)


# ---------------------------------------------------------------- format

def format_layer(bindings):
    grid = to_grid(bindings)
    labels = [[binding_label(b) if b else None for b in row] for row in grid]
    widths = [max([len(r[c]) for r in grid if r[c]] + [len(l[c]) for l in labels if l[c]] + [1])
              for c in range(NCOLS)]

    def line(cells, empty, fmt, prefix):
        last = max(c for c, cell in enumerate(cells) if cell is not None)
        out = prefix
        for c, cell in enumerate(cells[: last + 1]):
            out += fmt(cell, widths[c]) if cell is not None else empty(widths[c])
            if c == 6:            # gap between the two halves
                out += "  "
        return out

    def comment_row(row):
        row = [("PIPE" if t == "|" else t) if t is not None else None for t in row]
        return line(row, lambda w: " " * (w + 3), lambda t, w: f"| {t:<{w}} ", "// ") + "|"

    def code_row(row):
        return line(row, lambda w: " " * (w + 3), lambda t, w: f"  {t:<{w}} ", "   ").rstrip()

    comments = [comment_row(r) for r in labels]
    codes = [code_row(r) for r in grid]
    return comments, codes


def cmd_format():
    src = KEYMAP.read_text()
    out, pos = [], 0
    body_start = src.index("compatible = \"zmk,keymap\"")
    for m in LAYER_RE.finditer(src, body_start):
        head, indent, pre, bopen, blk, bclose = (m.group(1), m.group(2), m.group(4),
                                                 m.group(5), m.group(6), m.group(7))
        comments, codes = format_layer(split_bindings(blk))
        pre_kept = "\n".join(l for l in pre.split("\n") if not l.lstrip().startswith("//"))
        pre_kept = pre_kept.rstrip("\n")
        out.append(src[pos:m.start()])
        out.append(head + (pre_kept + "\n" if pre_kept.strip() else "")
                   + "\n".join(comments) + bopen + "\n".join(codes) + bclose)
        pos = m.end()
    out.append(src[pos:])
    KEYMAP.write_text("".join(out))
    print(f"formatted {KEYMAP}")


# ---------------------------------------------------------------- draw

U = 58          # key unit in px
PAD = 4
# per-column vertical stagger (key units) for the left half, col 0 = outer pinky
STAGGER = [0.45, 0.45, 0.2, 0.0, 0.15, 0.3]
HALF_GAP = 2.6  # units between the halves


def key_pos(r, c):
    """Top-left (x, y) in key units for grid cell (r, c)."""
    if r < 4 and c <= 5:
        return c, r + STAGGER[c]
    if r < 4 and c >= 8:
        rc = 13 - c
        return 6 + HALF_GAP + (5 - rc), r + STAGGER[rc]
    if r == 3 and c in (6, 7):            # knob presses
        return (6.1 if c == 6 else 6 + HALF_GAP - 1.1), 2.65
    # thumbs
    left = {2: 1.6, 3: 2.6, 4: 3.6, 5: 4.6, 6: 5.75}
    return left[c], 4.35 if c < 6 else 4.5


def mirror_thumb_x(c):
    left_x = {2: 1.6, 3: 2.6, 4: 3.6, 5: 4.6, 6: 5.75}
    mirror = {7: 6, 8: 5, 9: 4, 10: 3, 11: 2}[c]
    total_w = 12 + HALF_GAP
    return total_w - 1 - left_x[mirror]


def pos(r, c):
    if r == 4 and c >= 7:
        return mirror_thumb_x(c), (4.35 if c > 7 else 4.5)
    return key_pos(r, c)


def key_class(b):
    beh = b.split()[0]
    lab = binding_label(b)
    if beh == "&trans":
        return "trans"
    if beh == "&none":
        return "none"
    if beh in ("&mo", "&to", "&tog", "&sl", "&lt"):
        return "layer"
    if beh in ("&bt", "&rgb_ug", "&ext_power", "&bootloader", "&sys_reset"):
        return "sys"
    if beh == "&kp" and b.split()[1] in SHORTCUT_LABELS:
        return "mod"
    if lab in MOD_KEYS or ("+" in lab and len(lab) > 1 and not lab.startswith(("HUE", "SAT", "BRIGHT", "EFFECT", "SPEED"))):
        return "mod"
    return "key"


def wrap(label, maxc=8):
    if len(label) <= maxc:
        return [label]
    if "+" in label:
        a, b = label.split("+", 1)
        return [a + "+", b]
    if " " in label:
        a, b = label.split(" ", 1)
        return [a, b]
    if "_" in label:
        a, b = label.split("_", 1)
        return [a, b]
    return [label[:maxc], label[maxc:]]


def draw_layer(name, bindings, sensors, y0, src_note):
    grid = to_grid(bindings)
    parts = [f'<text class="title" x="{PAD}" y="{y0 + 22}">{html.escape(name)}</text>']
    top = y0 + 36
    for r, row in enumerate(grid):
        for c, b in enumerate(row):
            if b is None:
                continue
            x, y = pos(r, c)
            px, py = PAD + x * U, top + y * U
            cls = key_class(b)
            label = binding_label(b)
            knob = r == 3 and c in (6, 7)
            if knob:
                cx, cy, rad = px + U * 0.5, py + U * 0.5, U * 0.5 - 2
                parts.append(f'<circle class="k {cls}" cx="{cx}" cy="{cy}" r="{rad}"/>')
            else:
                parts.append(f'<rect class="k {cls}" x="{px + 2}" y="{py + 2}" '
                             f'width="{U - 4}" height="{U - 4}" rx="7"/>')
            if cls == "trans":
                label = "▽"
            lines = wrap(label)
            fs = 18 if max(map(len, lines)) == 1 else 13 if max(map(len, lines)) <= 5 else 11 if max(map(len, lines)) <= 7 else 9
            for i, ln in enumerate(lines):
                ty = py + U / 2 + (i - (len(lines) - 1) / 2) * (fs + 2) + fs * 0.35
                parts.append(f'<text class="l {cls}" x="{px + U / 2}" y="{ty}" '
                             f'font-size="{fs}">{html.escape(ln)}</text>')
    # knob rotation labels
    if sensors:
        for side, b in zip(("left", "right"), sensors):
            lab = binding_label(b)
            cw, ccw = [s.strip() for s in lab.split("/")] if "/" in lab else (lab, "")
            if b.startswith("&scroll_enc"):
                cw, ccw = "SCROLL ↑", "SCROLL ↓"
            if b.startswith("&hscroll_enc"):
                cw, ccw = "SCROLL →", "SCROLL ←"
            x = PAD + (6.6 if side == "left" else 6 + HALF_GAP - 0.6) * U
            parts.append(f'<text class="knob" x="{x}" y="{top + 1.15 * U}">↻ {html.escape(cw)}</text>')
            parts.append(f'<text class="knob" x="{x}" y="{top + 1.15 * U + 16}">↺ {html.escape(ccw)}</text>')
    else:
        x = PAD + (6 + HALF_GAP / 2) * U
        parts.append(f'<text class="knob dim" x="{x}" y="{top + 1.15 * U}">knobs: same as</text>')
        parts.append(f'<text class="knob dim" x="{x}" y="{top + 1.15 * U + 16}">{src_note}</text>')
    return parts


def cmd_draw():
    layers = list(parse_layers(KEYMAP.read_text()))
    layer_h = 5.6 * U + 44
    width = PAD * 2 + (12 + HALF_GAP) * U
    height = layer_h * len(layers) + 40
    body, last_sensor_layer = [], None
    for i, (name, dn, b, s) in enumerate(layers):
        body += draw_layer(dn.upper(), b, s, i * layer_h, f"{last_sensor_layer} layer")
        if s:
            last_sensor_layer = dn
    legend_y = height - 14
    css = """
    .title{font:700 17px system-ui,sans-serif;fill:#1f2328}
    .k{stroke:#8c959f;stroke-width:1.2}
    .k.key{fill:#ffffff}.k.mod{fill:#ddf4ff}.k.layer{fill:#fff1c2}.k.sys{fill:#e8e1fb}
    .k.trans{fill:#f6f8fa;stroke:#d0d7de}.k.none{fill:#f6f8fa;stroke:#d0d7de;stroke-dasharray:3 3}
    .l{font-family:system-ui,sans-serif;font-weight:600;text-anchor:middle;fill:#1f2328}
    .l.trans{fill:#afb8c1}
    .knob{font:600 12px system-ui,sans-serif;text-anchor:middle;fill:#57606a}
    .knob.dim{fill:#8c959f;font-weight:400}
    .lg{font:12px system-ui,sans-serif;fill:#57606a}
    """
    legend = [("key", "key"), ("mod", "modifier / shortcut"), ("layer", "layer key"),
              ("sys", "bluetooth / RGB"), ("trans", "▽ = same as layer below"), ("none", "does nothing")]
    lx = PAD
    for cls, txt in legend:
        body.append(f'<rect class="k {cls}" x="{lx}" y="{legend_y - 11}" width="14" height="14" rx="3"/>')
        body.append(f'<text class="lg" x="{lx + 20}" y="{legend_y}">{html.escape(txt)}</text>')
        lx += 30 + 7 * len(txt)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
           f'viewBox="0 0 {width} {height}"><style>{css}</style>'
           f'<rect width="100%" height="100%" fill="#ffffff"/>' + "".join(body) + "</svg>\n")
    SVG_OUT.parent.mkdir(exist_ok=True)
    SVG_OUT.write_text(svg)
    print(f"wrote {SVG_OUT}")


if __name__ == "__main__":
    {"format": cmd_format, "draw": cmd_draw}[sys.argv[1] if len(sys.argv) > 1 else "draw"]()
