"""
chart_style.py - the newspaper look shared by the three charts
==============================================================

The charts rebuild three Financial Times charts for Belgium, so they are drawn in a similar
newspaper style (cream background, reds for pensions and older people, blues for the rest).
Every chart script imports this file, so a change here (a colour, the background, the font)
changes all charts at once. Nothing in here knows about pensions: it only draws.

WHAT IS IN HERE
---------------
  Colours and fonts        BACKGROUND, INK, the reds and blues, FONTS
  Text                     header() title + subtitle, with {name:words} coloured in that name's colour
                           footer() notes and source at the bottom
                           legend_row() a row of coloured squares with labels (for stacked areas, bars)
  Axes                     plot_area() where the chart goes, style_axes() gridlines and ticks
  Lines                    line_chart() the standard chart: one line per column, labelled at the end
                           label_line_ends(), draw_breaks()
  Small panels             small_multiples() one small chart per column
  Saving                   save() PNG + PDF, save_table() CSV with the numbers behind the chart

Positions on the figure are in "figure coordinates": 0 = left/bottom edge, 1 = right/top edge.
"""

import logging
import re
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")                         # draw straight to files; no window needed
import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.ticker import FuncFormatter

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)   # no "font not found" noise


# =============================================================================================
# COLOURS AND FONTS
# =============================================================================================

BACKGROUND = "#FFF1E5"     # warm cream, like the FT; use "white" for a paper
INK = "#33302E"            # main text
INK_SOFT = "#66605C"       # subtitles, axis numbers, notes
GRID = "#E3D5C8"           # horizontal gridlines
OTHERS_GREY = "#D3C4B7"    # lines in the background (e.g. the other groups in small panels)
FONTS = ["Helvetica Neue", "Helvetica", "Arial", "Liberation Sans", "DejaVu Sans"]  # first one found is used
FORMATS = ["png", "pdf"]   # each chart is saved in these formats
OUTPUT_DIR = Path(__file__).resolve().parent / "output"   # each chart gets a subfolder in here

# The FT convention: older people and pensions in reds, younger people and everything else in blues.
RED, RED_DARK, RED_LIGHT = "#CE2D3F", "#8E0E2B", "#E0475A"
BLUE, BLUE_DARK, BLUE_MID, BLUE_LIGHT = "#1E88D0", "#0A2F66", "#1559A8", "#5BB6EA"
GREY = "#8C8279"           # a neutral line (e.g. taxes)
BEIGE = "#D9CABD"          # a neutral fill (e.g. "the rest" in a bar)

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": FONTS,
    "pdf.fonttype": 42,              # keep text editable in the PDF
    "axes.unicode_minus": False,
})


def readable(colour, min_contrast=3.0):
    """A colour for *text*: the same colour, darkened step by step until it is easy to read on
    the background (contrast at least 3:1). Pale line colours stay pale; their labels don't."""
    def luminance(rgb):
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    rgb, bg = list(to_rgb(colour)), luminance(to_rgb(BACKGROUND))
    for _ in range(20):
        lum = luminance(rgb)
        if (max(lum, bg) + 0.05) / (min(lum, bg) + 0.05) >= min_contrast:
            break
        rgb = [c * 0.9 for c in rgb]
    return tuple(rgb)


# =============================================================================================
# TEXT: TITLE, SUBTITLE, NOTES, LEGEND
# =============================================================================================

def new_figure(width=8, height=6.6):
    """Blank figure (size in inches) in the background colour, with the short dark bar top left."""
    fig = plt.figure(figsize=(width, height), facecolor=BACKGROUND)
    fig.add_artist(plt.Line2D([0.03, 0.11], [0.985, 0.985], color=INK, lw=4,
                              transform=fig.transFigure, solid_capstyle="butt"))
    return fig


