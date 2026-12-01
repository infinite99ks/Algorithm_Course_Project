def tileDominoes(n, missing1, missing2):
    # Validate constraints: 2 <= n <= 8, distinct in-bounds cells, opposite colors
    if not (2 <= n <= 8):
        return False, []

    r1, c1 = missing1
    r2, c2 = missing2

    if not (0 <= r1 < n and 0 <= c1 < n and 0 <= r2 < n and 0 <= c2 < n):
        return False, []

    if missing1 == missing2 or (r1 + c1) % 2 == (r2 + c2) % 2:
        return False, []

    # Initialize n x n board; mark missing squares as occupied
    occupied = [[False] * n for _ in range(n)]
    occupied[r1][c1] = True
    occupied[r2][c2] = True

    dominoes = []

    def backtrack():
        # Find the top-most, left-most uncovered square
        for r in range(n):
            for c in range(n):
                if not occupied[r][c]:
                    # Try placing a horizontal domino: (r, c) and (r, c + 1)
                    if c + 1 < n and not occupied[r][c + 1]:
                        occupied[r][c] = True
                        occupied[r][c + 1] = True
                        dominoes.append(((r, c), (r, c + 1)))

                        if backtrack():
                            return True

                        # Backtrack
                        dominoes.pop()
                        occupied[r][c] = False
                        occupied[r][c + 1] = False

                    # Try placing a vertical domino: (r, c) and (r + 1, c)
                    if r + 1 < n and not occupied[r + 1][c]:
                        occupied[r][c] = True
                        occupied[r + 1][c] = True
                        dominoes.append(((r, c), (r + 1, c)))

                        if backtrack():
                            return True

                        # Backtrack
                        dominoes.pop()
                        occupied[r][c] = False
                        occupied[r + 1][c] = False

                    # Neither orientation worked for this square
                    return False

        # All squares are covered
        return True

    if backtrack():
        return True, dominoes
    return False, []


# Example test cases
if __name__ == "__main__":
    # Test 1: 4x4 board, opposite-color squares missing -> valid
    print("Test 1 (4x4):", tileDominoes(4, (0, 0), (3, 2)))

    # Test 2: 2x2 board, adjacent opposite-color squares missing -> valid
    print("Test 2 (2x2):", tileDominoes(2, (0, 0), (0, 1)))

    # Test 3: 8x8 maximum board size, opposite-color squares missing -> valid
    print("Test 3 (8x8):", tileDominoes(8, (0, 0), (7, 6)))

    # Test 4: 3x3 odd board size, opposite-color squares missing -> impossible
    print("Test 4 (3x3):", tileDominoes(3, (0, 0), (0, 1)))
