import re

import pytest

from palette_app.randomizer import randomize_palette

HEX_COLOR = re.compile(r"^#[0-9A-F]{6}$")


@pytest.mark.parametrize("count", range(3, 9))
def test_randomizer_returns_requested_number_of_hex_colors(count):
    colors = ["#102030"] * count

    result = randomize_palette(colors, [False] * count)

    assert len(result) == count
    assert all(HEX_COLOR.fullmatch(color) for color in result)


def test_randomizer_keeps_locked_colors_unchanged():
    colors = ["#112233", "#445566", "#778899", "#AABBCC", "#DDEEFF"]
    locked = [True, False, True, False, True]

    result = randomize_palette(colors, locked)

    assert [result[index] for index, is_locked in enumerate(locked) if is_locked] == [
        colors[index] for index, is_locked in enumerate(locked) if is_locked
    ]


def test_randomizer_keeps_entire_palette_when_all_colors_are_locked():
    colors = ["#112233", "#445566", "#778899"]

    assert randomize_palette(colors, [True, True, True]) == colors
