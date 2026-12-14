from PIL import Image

from scripts.make_degraded_images import (
    darken,
    gaussian_blur,
    low_contrast,
    motion_blur,
    tiny,
)


def _leaf() -> Image.Image:
    image = Image.new("RGB", (80, 60), (20, 30, 20))
    for x in range(0, 80, 4):
        for y in range(60):
            image.putpixel((x, y), (200, 220, 80))
    return image


def test_gaussian_blur_is_deterministic() -> None:
    source = _leaf()
    first = list(gaussian_blur(source, 3).getdata())
    second = list(gaussian_blur(source, 3).getdata())
    assert first == second
    assert first != list(source.getdata())


def test_motion_blur_spreads_a_vertical_edge() -> None:
    image = Image.new("RGB", (40, 20), (0, 0, 0))
    for y in range(20):
        image.putpixel((10, y), (255, 255, 255))
    blurred = motion_blur(image, 5)
    assert blurred.getpixel((10, 10))[0] < 255
    assert blurred.getpixel((9, 10))[0] > 0


def test_darken_lowers_brightness_and_tiny_shrinks() -> None:
    source = _leaf()
    darker = darken(source, 0.18)
    assert max(darker.getdata()) < max(source.getdata())
    assert tiny(source, 40).size == (40, 40)
    flat = low_contrast(source, 0.0)
    assert len(set(flat.getdata())) == 1
