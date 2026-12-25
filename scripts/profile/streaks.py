"""Calculate daily streaks across GitHub's yearly contribution calendars."""

from datetime import date, timedelta


CALENDAR = """
query($login: String!, $start: DateTime!, $end: DateTime!) {
  user(login: $login) {
    createdAt
    contributionsCollection(from: $start, to: $end) {
      contributionYears
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


def yearly_calendar(github, year):
    return github.user(
        CALENDAR, start=f'{year}-01-01T00:00:00Z', end=f'{year}-12-31T23:59:59Z'
    )


def active_days(github, current_year):
    latest = yearly_calendar(github, current_year)
    created = int(latest['createdAt'][:4])
    years = list(range(max(created, 2005), current_year + 1))

    # github-readme-streak-stats also includes the earliest pre-Git backdate.
    earliest = min(latest['contributionsCollection']['contributionYears'], default=created)
    if earliest < 2005:
        years.insert(0, earliest)

    for year in years:
        user = latest if year == current_year else yearly_calendar(github, year)
        calendar = user['contributionsCollection']['contributionCalendar']
        for week in calendar['weeks']:
            for day in week['contributionDays']:
                if day['contributionCount']:
                    yield date.fromisoformat(day['date']), day['contributionCount']


def calculate(days, today):
    total = current = longest = 0
    previous = None
    one_day = timedelta(days=1)
    # GitHub may already credit the next date for contributors ahead of UTC.
    tomorrow = today + one_day
    for day, count in days:
        if day > tomorrow:
            break
        total += count
        current = current + 1 if previous == day - one_day else 1
        longest = max(longest, current)
        previous = day

    # An unfinished day doesn't break yesterday's streak.
    if previous is None or previous < today - one_day:
        current = 0
    return {'total': f'{total:,}', 'current': f'{current}d', 'longest': f'{longest}d'}
