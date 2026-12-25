"""Generate desktop and mobile cards with python3 -m scripts.profile."""

import os
from datetime import datetime, timezone
from pathlib import Path

from .github import GitHub
from .languages import top_languages
from .render import render_cards
from .streaks import active_days, calculate


def output_directory():
    workspace = Path(os.getenv('GITHUB_WORKSPACE', Path(__file__).resolve().parents[2])).resolve()
    output = (workspace / os.getenv('PROFILE_OUTPUT_DIR', 'profile')).resolve()
    if not output.is_relative_to(workspace):
        raise ValueError('output-dir must be inside the workspace')
    return output


def main():
    output = output_directory()
    github = GitHub()
    hidden = os.getenv('PROFILE_HIDE', '').split(',')
    today = datetime.now(timezone.utc).date()
    stats = calculate(active_days(github, today.year), today)
    languages = top_languages(github, hidden)
    output.mkdir(parents=True, exist_ok=True)
    for filename, svg in render_cards(github.login, stats, languages):
        target = output / filename
        if target.is_symlink():
            raise ValueError(f'Refusing to overwrite symlink: {target}')
        target.write_text(svg, encoding='utf-8')


if __name__ == '__main__':
    main()
