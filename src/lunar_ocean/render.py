# Lunar Ocean by @hunterspires
"""Procedural pixel art. All coordinates are in the final image grid."""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

WIDTH, HEIGHT, HORIZON = 704, 256, 154
FRAME_COUNT = 32


def rgb(a):
    return Image.fromarray(np.uint8(np.clip(a, 0, 255)))


def ramp(values, stops, colors):
    return np.stack([np.interp(values, stops, c) for c in zip(*colors)], -1)


def waves(time: float):
    """Return ocean color and the separate moonlight layer at a loop angle in radians."""
    # Log spacing packs more wave crests into the pixels near the horizon.
    row, offset = np.mgrid[: HEIGHT - HORIZON, :WIDTH]
    depth = row / (HEIGHT - HORIZON)
    offset = offset - WIDTH / 2
    base = ramp(
        depth,
        [0, 0.035, 0.12, 0.29, 0.48, 0.74, 1],
        [
            (16, 56, 100),
            (23, 70, 119),
            (16, 103, 143),
            (3, 119, 143),
            (1, 99, 118),
            (2, 60, 84),
            (2, 24, 51),
        ],
    )
    base *= (1 - 0.31 * (offset / 352) ** 2)[..., None]

    distance = 76 * np.log(1 + row / 8)
    lateral = offset / (1 + row * 0.032)
    swell = np.sin(
        distance * 0.71
        + 1.65 * np.sin(0.124 * lateral + distance * 0.03 + time)
        - 2 * time
    )
    ripples = np.sin(
        distance * 1.19
        + 0.16 * lateral
        - 3 * time
        + 1.4 * np.cos(0.18 * lateral - distance * 0.21 + time)
    )
    drift = np.sin(
        distance * 0.33 - lateral * 0.095 - time + np.sin(lateral * 0.16 + time)
    )
    slope = (
        0.46 * swell
        + 0.32 * ripples
        + 0.22 * drift
        + 0.14 * np.cos(lateral * 0.5 + distance * 0.4 - time)
    )
    ocean = (
        base
        * (
            0.47
            + 0.34 * (slope > -0.38)
            + 0.29 * (slope > -0.04)
            + 0.24 * (slope > 0.24)
        )[..., None]
    )
    ocean += ((slope > 0.52) * (0.78 - 0.29 * depth))[..., None] * [33, 79, 62]
    ocean += ((slope > 0.81) * (0.95 - 0.55 * depth))[..., None] * [58, 62, 56]
    dusk = np.exp(-depth * 9) * (0.18 + 0.35 * (slope > 0.04) + 0.43 * (slope > 0.34))
    ocean += dusk[..., None] * [226, 92, 73]
    shine = np.exp(-((offset / (24 + 57 * depth + 10 * drift)) ** 2))
    glint = shine * (
        0.08 + 0.24 * (slope > -0.15) + 0.52 * (slope > 0.18) + 0.63 * (slope > 0.43)
    )
    return ocean, glint[..., None] * (1 - 0.45 * depth[..., None]) * [203, 222, 225]


