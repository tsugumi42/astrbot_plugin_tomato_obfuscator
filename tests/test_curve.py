from astrbot_plugin_tomato_obfuscator.tomato.curve import gilbert2d


def test_gilbert_curve_covers_rectangle_once():
    coords = gilbert2d(5, 3)
    assert len(coords) == 15
    assert len(set(coords)) == 15
    assert all(0 <= x < 5 and 0 <= y < 3 for x, y in coords)


def test_gilbert_curve_handles_tall_rectangle():
    coords = gilbert2d(2, 6)
    assert len(coords) == 12
    assert len(set(coords)) == 12
