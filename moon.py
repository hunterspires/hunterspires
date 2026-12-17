from datetime import datetime, timezone
from math import sin, radians
from pathlib import Path

COUNT = 48

def phase(now):
    """Approximate lunar elongation in turns, starting at new moon."""
    days = now.timestamp()/86400 - 10957.5
    d = radians(297.85019 + 12.19074912*days)
    m = radians(357.52911 + .98560028*days)
    a = radians(134.96340 + 13.06499295*days)
    f = radians(93.2721 + 13.22935024*days)
    delta = (6.289*sin(a) - 1.915*sin(m) + 1.274*sin(2*d-a)
             + .658*sin(2*d) + .214*sin(2*a) - .114*sin(2*f)
             + .059*sin(2*d-2*a) + .057*sin(2*d-m-a) + .053*sin(2*d+a))
    return ((d + radians(delta))/radians(360)) % 1

if __name__ == '__main__':
    p = phase(datetime.now(timezone.utc))
    index = round(COUNT*p) % COUNT
    name = f'waves/{index:02}.gif'
    if not Path(name).is_file():
        raise FileNotFoundError(name)
    label = ['New moon','Waxing crescent','First quarter','Waxing gibbous',
             'Full moon','Waning gibbous','Last quarter','Waning crescent'][{0:0,12:2,24:4,36:6}.get(index,1+2*(index//12))]
    Path('README.md').write_text(f'<img src="{name}" width="100%" alt="{label} over a shimmering digital ocean">\n')
