"""
Task 3: Security Switches (Decrease and Conquer)

A row of n security switches is initially all ON (1).
- The rightmost switch (switch n) may be toggled at any time.
- Any other switch i (1 <= i < n) can be toggled only when switch i + 1 is ON
  and all switches farther to its right (i + 2 .. n) are OFF.
- Goal: turn all switches OFF using the minimum number of moves.
"""

from typing import List, Tuple


def _turn_off_range(start: int, end: int, toggles: List[int]) -> None:
    """Decrease and Conquer: turns OFF switches in [start, end] (initially all ON)."""
    count = end - start + 1
    if count <= 0:
        return
    if count == 1:
        toggles.append(start)
        return
    if count == 2:
        toggles.append(start)      # [1, 1] -> [0, 1]
        toggles.append(start + 1)  # [0, 1] -> [0, 0]
        return

    _turn_off_range(start + 2, end, toggles)  # 1 1 0 0 ... 0
    toggles.append(start)                     # 0 1 0 0 ... 0
    _turn_on_range(start + 2, end, toggles)   # 0 1 1 1 ... 1
    _turn_off_range(start + 1, end, toggles)  # 0 0 0 0 ... 0


def _turn_on_range(start: int, end: int, toggles: List[int]) -> None:
    """Decrease and Conquer: exact reverse of _turn_off_range (all OFF -> all ON)."""
    count = end - start + 1
    if count <= 0:
        return
    if count == 1:
        toggles.append(start)
        return
    if count == 2:
        toggles.append(start + 1)  # [0, 0] -> [0, 1]
        toggles.append(start)      # [0, 1] -> [1, 1]
        return

    _turn_on_range(start + 1, end, toggles)
    _turn_off_range(start + 2, end, toggles)
    toggles.append(start)
    _turn_on_range(start + 2, end, toggles)


def compute_min_switch_moves(n: int) -> int:
    """Closed-form minimum moves: M(n) = floor(2^(n + 1) / 3) for n >= 0."""
    if n < 0:
        raise ValueError("Number of switches n must be non-negative.")
    if n == 0:
        return 0
    return (1 << (n + 1)) // 3


def turnOffSwitches(n: int) -> Tuple[int, List[int]]:
    """
    Turns off n security switches using the minimum number of moves via Decrease and Conquer.
    Switches are 1-indexed left-to-right (1 = leftmost, n = rightmost).
    """
    if n < 0:
        raise ValueError("Number of switches n must be non-negative.")

    min_moves = compute_min_switch_moves(n)
    toggles: List[int] = []
    if n > 0:
        _turn_off_range(1, n, toggles)

    return min_moves, toggles


def verify_switch_sequence(n: int, toggles: List[int]) -> bool:
    """Simulates the toggle sequence and verifies all moves are legal and end all OFF."""
    if n < 0:
        return False

    state = [True] * n  # All switches initially ON

    for sw in toggles:
        if sw < 1 or sw > n:
            return False
        idx = sw - 1

        if idx < n - 1:
            if not state[idx + 1]:
                return False
            if any(state[idx + 2:]):
                return False

        state[idx] = not state[idx]

    return not any(state)


def main() -> None:
    print("=" * 60)
    print("  TASK 3: SECURITY SWITCHES (Decrease and Conquer)")
    print("=" * 60)

    test_cases = [1, 3, 4, 5]
    for idx, n in enumerate(test_cases, start=1):
        min_moves, toggles = turnOffSwitches(n)
        valid = verify_switch_sequence(n, toggles) and (len(toggles) == min_moves)

        print(f"\n[Test Case {idx}] n = {n}")
        print(f"  Minimum Moves : {min_moves}")
        print(f"  Toggle Sequence (1=leftmost, {n}=rightmost): {toggles}")
        print(f"  Verification  : {'PASSED (all legal moves, all switches OFF)' if valid else 'FAILED'}")


if __name__ == "__main__":
    main()
