"""Opt-in flow direction markers for the two rotating fluid sprites."""

from math import cos, sin, tau

from PIL import Image

from local import base
from pbr import jsbytes, png


def current(lava, *, faint=False):
    # The fluid renderer rotates the centre half of the atlas sprite in the direction
    # of flow. Draw toward positive V so the tip stays downstream even on diagonals.
    frames = 16 if lava else 32
    image = Image.new("RGBA", (32, 32 * frames))
    px = image.load()
    arrow = set()
    for i in range(5):
        for x in (11 + i, 20 - i):
            arrow.update(((x, 15 + i), (x, 16 + i)))
    for x in (15, 16):
        arrow.update((x, y) for y in range(11, 21))
    outline = {
        (x + a, y + b) for x, y in arrow for a, b in ((-1, 0), (1, 0), (0, 1), (0, -1))
    }
    for k in range(frames):
        phase = tau * k / frames
        for y in range(32):
            for x in range(32):
                u, v = x % 16 * tau / 16, y % 16 * tau / 16 - phase
                value = (
                    sin(v * 3 + cos(u + phase))
                    + 0.64 * sin(2 * u + v * 2)
                    + 0.4 * cos(u - v * 5)
                )
                value += ((x % 16 * 11 + y % 16 * 7 + x * y) % 8 - 4) * 0.097
                band = round(value * 1.8)
                if lava:
                    color = (219 + band * 8, 76 + band * 14, 9 + band * 2, 255)
                else:
                    light = 176 + 9 * band
                    color = (light, light, min(255, light + 8), 169)
                original = color
                if (x, y) in arrow:
                    color = (255, 243, 149, 255) if lava else (245, 255, 255, 239)
                elif (x, y) in outline:
                    color = (148, 45, 8, 255) if lava else (74, 94, 105, 188)
                if faint and color != original:
                    weight = 0.57 if (x, y) in arrow else 0.35
                    color = tuple(
                        round(a + weight * (b - a)) for a, b in zip(original, color)
                    )
                px[x, k * 32 + y] = color
    return image


def flow(d, *, faint=False):
    for key in ("water_flow", "lava_flow"):
        lava = key.startswith("lava")
        path = base + key + ".png"
        d[path] = png(current(lava, faint=faint))
        d[path + ".mcmeta"] = jsbytes({"animation": {"frametime": 3 if lava else 1}})
