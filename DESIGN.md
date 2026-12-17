# Lunar Ocean

The same clock drives two different motions. The moon advances over a lunar month. The waves repeat every 3.52 seconds. Only the waves and stars move inside the GIF.

## Try a different sky

From the repository root, use Python 3.12 and a virtual environment.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
export PYTHONPATH=src
python -m lunar_ocean --phase 0.5 --output full.gif
python -m lunar_ocean --at 2026-12-17T05:43:00Z --output quarter.gif
python -m unittest discover -s tests -v
```

Omit both options to render the current sky to `preview.gif`. The renderer runs offline after installation. Try phases 0.25 and 0.75 to see the light switch sides while the star field stays fixed.

## From time to pixels

1. [Estimate the lunar angle](src/lunar_ocean/moon.py). Convert UTC to days since J2000, then correct the mean angular separation of the Sun and Moon with periodic terms. One turn runs from new moon to new moon.
2. [Light the disk](src/lunar_ocean/render.py). Each pixel inside the disk represents a point on a sphere. The sign of the dot product between its surface normal and the light direction determines which side is lit. A fixed random seed keeps the craters in place.
3. **Animate the sea.** Three overlapping waves distort each other. Logarithmic spacing compresses the crests near the horizon. Integer time frequencies bring every component back to its starting position after one turn. The renderer samples 32 frames and omits the duplicate endpoint.
4. **Reflect the light.** The illuminated fraction is approximately `(1 - cos(angle)) / 2`. That value controls the glow and the brightness of the broken reflection below the moon. A shared palette keeps the sky stable between frames.

## Publishing

[GitHub Actions](.github/workflows/moon.yml) runs the [tests](tests/test_ocean.py) before invoking [the profile command](src/lunar_ocean/__main__.py) every six hours. The command rounds the phase to one of 48 steps and renders a single GIF from scratch. Identical results produce no commit.

The percentage on the profile describes the rendered disk. The sky uses a fixed northern orientation and a stylized twilight horizon. It needs no location data, weather service or API key.
