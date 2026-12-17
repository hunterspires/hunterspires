import unittest
from datetime import datetime
from math import tau
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image

from lunar_ocean.__main__ import profile
from lunar_ocean.moon import COUNT, phase
from lunar_ocean.render import night_sky, render, waves


class LunarCycle(unittest.TestCase):
    def test_first_quarter(self):
        utc = datetime.fromisoformat("2026-12-17T05:43:00Z")
        local = datetime.fromisoformat("2026-12-17T00:43:00-05:00")
        self.assertAlmostEqual(phase(utc), 0.25, delta=0.002)
        self.assertEqual(phase(utc), phase(local))

    def test_requires_timezone(self):
        with self.assertRaises(ValueError):
            phase(datetime(2026, 12, 17))

    def test_profile_matches_disk(self):
        for index in range(COUNT):
            _, _, light = night_sky(index / COUNT)
            self.assertIn(f"{round(light * 100)}% illuminated", profile(index))

    def test_waxing_and_waning(self):
        first = night_sky(0.25)[0]
        last = night_sky(0.75)[0]
        left, right = (76, 332), (76, 372)
        self.assertGreater(first[right].mean(), first[left].mean())
        self.assertGreater(last[left].mean(), last[right].mean())


class Animation(unittest.TestCase):
    def test_waves_are_periodic(self):
        for start, end in zip(waves(0), waves(tau), strict=True):
            np.testing.assert_allclose(start, end, atol=1e-8)
        self.assertFalse(np.array_equal(waves(0)[0], waves(tau / 2)[0]))

    def test_rendered_gif(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "test.gif"
            render(0.5, path)
            with Image.open(path) as image:
                self.assertEqual(image.size, (704, 256))
                self.assertEqual(image.n_frames, 32)
                self.assertEqual(image.info["loop"], 0)
                self.assertEqual(image.info["duration"], 110)
                start = image.convert("RGB")
                image.seek(31)
                self.assertNotEqual(start.tobytes(), image.convert("RGB").tobytes())
