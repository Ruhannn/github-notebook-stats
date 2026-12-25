"""Render self-contained GitHub images without reading generated output."""

from base64 import b64encode
from html import escape
from pathlib import Path
from string import Template
from zlib import crc32


TEMPLATES = Path(__file__).with_name('templates')
LIGHT = '#e6e7ed'
DARK = '#1a1b27'
GRAPHITE = '#24292e'
BLUE = '#70a5fd'
TEAL = '#38bdae'
VIOLET = '#bf91f3'
ORANGE = '#fb8c00'

THEMES = {
    'light': dict(paper=LIGHT, ink=GRAPHITE, label='#464646', pen=ORANGE, neutral=GRAPHITE),
    'dark': dict(paper=DARK, ink=BLUE, label=TEAL, pen=VIOLET, neutral=LIGHT),
}


def template(name):
    return Template((TEMPLATES / name).read_text(encoding='utf-8'))


def badge_ink(color):
    # Compare WCAG contrast against black and white using linear sRGB.
    def linear(channel):
        value = channel / 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    red, green, blue = map(linear, bytes.fromhex(color[1:]))
    luminance = 0.2126 * red + 0.7152 * green + 0.0722 * blue
    return '#000000' if (luminance + 0.05) / 0.05 >= 1.05 / (luminance + 0.05) else '#ffffff'


def badge_layout(labels, available, mobile):
    gap = 8 if mobile else 12
    size = 16 if mobile else 17
    rows = [[]]
    for label in labels:
        width = 18 + 7 * len(label) if mobile else 24 + 8 * len(label)
        row = rows[-1]
        # Start another row before phone labels would shrink below 15px.
        if mobile and row and (sum(row) + width) * 15 > (available - gap * len(row)) * size:
            rows.append([])
        rows[-1].append(width)

    for index, row in enumerate(rows):
        scale = (available - gap * (len(row) - 1)) / sum(row)
        if not mobile or len(row) == 1:
            scale = min(1, scale)
        x = 0
        for width in row:
            yield x, 96 + index * 40, width * scale, size * min(1, scale)
            x += width * scale + gap


def language_items(item, languages, labels, width, margin, mobile):
    if not labels:
        return '  <text x="50%" y="96" font-size="22">No language data</text>', 148

    available = width - 2 * margin
    bar_gap = 4
    bar_width = available - bar_gap * (len(labels) - 1)
    fragments = []
    bar_x = margin
    layout = badge_layout(labels, available, mobile)
    for (name, share, color), label, (x, y, badge_width, size) in zip(languages, labels, layout):
        if not color:
            # GitHub has no assigned color for some languages. Keep it stable across ranks.
            color = f'#{crc32(name.encode()) & 0xffffff:06x}'
        segment = bar_width * share
        fragments.append(item.substitute(
            name=escape(label), color=color,
            bar_x=f'{bar_x:.2f}', bar_width=f'{segment:.2f}',
            badge_x=f'{margin + x:.2f}', badge_y=y, width=f'{badge_width:.2f}',
            center=f'{badge_width / 2:.2f}', badge_ink=badge_ink(color),
            font_size=f'{size:.2f}',
        ))
        bar_x += segment + bar_gap
    return ''.join(fragments).rstrip(), y + 28 + 24


def render_cards(login, stats, languages):
    font = b64encode((TEMPLATES / 'patrick-hand.woff2').read_bytes()).decode('ascii')
    license_text = escape((TEMPLATES / 'OFL.txt').read_text(encoding='utf-8'))
    stats_card = template('stats.svg')
    language_card = template('top-langs.svg')
    item = template('language.svg')
    labels = [f'{name} {share:.2%}' for name, share, _ in languages]
    description = ('Top languages by code size: ' + ', '.join(labels)
                   if labels else 'No language data')

    for suffix, width, margin in [('', 840, 38), ('-mobile', 360, 16)]:
        mobile = bool(suffix)
        items, height = language_items(item, languages, labels, width, margin, mobile)
        for mode, theme in THEMES.items():
            yield f'stats{suffix}-{mode}.svg', stats_card.substitute(
                font=font, license=license_text, login=escape(login), **theme, **stats,
                width=width, center=width // 2, column=width // 3, half_column=width // 6,
                value_size=31 if mobile else 36, label_size=18 if mobile else 22,
                total_label='Contributions' if mobile else 'Total contributions',
            )
            yield f'top-langs{suffix}-{mode}.svg', language_card.substitute(
                font=font, license=license_text, **theme, description=escape(description),
                items=items, width=width, height=height, margin=margin,
            )
