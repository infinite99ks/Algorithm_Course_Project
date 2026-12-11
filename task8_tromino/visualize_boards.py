from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from task8_tromino import Color, tileTromino

PALETTE = {
    Color.GREEN: "#84C38B",   # Soft Green
    Color.YELLOW: "#F0CD6E",  # Soft Yellow
    Color.BLUE: "#7FB3D5",    # Soft Blue
}


def save_board_image(n: int, missing_r: int, missing_c: int, out_path: Path) -> None:
    size = 1 << n
    tiles = tileTromino(n, missing_r, missing_c)

    # Map each cell to its tile ID and color
    tile_id = [[-1] * size for _ in range(size)]
    tile_color = [[None] * size for _ in range(size)]
    for idx, t in enumerate(tiles):
        for r, c in t.cells:
            tile_id[r][c] = idx
            tile_color[r][c] = t.color

    fig, ax = plt.subplots(figsize=(6, 6), dpi=200)

    # Draw cells
    for r in range(size):
        for c in range(size):
            y = size - 1 - r  # Flip y so row 0 is at the top
            if (r, c) == (missing_r, missing_c):
                ax.add_patch(Rectangle((c, y), 1, 1, facecolor="#F5F5F5", edgecolor="#CCCCCC", lw=0.6))
                ax.text(
                    c + 0.5, y + 0.5, "X",
                    ha="center", va="center",
                    fontsize=max(10, 36 // (size // 2)),
                    fontweight="bold", color="#C0392B",
                )
            else:
                ax.add_patch(
                    Rectangle((c, y), 1, 1, facecolor=PALETTE[tile_color[r][c]], edgecolor="#FFFFFF", lw=0.4)
                )

    # Draw crisp dark borders only between different trominoes (highlights L-shapes)
    lw = 2.2 if size <= 8 else 1.2
    for r in range(size):
        for c in range(size):
            y = size - 1 - r
            curr = tile_id[r][c]
            # Right border
            if c + 1 < size and tile_id[r][c + 1] != curr:
                ax.plot([c + 1, c + 1], [y, y + 1], color="#2C3E50", lw=lw)
            # Bottom border
            if r + 1 < size and tile_id[r + 1][c] != curr:
                ax.plot([c, c + 1], [y, y], color="#2C3E50", lw=lw)

    # Outer frame
    ax.add_patch(Rectangle((0, 0), size, size, fill=False, edgecolor="#2C3E50", lw=2.5))

    ax.set_xlim(0, size)
    ax.set_ylim(0, size)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(
        f"Colored Tromino Tiling — {size}×{size} (n={n}), Missing=({missing_r}, {missing_c})\n"
        f"Total Tiles: {len(tiles)} | Colors Used: 3",
        fontsize=11, fontweight="bold", pad=12,
    )

    plt.tight_layout()
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {out_path.name}")


if __name__ == "__main__":
    base = Path(__file__).parent
    input_file = base / "test_inputs.txt"
    lines = [line.strip() for line in input_file.read_text().splitlines() if line.strip()]

    for i, line in enumerate(lines, start=1):
        n, mr, mc = map(int, line.split())
        out_file = base / f"test_case_{i}_{2**n}x{2**n}.png"
        save_board_image(n, mr, mc, out_file)