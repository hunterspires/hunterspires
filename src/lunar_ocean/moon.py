from datetime import datetime
from math import radians, sin

COUNT = 48


def phase(now: datetime) -> float:
    """Approximate lunar elongation in turns, starting at new moon."""
    if now.utcoffset() is None:
        raise ValueError("Pass a timezone-aware date")
    # Days since J2000.0, followed by mean angles and periodic corrections.
    days = now.timestamp() / 86400 - 10957.5
    elongation = radians(297.85019 + 12.19074912 * days)
    solar_anomaly = radians(357.52911 + 0.98560028 * days)
    lunar_anomaly = radians(134.96340 + 13.06499295 * days)
    latitude_argument = radians(93.2721 + 13.22935024 * days)
    delta = (
        6.289 * sin(lunar_anomaly)
        - 1.915 * sin(solar_anomaly)
        + 1.274 * sin(2 * elongation - lunar_anomaly)
        + 0.658 * sin(2 * elongation)
        + 0.214 * sin(2 * lunar_anomaly)
        - 0.114 * sin(2 * latitude_argument)
        + 0.059 * sin(2 * elongation - 2 * lunar_anomaly)
        + 0.057 * sin(2 * elongation - solar_anomaly - lunar_anomaly)
        + 0.053 * sin(2 * elongation + lunar_anomaly)
    )
    return ((elongation + radians(delta)) / radians(360)) % 1
