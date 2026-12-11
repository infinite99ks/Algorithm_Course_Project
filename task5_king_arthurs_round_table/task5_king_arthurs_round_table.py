from typing import List


def verify_seating(n: int, friends: List[List[bool]], seating: List[int]) -> bool:
    if n <= 2 or len(seating) != n:
        return False
    if set(seating) != set(range(n)):
        return False
    for i in range(n):
        u = seating[i]
        v = seating[(i + 1) % n]
        if not friends[u][v]:
            return False
    return True


def seatKnights(n: int, friends: List[List[bool]]) -> List[int]:
    if n <= 2:
        return []

    full_mask = (1 << n) - 1

    # 1. State: dp[mask][u] = True if a valid path starts at knight 0,
    #    visits exact subset 'mask', and ends at knight u.
    dp = [[False] * n for _ in range(1 << n)]
    parent = [[-1] * n for _ in range(1 << n)]

    # 2. Base case: start at knight 0 (fixing 0 avoids circular rotations).
    dp[1 << 0][0] = True

    # 3. Recurrence & 4. Compute: save and reuse reachable subset states.
    for mask in range(1 << n):
        if not (mask & (1 << 0)):
            continue
        for u in range(n):
            if not (mask & (1 << u)) or not dp[mask][u]:
                continue
            for v in range(1, n):
                if mask & (1 << v):
                    continue
                if friends[u][v]:
                    next_mask = mask | (1 << v)
                    if not dp[next_mask][v]:
                        dp[next_mask][v] = True
                        parent[next_mask][v] = u

    # Close the round table: find last knight who is friends with knight 0.
    last_knight = -1
    for u in range(1, n):
        if dp[full_mask][u] and friends[u][0]:
            last_knight = u
            break

    if last_knight == -1:
        return []

    # Reconstruct seating order by backtracking through parent states.
    seating: List[int] = []
    curr_mask = full_mask
    curr = last_knight
    while curr != -1:
        seating.append(curr)
        prev = parent[curr_mask][curr]
        curr_mask ^= (1 << curr)
        curr = prev

    seating.reverse()
    return seating


def main() -> None:
    print("=" * 60)
    print("  TASK 5: KING ARTHUR'S ROUND TABLE (Dynamic Programming)")
    print("=" * 60)

    # Test Case 1: n = 4 with explicit enemies (0 and 3 are enemies; each has >= 2 friends)
    friends_1 = [
        [False, True,  True,  False],
        [True,  False, True,  True ],
        [True,  True,  False, True ],
        [False, True,  True,  False],
    ]

    # Test Case 2: n = 6 symmetric boundary case K_{3,3} (each knight has n/2 = 3 friends)
    friends_2 = [
        [False, True,  False, True,  False, True ],
        [True,  False, True,  False, True,  False],
        [False, True,  False, True,  False, True ],
        [True,  False, True,  False, True,  False],
        [False, True,  False, True,  False, True ],
        [True,  False, True,  False, True,  False],
    ]

    # Test Case 3: n = 8 (each knight has 5 >= ceil(8/2) = 4 friends)
    n3 = 8
    friends_3 = [[False] * n3 for _ in range(n3)]
    for i in range(n3):
        for d in [1, 2, 4]:
            j = (i + d) % n3
            friends_3[i][j] = friends_3[j][i] = True

    test_cases = [
        ("n=4 (enemies 0 & 3, >= 2 friends each)", 4, friends_1),
        ("n=6 (symmetric boundary K_{3,3}, n/2 = 3 friends each)", 6, friends_2),
        ("n=8 (5 >= 4 friends each)", 8, friends_3),
    ]

    for idx, (label, n, friends) in enumerate(test_cases, start=1):
        seating = seatKnights(n, friends)
        valid = verify_seating(n, friends, seating)
        print(f"\n[Test Case {idx}] {label}")
        print(f"  Seating Order : {seating}")
        print(f"  Verification  : {'PASSED (valid circular seating)' if valid else 'FAILED'}")


if __name__ == "__main__":
    main()
