"""Matplotlib style for figures placed on DSBA-template slides.

Draw a figure at the size of the box it fills on the slide (inches). Then one point in the figure is one
point on the slide, and the 9pt deck minimum holds for every label. Call tight_layout() before saving;
save_png() does not crop, so the PNG keeps the box size.

    from figure_style import slide_figure, save_png, PALETTE
    fig, ax = slide_figure(11.9, 4.9)
    ...
    fig.tight_layout()
    png = save_png(fig, work_dir / 'fig_composition.png')
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

NAVY, INK, SUB, GRID = '#163866', '#242B35', '#5F6B7A', '#E3E8EF'
# Series colors in order. The deck uses navy for emphasis, so the palette has no orange or red.
PALETTE = ['#163866', '#5B9BD5', '#8A94A6', '#2F5F9E', '#A9B2C0', '#C9D1DC']
FONT_CANDIDATES = ('NanumSquareOTF_ac', 'NanumSquare', 'Noto Sans CJK KR', 'Noto Sans CJK JP', 'DejaVu Sans')


FONT_GLOBS = ('/usr/share/fonts/**/Nanum*.ttf', '/usr/share/fonts/**/Nanum*.otf', '~/.fonts/**/Nanum*.*',
              '~/.local/share/fonts/**/Nanum*.*', '/usr/share/fonts/**/NotoSansCJK-*.ttc')


def register_fonts() -> None:
    """Add NanumSquare / Noto Sans CJK files to matplotlib even if its font cache missed them.
    Without this, a host that has the fonts still falls back to DejaVu Sans and Korean shows as boxes.
    Note: a Noto CJK .ttc registers under the family name 'Noto Sans CJK JP' (it still has Hangul)."""
    import glob, os
    known = {f.fname for f in font_manager.fontManager.ttflist}
    for pattern in FONT_GLOBS:
        for path in glob.glob(os.path.expanduser(pattern), recursive=True):
            if path not in known:
                try:
                    font_manager.fontManager.addfont(path)
                except Exception:  # unreadable font file
                    pass


def font_family() -> str:
    """First installed font from FONT_CANDIDATES. The render image has NanumSquare; a bare host may not."""
    register_fonts()
    installed = {f.name for f in font_manager.fontManager.ttflist}
    return next((f for f in FONT_CANDIDATES if f in installed), 'DejaVu Sans')


def apply_style() -> str:
    family = font_family()
    plt.rcParams.update({
        'font.family': family, 'font.size': 11, 'axes.unicode_minus': False,
        'text.color': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK,
        'axes.edgecolor': SUB, 'axes.spines.top': False, 'axes.spines.right': False,
        'axes.titlesize': 13, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.titlecolor': NAVY,
        'axes.prop_cycle': matplotlib.cycler(color=PALETTE),
        'legend.frameon': False, 'savefig.facecolor': 'white',
    })
    return family


def slide_figure(width_in: float, height_in: float, nrows: int = 1, ncols: int = 1, **kw):
    """Figure sized to the slide box it will fill. Returns (fig, ax) or (fig, axes) like plt.subplots."""
    apply_style()
    return plt.subplots(nrows, ncols, figsize=(width_in, height_in), dpi=200, **kw)


def label_colors(ax, tick=SUB, label=INK) -> None:
    """Color tick marks and tick labels separately. ax.tick_params(colors=...) recolors the labels too,
    which turns category names grey; use color= for ticks and labelcolor= for text."""
    ax.tick_params(axis='both', color=tick, labelcolor=label)


def grid_y(ax) -> None:
    ax.grid(axis='y', color=GRID, linewidth=.8)
    ax.set_axisbelow(True)


def save_png(fig, path, dpi: int = 200) -> Path:
    """Save a white-background PNG and close the figure."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=dpi, facecolor='white')
    plt.close(fig)
    return path
