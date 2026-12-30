"""Low-noise metal armour for the two vanilla worn-equipment UV sheets."""

from PIL import Image

from icons import rgb

# Deliberately leave large contiguous planes for the reflection of the sky.
PLATES = {
    "diamond": "116670 189298 23b7b9 39d3cf 69ede3 aefcf2 eaffff",
    "gold": "92501c b66b20 de9420 f3bd30 ffdb53 ffeb8c fff8cf",
    "iron": "535968 767e8a 9ba4ad c5cbd0 dce4e6 f0f5f4 fffefa",
    "netherite": "17151e 27242e 383340 4b4450 645c69 8c8390 bbb4c0",
}


def plate(metal, layer):
    pal = [(*rgb(c), 255) for c in PLATES[metal].split()]
    image = Image.new("RGBA", (64, 32))
    pixels = image.load()
    heavy = metal == "netherite"

    def paint(x, y, face):
        for j, row in enumerate(face.split()):
            for i, c in enumerate(row):
                if c != ".":
                    pixels[x + i, y + j] = pal[int(c)]

    def caps(x, y, width, depth):
        for i in range(width):
            for j in range(depth):
                pixels[x + i, y + j] = pal[5 if j == 0 and i < 3 else 4 if i == 0 or j == 0 else 3]
                pixels[x + width + i, y + j] = pal[2 if j else 1]

    def planes(x, y, width, depth, height):
        for face, length in enumerate((depth, width, depth, width)):
            for j in range(height):
                for i in range(length):
                    value = 3
                    if (i == 0 and j < height - 2) or j == 0:
                        value = 4
                    if (i == length - 1 and j > 0) or j == height - 1:
                        value = 2
                    if i == 1 and j in (1, 2) and face in (1, 2):
                        value = 4
                    if i == length - 1 and j == height - 1:
                        value = 1
                    pixels[x + i, y + j] = pal[value]
            x += length

    if layer == 1:
        caps(8, 0, 8, 8)
        # Sides and nape taper at the jaw, leaving the player's eyes unobstructed.
        for x in (0, 16):
            paint(
                x,
                8,
                """
                45544443 54433333 43333332 33333332
                33233332 32222232 22....22 1......1
            """,
            )
        paint(
            24,
            8,
            """
            44444443 43333333 43333332 33333332
            33333332 33333332 32222222 .211112.
        """,
        )
        if heavy:
            paint(
                8,
                8,
                """
                45544443 54433332 43344332 22133122
                2......2 3......2 2......1 1......1
            """,
            )
        else:
            paint(
                8,
                8,
                """
                45544443 55333333 43333332 32....22
                3......2 3......2 2......2 ........
            """,
            )
        # Torso front, side and back. Chest UVs do not include the shoulder caps.
        caps(20, 16, 8, 4)
        planes(16, 20, 8, 4, 10)
        paint(
            20,
            20,
            {
                "diamond": """54....45 454..454 43544533 44333332 43333332
                          43333332 33333332 33333332 23333332 .222222.""",
                "gold": """45....54 554..455 43455433 43344332 43333332
                       43333332 33333332 33333332 23233232 .222222.""",
                "iron": """54....45 454..453 43344333 44333332 43333332
                       43333332 33333332 33333332 23333332 12222221""",
                "netherite": """43....34 454..454 32444423 33233232 33322332
                            43333332 33333332 22222222 33333332 12222221""",
            }[metal],
        )
        caps(44, 16, 4, 4)
        planes(40, 20, 4, 4, 5)
        paint(44, 20, "5554 5433 4333 3332 3222" if not heavy else "5543 4332 3332 2221 4332")
        paint(40, 20, "4544 5433 4433 3332 2221")
        if heavy:
            paint(44, 25, "2221 3322 2111")
        # Separate boot shell, forward glint and dark sole.
        caps(4, 16, 4, 4)
        planes(0, 27, 4, 4, 5)
        paint(4, 27, "4433 4332 3332 4543 2221")
    else:
        caps(20, 16, 8, 4)
        planes(16, 28, 8, 4, 4)
        paint(20, 28, "32222223 33322333 33333333 23333332")
        caps(4, 16, 4, 4)
        planes(0, 20, 4, 4, 12)
        paint(4, 20, "3332 4332 4332 3332 3332 4332 4432 3322 3332 3332 3332 2222")
        if heavy:
            paint(4, 24, "2221 3442 4332 3221")
    return image