def rich_text(fig, x, y, text, size, colours=None, colour=INK, line_spacing=1.3):
    """Write text starting at (x, y). Parts written as {name:words} are drawn in colours[name].
    \\n starts a new line. Returns the y of the next line, so text can be stacked."""
    colours = colours or {}
    renderer = fig.canvas.get_renderer()
    for line in text.split("\n"):
        x_now = x
        # split "a {65+:b} c" into pieces: ("a ", ink), ("b", red), (" c", ink)
        for plain, name, words in re.findall(r"([^{]+)|\{([^:{}]+):([^{}]+)\}", line):
            piece, piece_colour = (plain, colour) if plain else (words, readable(colours[name]))
            t = fig.text(x_now, y, piece, fontsize=size, color=piece_colour, va="baseline")
            x_now += t.get_window_extent(renderer).width / fig.bbox.width
        y -= size * line_spacing / 72 / fig.get_figheight()
    return y


def header(fig, title, subtitle, colours=None):
    """Title (15.5 pt) and subtitle (11 pt, grey). Returns the y just below them.
    The title starts 0.42 inch below the top edge, whatever the figure's height."""
    y = rich_text(fig, 0.03, 1 - 0.42 / fig.get_figheight(), title, size=15.5, colours=colours)
    return rich_text(fig, 0.03, y - 0.005, subtitle, size=11, colours=colours, colour=INK_SOFT)


def footer(fig, note, source, width_chars=125, size=8.5):
    """Notes and source, bottom left, wrapped to the figure width.
    Returns the y of the top of this text, so the chart can start just above it."""
    lines = (textwrap.wrap(note, width_chars) if note else []) + textwrap.wrap(source, width_chars)
    fig.text(0.03, 0.02, "\n".join(lines), fontsize=size, color=INK_SOFT, va="bottom", linespacing=1.4)
    return 0.02 + len(lines) * size * 1.4 / 72 / fig.get_figheight()


def legend_row(fig, x, y, items, size=10.5):
    """A row of small coloured squares, each followed by its label: items = [(label, colour), ...].
    Returns the y just below the row."""
    renderer = fig.canvas.get_renderer()
    box = size / 72 / fig.get_figheight() * 0.85          # square side, in figure height units
    box_w = box * fig.get_figheight() / fig.get_figwidth()
    for label, colour in items:
        fig.add_artist(plt.Rectangle((x, y - box * 0.1), box_w, box, color=colour,
                                     transform=fig.transFigure))
        t = fig.text(x + box_w * 1.4, y, label, fontsize=size, color=INK, va="baseline")
        x += box_w * 1.4 + t.get_window_extent(renderer).width / fig.bbox.width + 0.02
    return y - size * 1.6 / 72 / fig.get_figheight()


# =============================================================================================
# AXES
# =============================================================================================

def plot_area(fig, top, bottom, left=0.07, right=0.845):
    """Add the chart area between `bottom` and `top` (figure coordinates). The space to the
    right of `right` is kept free for the labels at the ends of the lines."""
    return fig.add_axes([left, bottom, right - left, top - bottom])


def style_axes(ax, x_range, y_range, y_step, x_step=None, tick_size=10, y_format="{:g}"):
    """Light horizontal gridlines, no box, a dark line at zero (if zero is on the axis),
    years every 5 or 10. y_format turns a number into its label, e.g. "{:+g}" shows +2."""
    ax.set_facecolor(BACKGROUND)
    for side in ["top", "right", "left", "bottom"]:
        ax.spines[side].set_visible(False)
    y_min, y_max = y_range
    ax.set_ylim(y_min, y_max)
    first_tick = y_step * -(-y_min // y_step)              # first multiple of y_step >= y_min
    ticks, tick = [], first_tick
    while tick <= y_max + 1e-9:
        ticks.append(round(tick, 6))
        tick += y_step
    ax.set_yticks(ticks)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: y_format.format(round(v, 6))))
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    if y_min <= 0 <= y_max:
        ax.axhline(0, color=INK, lw=1, zorder=2)
    else:                                                  # no zero on the axis: a baseline at the bottom
        ax.axhline(y_min, color=INK, lw=1, zorder=2)
    first, last = x_range
    x_step = x_step or (5 if last - first <= 35 else 10)
    ax.set_xlim(first - 0.5, last + 0.5)
    ax.set_xticks([y for y in range(int(first), int(last) + 1) if y % x_step == 0])
    ax.tick_params(axis="y", length=0, labelsize=tick_size, colors=INK_SOFT, pad=4)
    ax.tick_params(axis="x", length=4, color=INK, labelsize=tick_size, colors=INK_SOFT)


