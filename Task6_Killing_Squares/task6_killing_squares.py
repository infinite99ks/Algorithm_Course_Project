from functools import lru_cache


def breakAllSquares(n: int) -> list[tuple[int, int]]:
    """Return an optimal set of toothpick midpoints in the doubled grid."""
    if n < 1:
        raise ValueError("Board size must be positive.")

    # Enumerate unit edges, assigning each a unique ID.
    edges = [(2*r, 2*c+1) for r in range(n+1) for c in range(n)]
    edges += [(2*r+1, 2*c) for r in range(n) for c in range(n+1)]
    edge_id = {edge: i for i, edge in enumerate(edges)}
    boundaries = []
    cover = [0] * len(edges)

    # Enumerate squares by size and location.
    for k in range(1, n+1):
        for r in range(n-k+1):
            for c in range(n-k+1):
                boundary = []
                for j in range(k):
                    boundary.extend([
                        edge_id[2*r, 2*(c+j)+1],
                        edge_id[2*(r+k), 2*(c+j)+1],
                        edge_id[2*(r+j)+1, 2*c],
                        edge_id[2*(r+j)+1, 2*(c+k)]
                    ])
                bit = 1 << len(boundaries)
                boundaries.append(boundary)
                for e in boundary:
                    cover[e] |= bit

    best_edge = {}

    @lru_cache(maxsize=None)
    def dp(mask):
        if mask == 0:
            return 0

        # Select the first intact square.
        q = (mask & -mask).bit_length() - 1
        best = float("inf")

        # Every valid solution must break this square's boundary.
        for e in boundaries[q]:
            next_mask = mask & ~cover[e]
            cost = 1 + dp(next_mask)
            if cost < best:
                best = cost
                best_edge[mask] = e
        return best

    mask = (1 << len(boundaries)) - 1
    dp(mask)
    result = []

    # Reconstruct the minimum-size set.
    while mask:
        e = best_edge[mask]
        result.append(edges[e])
        mask &= ~cover[e]

    return result


def print_board(n, removed):
    removed = set(removed)
    for r in range(2*n+1):
        row = []
        for c in range(2*n+1):
            if (r, c) in removed:
                row.append("x")
            elif r % 2 == 0 and c % 2 == 0:
                row.append("+")
            elif r % 2 == 0:
                row.append("-")
            elif c % 2 == 0:
                row.append("|")
            else:
                row.append(" ")
        print(" ".join(row))


if __name__ == "__main__":
    try:
        n = int(input("Enter board size n: "))
        removed = breakAllSquares(n)
        print(f"Board: {n} x {n}")
        print(f"Minimum toothpicks to remove: {len(removed)}")
        print("Removed toothpicks (row, col):", removed)
        print("\nBoard after removals (x = removed):")
        print_board(n, removed)
    except ValueError as exc:
        print("Error:", exc)
