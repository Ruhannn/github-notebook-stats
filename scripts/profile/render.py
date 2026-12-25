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


def language_items(item, languages, labels):
    if not labels:
        return '  <text x="420" y="115" font-size="22">No language data</text>'

    margin = 38
    content_width = 840 - 2 * margin
    bar_gap, badge_gap = 4, 12
    gaps = len(labels) - 1
    bar_width = content_width - bar_gap * gaps
    widths = [24 + 8 * len(label) for label in labels]
    scale = min(1, (content_width - badge_gap * gaps) / sum(widths))

    fragments = []
    bar_x = badge_x = margin
    for (name, share, color), label, width in zip(languages, labels, widths):
        if not color:
            # GitHub has no assigned color for some languages. Keep it stable across ranks.
            color = f'#{crc32(name.encode()) & 0xffffff:06x}'
        segment = bar_width * share
        width *= scale
        fragments.append(item.substitute(
            name=escape(label), color=color,
            bar_x=f'{bar_x:.2f}', bar_width=f'{segment:.2f}',
            badge_x=f'{badge_x:.2f}', width=f'{width:.2f}', center=f'{width / 2:.2f}',
            badge_ink=badge_ink(color),
            font_size=f'{19 * scale:.2f}',
        ))
        bar_x += segment + bar_gap
        badge_x += width + badge_gap
    return ''.join(fragments).rstrip()


def render_cards(login, stats, languages):
    font = b64encode((TEMPLATES / 'patrick-hand.woff2').read_bytes()).decode('ascii')
    license_text = escape((TEMPLATES / 'OFL.txt').read_text(encoding='utf-8'))
    stats_card = template('stats.svg')
    language_card = template('top-langs.svg')
    item = template('language.svg')
    labels = [f'{name} {share:.2%}' for name, share, _ in languages]
    items = language_items(item, languages, labels)
    description = ('Top languages by code size: ' + ', '.join(labels)
                   if labels else 'No language data')

    for mode, theme in THEMES.items():
        yield f'stats-{mode}.svg', stats_card.substitute(
            font=font, license=license_text, login=escape(login), **theme, **stats
        )
        yield f'top-langs-{mode}.svg', language_card.substitute(
            font=font, license=license_text, **theme, description=escape(description),
            items=items,
        )
