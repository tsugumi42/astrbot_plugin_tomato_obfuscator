from __future__ import annotations


def gilbert2d(width: int, height: int) -> list[tuple[int, int]]:
    coordinates: list[tuple[int, int]] = []
    if width >= height:
        _generate2d(0, 0, width, 0, 0, height, coordinates)
    else:
        _generate2d(0, 0, 0, height, width, 0, coordinates)
    return coordinates


def _generate2d(x: int, y: int, ax: int, ay: int, bx: int, by: int, out: list[tuple[int, int]]) -> None:
    w = abs(ax + ay)
    h = abs(bx + by)
    dax = _sign(ax)
    day = _sign(ay)
    dbx = _sign(bx)
    dby = _sign(by)

    if h == 1:
        for _ in range(w):
            out.append((x, y))
            x += dax
            y += day
        return

    if w == 1:
        for _ in range(h):
            out.append((x, y))
            x += dbx
            y += dby
        return

    ax2 = ax // 2
    ay2 = ay // 2
    bx2 = bx // 2
    by2 = by // 2
    w2 = abs(ax2 + ay2)
    h2 = abs(bx2 + by2)

    if 2 * w > 3 * h:
        if (w2 % 2) and (w > 2):
            ax2 += dax
            ay2 += day
        _generate2d(x, y, ax2, ay2, bx, by, out)
        _generate2d(x + ax2, y + ay2, ax - ax2, ay - ay2, bx, by, out)
    else:
        if (h2 % 2) and (h > 2):
            bx2 += dbx
            by2 += dby
        _generate2d(x, y, bx2, by2, ax2, ay2, out)
        _generate2d(x + bx2, y + by2, ax, ay, bx - bx2, by - by2, out)
        _generate2d(
            x + (ax - dax) + (bx2 - dbx),
            y + (ay - day) + (by2 - dby),
            -bx2,
            -by2,
            -(ax - ax2),
            -(ay - ay2),
            out,
        )


def _sign(value: int) -> int:
    return (value > 0) - (value < 0)
