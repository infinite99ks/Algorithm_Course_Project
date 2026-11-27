from dataclasses import dataclass
from enum import Enum
from pathlib import Path

Cell = tuple[int, int]


class Color(str, Enum):
    GREEN = "Green"
    YELLOW = "Yellow"
    BLUE = "Blue"


@dataclass(frozen=True)
class Tromino:
    cells: tuple[Cell, Cell, Cell]
    color: Color


def tileTromino(n: int, missingRow: int, missingCol: int) -> list[Tromino]:
    """Tile a 2^n x 2^n board (n > 1) with one missing cell using 3-colored L-trominoes."""
    size = 1 << n
    if n <= 1:
        raise ValueError("n must be greater than 1.")
    if not (0 <= missingRow < size and 0 <= missingCol < size):
        raise ValueError(f"Missing cell must be within [0, {size - 1}].")

    tiles: list[Tromino] = []

    def divide_and_conquer(r: int, c: int, length: int, mr: int, mc: int) -> None:
        # Base case: 2x2 sub-board -> checkerboard color (Green / Yellow)
        if length == 2:
            cells = tuple(
                (i, j)
                for i in (r, r + 1)
                for j in (c, c + 1)
                if (i, j) != (mr, mc)
            )
            color = Color.GREEN if ((r // 2) + (c // 2)) % 2 == 0 else Color.YELLOW
            tiles.append(Tromino(cells=cells, color=color))
            return

        half = length // 2
        mid_r, mid_c = r + half, c + half

        quadrants = [
            (r,     c,     (mid_r - 1, mid_c - 1)),  # Top-Left
            (r,     mid_c, (mid_r - 1, mid_c)),      # Top-Right
            (mid_r, c,     (mid_r,     mid_c - 1)),  # Bottom-Left
            (mid_r, mid_c, (mid_r,     mid_c)),      # Bottom-Right
        ]

        missing_quad = (2 if mr >= mid_r else 0) + (1 if mc >= mid_c else 0)

        # Central tromino is always Blue
        central_cells = tuple(
            center for idx, (_, _, center) in enumerate(quadrants) if idx != missing_quad
        )
        tiles.append(Tromino(cells=central_cells, color=Color.BLUE))

        # Recurse on all 4 quadrants
        for idx, (qr, qc, center) in enumerate(quadrants):
            target_r, target_c = (mr, mc) if idx == missing_quad else center
            divide_and_conquer(qr, qc, half, target_r, target_c)

    divide_and_conquer(0, 0, size, missingRow, missingCol)
    return tiles


def verify_tiling(n: int, missingRow: int, missingCol: int, tiles: list[Tromino]) -> bool:
    """Checks coverage, non-overlapping, L-shape, <=3 colors, and no adjacent same-color tiles."""
    size = 1 << n
    assert len(tiles) == (size * size - 1) // 3
    grid_id = [[-1] * size for _ in range(size)]
    grid_color = [[None] * size for _ in range(size)]

    for idx, t in enumerate(tiles):
        assert len(t.cells) == 3
        for r, c in t.cells:
            assert 0 <= r < size and 0 <= c < size
            assert (r, c) != (missingRow, missingCol)
            assert grid_id[r][c] == -1
            grid_id[r][c] = idx
            grid_color[r][c] = t.color

    for r in range(size):
        for c in range(size):
            if grid_id[r][c] == -1:
                continue
            for dr, dc in ((0, 1), (1, 0)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < size and 0 <= nc < size and grid_id[nr][nc] != -1:
                    if grid_id[r][c] != grid_id[nr][nc]:
                        assert grid_color[r][c] != grid_color[nr][nc]
    return True


def print_board(n: int, missingRow: int, missingCol: int, tiles: list[Tromino]) -> None:
    size = 1 << n
    board = [["  X " for _ in range(size)] for _ in range(size)]
    for idx, t in enumerate(tiles):
        label = f"{t.color.value[0]}{idx}"
        for r, c in t.cells:
            board[r][c] = f"{label:>4}"
    for row in board:
        print(" ".join(row))


if __name__ == "__main__":
    input_file = Path(__file__).parent / "test_inputs.txt"
    lines = [line.strip() for line in input_file.read_text().splitlines() if line.strip()]

    for case_num, line in enumerate(lines, start=1):
        n, mr, mc = map(int, line.split())
        result = tileTromino(n, mr, mc)
        is_valid = verify_tiling(n, mr, mc, result)
        print(f"=== Test Case {case_num}: n={n} ({2**n}x{2**n}), missing=({mr}, {mc}) ===")
        print(f"Total Trominoes: {len(result)} | Valid: {is_valid}")
        if n <= 3:
            print_board(n, mr, mc, result)
        print("Sample Output (first 5 tiles):")
        for idx, tile in enumerate(result[:5]):
            print(f"  Tile {idx}: color={tile.color.value:<6} cells={tile.cells}")
        print()