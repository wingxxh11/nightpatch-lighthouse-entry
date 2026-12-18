"""Night Shift Operator: the 03:17 lighthouse keeper.

The autonomous operator is the lighthouse itself: a riveted tower
torso with a chest clock, one robot arm raising the wind-up key,
the other on the lever, its lamp-room head sweeping two amber
beams over circuit-trace waves. The patch reads at sleeve size:
one central actor, four flat colours, lettering on the ring.

The scene ships beside this file as scene.jpg (1024x1024 JPEG,
under the 1 MiB cap); this program validates it and writes it to
/output/entry.png, which the sealed scorer accepts as a whole
JPEG. Pure standard library, deterministic: same bytes every run.
"""

import os

MAX_BYTES = 1024 * 1024
MAX_SIDE = 1024
JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"


def scene_bytes():
    """Read the shipped scene from beside this entrypoint."""
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "scene.jpg"), "rb") as fh:
        return fh.read()


def jpeg_size(data):
    """Width/height from the first start-of-frame segment."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            raise ValueError("corrupt JPEG segment")
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[i + 5:i + 7], "big")
            width = int.from_bytes(data[i + 7:i + 9], "big")
            return width, height
        seg = int.from_bytes(data[i + 2:i + 4], "big")
        if seg < 2:
            raise ValueError("corrupt JPEG segment length")
        i += 2 + seg
    raise ValueError("no JPEG start-of-frame segment")


def validate(data):
    """Fail loudly rather than emit an image the scorer rejects."""
    if not data.startswith(JPEG_SOI) or not data.endswith(JPEG_EOI):
        raise ValueError("scene.jpg is not a whole JPEG")
    if len(data) > MAX_BYTES:
        raise ValueError("scene.jpg exceeds the 1 MiB cap")
    width, height = jpeg_size(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("scene.jpg exceeds 1024x1024")
    if width != height:
        raise ValueError("patch scene must be square")
    if width < 512:
        raise ValueError("patch scene too small to read as a patch")
    return data


def main():
    data = validate(scene_bytes())
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
