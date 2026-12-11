import sys


def removeCoins(n: int, coins: list[str]) -> tuple[bool, list[int]]:
    """Return whether the row can be cleared and its 1-based removal order."""
    if n != len(coins):
        raise ValueError("n must match the number of coins")
    if any(coin not in ("H", "T") for coin in coins):
        raise ValueError("Use H for heads and T for tails")
    if n == 0:
        return True, []

    flips = []
    block_start = 1
    heads_seen = 0

    for position, coin in enumerate(coins, start=1):
        if coin == "H":
            heads_seen += 1

        # Add this block from right to left when the heads count is odd.
        if heads_seen % 2 == 1:
            for coin_position in range(position, block_start - 1, -1):
                flips.append(coin_position)
            block_start = position + 1

    if heads_seen % 2 == 0:
        return False, []
    return True, flips


if __name__ == "__main__":
    rows = sys.argv[1:] or ["TTH", "HTHH", "HH"]
    for row in rows:
        possible, flips = removeCoins(len(row), list(row))
        print(f"Input: n = {len(row)}, coins = {row or '(empty)'}")
        print(f"Output: ({possible}, {flips})")
        print()