def night_sky(phase: float):
    """Build a repeatable star field and shade a sphere from the solar direction."""
    rng = np.random.default_rng(417)
    y, x = np.mgrid[:HORIZON, :WIDTH]
    centered_x = x - WIDTH / 2
    radius = np.hypot(centered_x, y - 76)
    sky = ramp(
        y,
        [0, 57, 96, 118, 134, 146, 153],
        [
            (2, 6, 27),
            (8, 23, 66),
            (24, 68, 134),
            (67, 117, 177),
            (157, 142, 191),
            (253, 162, 159),
            (255, 211, 161),
        ],
    )
    sky *= (1 - (0.36 - 0.29 * (y / HORIZON) ** 2) * (centered_x / 352) ** 2)[..., None]

    def field(w, h):
        return np.asarray(
            Image.fromarray(rng.normal(size=(h, w)).astype("f")).resize(
                (WIDTH, HORIZON), Image.Resampling.BICUBIC
            )
        )

    dust = sum(field(10 * i, 3 * i) / i**0.45 for i in (1, 2, 4, 8, 16, 32))
    sky += (
        np.exp(-(((y - 78 + 0.36 * centered_x + 8 * dust) / 31) ** 2))[..., None]
        * np.maximum(0.55 + dust[..., None] * 0.32, 0)
        * [16, 18, 40]
    )
    sky += rng.normal(0, 0.7, (HORIZON, WIDTH, 1))
    for _ in range(1260):
        u, v = rng.integers(WIDTH), rng.integers(135)
        sky[v, u] += rng.power(0.54) * np.array([155, 190, 204]) * (1 - v / 180)
    clouds = field(11, 39) + 0.6 * field(33, 60) + 0.35 * field(80, 94)
    density = clouds + abs(centered_x) / 330 - ((y - 120) / 18) ** 2
    for thresh, col in [
        (1.22, [126, 119, 176]),
        (1.45, [68, 79, 148]),
        (2.05, [42, 56, 121]),
    ]:
        mask = (density > thresh) & (y < 144)
        sky[mask] = np.array(col) + np.maximum(0, y[mask, None] - 113) * [4.5, 2, 1.5]
    stars = [
        (70, 47),
        (177, 81),
        (219, 21),
        (482, 59),
        (611, 32),
        (543, 96),
        (126, 25),
        (397, 15),
    ]
    crater = field(75, 19) + 0.5 * field(190, 52) + 0.3 * field(380, 115)
    rock = 1 - 0.12 * (crater > 0.25) - 0.1 * (crater > 1.14) - 0.05 * (crater > 1.8)
    for _ in range(38):
        rr = np.hypot(
            centered_x - rng.integers(-36, 37), y - 76 - rng.integers(-35, 36)
        )
        rad = rng.choice([1, 1, 2, 3, 4, 6])
        rock[rr <= rad] *= 0.89
        rock[(rr > rad) & (rr <= rad + 0.7)] *= 1.05

    # The light boundary is where the surface normal is perpendicular to the Sun.
    angle = 2 * np.pi * phase
    illumination = (1 - np.cos(angle)) / 2

    sky += (
        (np.exp(-radius / 52) * 0.58 + np.exp(-abs(radius - 38) / 11) * 0.32)[..., None]
        * [51, 144, 213]
        * (0.25 + illumination)
    )
    normal_z = np.sqrt(np.maximum(0, 1 - (radius / 38) ** 2))
    lit = np.sin(angle) * centered_x / 38 - np.cos(angle) * normal_z > 0
    light = rock[..., None] * [222, 246, 255] + normal_z[..., None] * [22, 17, 12]
    shadow = rock[..., None] * [13, 29, 65] + (radius / 38)[..., None] ** 4 * [
        7,
        17,
        28,
    ]
    disk = np.where(lit[..., None], light, shadow)
    disk[radius > 37.2] += [22, 42, 53]
    sky[radius <= 38] = disk[radius <= 38]

    return sky, stars, illumination


def render(phase: float, output: Path):
    """Draw one complete loop at a fixed lunar phase, measured in turns."""
    sky, stars, illumination = night_sky(phase)
    frames = []
    for n in range(FRAME_COUNT):
        sea, reflection = waves(n * 2 * np.pi / FRAME_COUNT)
        frame = rgb(
            np.vstack([sky, sea + reflection * (0.045 + 1.16 * illumination**0.68)])
        )
        draw = ImageDraw.Draw(frame)
        for j, (xx, yy) in enumerate(stars):
            f = 0.5 + 0.5 * np.cos(2 * np.pi * n / FRAME_COUNT + j * 7.6)
            col = tuple(int(i * (0.2 + 0.75 * f)) for i in (150, 211, 255))
            size = 1 + int(f > 0.72)
            draw.line((xx - size, yy, xx + size, yy), col)
            draw.line((xx, yy - size, xx, yy + size), col)
            draw.point((xx, yy), (193, 226, 255))
        frames.append(frame)
    palette = frames[0].quantize(192)
    images = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    images[0].save(
        output,
        save_all=True,
        append_images=images[1:],
        duration=110,
        loop=0,
        optimize=False,
    )
