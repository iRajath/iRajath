#!/usr/bin/env python3
"""Render the public GitHub contribution calendar; fail without changing the SVG on errors."""
from datetime import date
from html.parser import HTMLParser
from urllib.request import Request, urlopen

URL = 'https://github.com/users/iRajath/contributions'
COLORS = ['#1b2932', '#174f49', '#207b68', '#38b897', '#76e8c1']

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'td' and 'ContributionCalendar-day' in attrs.get('class', '').split():
            day, level = attrs.get('data-date'), attrs.get('data-level')
            if day and level is not None:
                date.fromisoformat(day)
                value = int(level)
                if not 0 <= value < len(COLORS):
                    raise ValueError('Unexpected contribution level')
                self.days[day] = value

request = Request(URL, headers={'User-Agent': 'iRajath-profile-activity/1.0'})
with urlopen(request, timeout=30) as response:
    parser = Calendar()
    parser.feed(response.read().decode('utf-8'))
days = sorted(parser.days.items())
if len(days) < 350:
    raise RuntimeError(f'Incomplete calendar ({len(days)} days); keeping previous SVG')
first = date.fromisoformat(days[0][0])
last = date.fromisoformat(days[-1][0])
if (date.today() - last).days > 2:
    raise RuntimeError('Stale calendar; keeping previous SVG')
start_dow = (first.weekday() + 1) % 7
weeks = ((last - first).days + start_dow) // 7 + 1
cell = min(13, 800 / weeks - 3)
step = cell + 3
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="860" height="182" viewBox="0 0 860 182">',
         '<rect x=".5" y=".5" width="859" height="181" rx="12" fill="#0d151e" stroke="#293847"/>',
         '<text x="28" y="29" fill="#6ee7c8" font-family="monospace" font-size="13">$ ./contributions</text>']
for day, level in days:
    offset = (date.fromisoformat(day) - first).days + start_dow
    week, weekday = divmod(offset, 7)
    x, y = 28 + week * step, 48 + weekday * step
    parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="3" fill="{COLORS[level]}"><title>{day}</title><animate attributeName="opacity" from="0.15" to="1" begin="{week * .012:.3f}s" dur=".35s" fill="freeze"/></rect>')
parts.append(f'<text x="28" y="169" fill="#8da1b2" font-family="monospace" font-size="11">PUBLIC CONTRIBUTIONS · {first.isoformat()} — {last.isoformat()}</text></svg>')
with open('activity.svg', 'w', encoding='utf-8') as output:
    output.write('\n'.join(parts) + '\n')