def nice_range(values, step, include_zero=True):
    """Axis limits: the multiples of `step` just below the lowest and above the highest value."""
    low, high = values.min().min(), values.max().max()
    if include_zero:
        low, high = min(low, 0), max(high, 0)
    return step * (low // step), step * (high // step + 1)


def draw_breaks(ax, years, labels=None, size=8, labelled=True):
    """Dotted vertical line just before each year in `years` (a break in a data series),
    with a small grey label at the top, taken from `labels` (a dict year -> text)."""
    labels = labels or {}
    for year in years:
        ax.axvline(year - 0.5, color=INK_SOFT, lw=0.8, ls=(0, (1.5, 2.5)), zorder=1)
        if labelled:
            ax.text(year - 0.2, ax.get_ylim()[1], labels.get(year, "Series\nbreak"),
                    fontsize=size, color=INK_SOFT, va="top", ha="left", linespacing=1.1)


# =============================================================================================
# LINES
# =============================================================================================

def label_line_ends(ax, values, colours, size=11):
    """Each column's name just right of where its line ends, nudged apart so labels don't overlap.
    When a label had to move away from its line, a thin connector joins the two."""
    ends = []
    for name in values.columns:
        last = values[name].last_valid_index()
        if last is not None:
            ends.append([values.at[last, name], last, name])
    ends.sort()                                             # bottom to top
    axis_height_pts = ax.get_window_extent().height * 72 / ax.figure.dpi
    gap = size * 1.15 * (ax.get_ylim()[1] - ax.get_ylim()[0]) / axis_height_pts   # one text line
    positions = [e[0] for e in ends]
    lines = [str(e[2]).count("\n") + 1 for e in ends]       # a label can take two lines
    space = [gap * (lines[i - 1] + lines[i]) / 2 for i in range(len(ends))]   # space[i]: label i-1 to i
    for i in range(1, len(positions)):                     # push up any label too close below
        positions[i] = max(positions[i], positions[i - 1] + space[i])
    for i in range(len(positions) - 2, -1, -1):            # then pull back down from the top
        positions[i] = min(positions[i], positions[i + 1] - space[i + 1])
    for (value, year, name), y in zip(ends, positions):
        moved = abs(y - value) > gap * 0.2
        if moved:
            ax.plot([year + 0.3, year + 1.2, year + 1.6], [value, y, y],
                    color=colours[name], lw=0.9, clip_on=False, zorder=3)
        ax.text(year + (1.8 if moved else 0.6), y, name, color=readable(colours[name]),
                fontsize=size, va="center", ha="left", fontweight="bold", clip_on=False)


def line_chart(values, colours, title, subtitle, note, source, y_step=5, y_range=None,
               y_format="{:g}", breaks=(), break_labels=None, markers=False, label_ends=True,
               x_range=None, size=(8, 6.6)):
    """The standard chart: one line per column of `values` (rows = years), labelled at the end.

    values    a table with one row per year and one column per line (column name = label)
    colours   dict: column name -> colour (also used for {name:words} in the title)
    breaks    years where the series break: a dotted line is drawn just before each
    markers   True puts a dot on every data point (for surveys with few years)
    Returns (fig, ax) so the chart script can add things before saving.
    A missing year (NaN) leaves a gap in the line.
    """
    fig = new_figure(*size)
    top = header(fig, title, subtitle, colours)
    bottom = footer(fig, note, source) + 0.065             # room for the years under the axis
    ax = plot_area(fig, top - 0.015, bottom)
    years = list(values.dropna(how="all").index)
    style_axes(ax, x_range or (min(years), max(years)), y_range or nice_range(values, y_step),
               y_step, y_format=y_format)
    draw_breaks(ax, breaks, break_labels)
    for name in values.columns:
        ax.plot(values.index, values[name], color=colours[name], lw=2.4, zorder=3,
                solid_capstyle="round", solid_joinstyle="round",
                marker="o" if markers else None, markersize=5)
    if label_ends:
        label_line_ends(ax, values, colours)
    return fig, ax


# =============================================================================================
# SMALL PANELS
# =============================================================================================

def small_multiples(values, colours, title, subtitle, note, source, y_step=5, breaks=(),
                    n_cols=3, value_format="{:.1f}"):
    """One small chart per column of `values`: that column in colour, the others in grey
    behind it, and its latest value at the end. All panels share the same scales."""
    n_rows = -(-len(values.columns) // n_cols)                # rounds up
    fig = new_figure(9, 2.9 * n_rows + 2.0)
    top = header(fig, title, subtitle, colours)
    notes_top = footer(fig, note, source, width_chars=140)
    area_top, area_bottom, left, right = top + 0.01, notes_top + 0.02, 0.06, 0.985
    cell_h, cell_w = (area_top - area_bottom) / n_rows, (right - left) / n_cols
    room_title, room_years = 0.05, 0.04                      # inside each cell
    years = list(values.dropna(how="all").index)
    y_range = nice_range(values, y_step)
    for i, name in enumerate(values.columns):
        row, col = divmod(i, n_cols)
        ax = fig.add_axes([left + col * cell_w + 0.012,
                           area_top - (row + 1) * cell_h + room_years,
                           cell_w - 0.035,
                           cell_h - room_years - room_title])
        style_axes(ax, (min(years), max(years)), y_range, y_step, tick_size=9)
        if col > 0:
            ax.set_yticklabels([])
        draw_breaks(ax, breaks, labelled=False)
        for other in values.columns:
            if other != name:
                ax.plot(values.index, values[other], color=OTHERS_GREY, lw=1.2, zorder=2)
        ax.plot(values.index, values[name], color=colours[name], lw=2.4, solid_capstyle="round", zorder=3)
        ax.set_title(name, loc="left", fontsize=12, fontweight="bold", color=readable(colours[name]), pad=6)
        last = values[name].last_valid_index()
        ax.text(last + 0.6, values.at[last, name], value_format.format(values.at[last, name]),
                color=readable(colours[name]), fontsize=9, va="center", clip_on=False)
    return fig


# =============================================================================================
# SAVING
# =============================================================================================

def save(fig, folder, name):
    """Save the figure as folder/name.png and folder/name.pdf (see FORMATS)."""
    folder.mkdir(parents=True, exist_ok=True)
    for fmt in FORMATS:
        # no creation date in the PDF, so the same numbers always give the same file (no
        # changes for git to show when nothing changed)
        metadata = {"CreationDate": None} if fmt == "pdf" else None
        fig.savefig(folder / f"{name}.{fmt}", dpi=200, facecolor=BACKGROUND, metadata=metadata)
    plt.close(fig)
    print(f"  saved {folder.name}/{name}." + " / .".join(FORMATS))


def save_table(table, folder, name, flags=None):
    """Save the numbers behind a chart as CSV. If `flags` (same shape) is given, each column gets
    a "<column> flag" column next to it with Eurostat's flags (b = break in series, p = provisional)."""
    folder.mkdir(parents=True, exist_ok=True)
    out = table.round(3).copy()
    if flags is not None:
        for col in table.columns:
            if col in flags.columns:
                out[f"{col} flag"] = flags[col]
    out.to_csv(folder / f"{name}.csv", encoding="utf-8-sig")     # utf-8-sig: Excel opens it cleanly
    print(f"  saved {folder.name}/{name}.csv")
