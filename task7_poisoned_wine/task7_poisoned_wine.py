"""
Task 7: Poisoned Wine (Divide and Conquer)

One of 1,000 wine barrels is poisoned. Poison kills exactly 30 days after tasting.
The feast is in 5 weeks (35 days), giving up to 5 distinct tasting days (Days 0..4),
whose outcomes are observed on Days 30..34 (strictly before Day 35).

With D tasting days, each tester has B = D + 1 mutually exclusive outcomes:
  - Outcome 0       : survives past Day (30 + D - 1)
  - Outcome d (1..D): dies on Day (30 + d - 1) after tasting on Day (d - 1)
"""

from bisect import bisect_left
from typing import Callable, List, Optional, Tuple

DEFAULT_BARRELS = 1000
POISON_DELAY_DAYS = 30
FEAST_DAYS = 35
DEFAULT_MAX_TASTING_DAYS = FEAST_DAYS - POISON_DELAY_DAYS  # 5 tasting days (Days 0..4)

Schedule = List[List[List[int]]]  # schedule[tester][day] -> sorted list of 1-indexed barrel IDs
Decoder = Callable[[List[int]], int]


def _get_partition_range(low: int, high: int, branching_factor: int, part_idx: int) -> Tuple[int, int]:
    """Divides [low, high] evenly into `branching_factor` contiguous sub-ranges."""
    total = high - low + 1
    base_size, remainder = divmod(total, branching_factor)

    offset = part_idx * base_size + min(part_idx, remainder)
    part_size = base_size + (1 if part_idx < remainder else 0)
    return low + offset, low + offset + part_size - 1


def _build_schedule_dc(
    low: int,
    high: int,
    tester_idx: int,
    total_testers: int,
    branching_factor: int,
    schedule: Schedule,
) -> None:
    """
    Divide and Conquer schedule builder:
      - Partition 0: tester_idx skips (outcome = survives).
      - Partition d (1 <= d <= D): tester_idx tastes on Day (d - 1).
      - Recursively conquers each partition with tester_idx + 1.
    """
    if low >= high or tester_idx >= total_testers:
        return

    for part in range(branching_factor):
        sub_low, sub_high = _get_partition_range(low, high, branching_factor, part)
        if sub_low > sub_high:
            continue

        if part >= 1:
            day = part - 1
            schedule[tester_idx][day].extend(range(sub_low + 1, sub_high + 2))  # 1-indexed

        _build_schedule_dc(sub_low, sub_high, tester_idx + 1, total_testers, branching_factor, schedule)


def _decode_dc(
    low: int,
    high: int,
    tester_idx: int,
    total_testers: int,
    branching_factor: int,
    tasting_days_used: int,
    death_days: List[int],
) -> int:
    """Divide and Conquer decoder narrowing [low, high] to the unique poisoned barrel."""
    if low == high:
        return low + 1  # 1-indexed barrel ID
    if tester_idx >= total_testers:
        return -1

    d_day = death_days[tester_idx]
    if d_day == -1:
        part = 0  # Survived -> Partition 0
    else:
        taste_day = d_day - POISON_DELAY_DAYS
        if taste_day < 0 or taste_day >= tasting_days_used:
            return -1
        part = taste_day + 1

    sub_low, sub_high = _get_partition_range(low, high, branching_factor, part)
    if sub_low > sub_high:
        return -1

    return _decode_dc(
        sub_low, sub_high, tester_idx + 1, total_testers,
        branching_factor, tasting_days_used, death_days
    )


def designWineTests(
    testers: int,
    num_barrels: int = DEFAULT_BARRELS,
    max_tasting_days: int = DEFAULT_MAX_TASTING_DAYS,
) -> Tuple[bool, Optional[Schedule], Optional[Decoder]]:
    """
    Designs a Divide and Conquer testing schedule and decoder.
    Returns (possible, schedule, decoder).
    """
    if testers < 0 or num_barrels <= 0 or max_tasting_days < 1:
        raise ValueError("Invalid parameters for designWineTests.")

    if num_barrels == 1:
        return True, [[] for _ in range(testers)], (lambda _death_days: 1)

    if testers == 0:
        return False, None, None

    chosen_days = None
    for d in range(1, max_tasting_days + 1):
        if (d + 1) ** testers >= num_barrels:
            chosen_days = d
            break

    if chosen_days is None:
        return False, None, None

    branching_factor = chosen_days + 1
    schedule: Schedule = [[[] for _ in range(chosen_days)] for _ in range(testers)]

    _build_schedule_dc(0, num_barrels - 1, 0, testers, branching_factor, schedule)

    for tester_days in schedule:
        for day_list in tester_days:
            day_list.sort()

    def decoder(death_days: List[int]) -> int:
        if len(death_days) != testers:
            return -1
        return _decode_dc(
            0, num_barrels - 1, 0, testers, branching_factor, chosen_days, death_days
        )

    return True, schedule, decoder


def simulate_wine_test(schedule: Schedule, poisoned_barrel: int) -> List[int]:
    """Simulates death days (-1 if alive) for each tester given a 1-indexed poisoned barrel."""
    death_days = [-1] * len(schedule)
    for t, tester_days in enumerate(schedule):
        for d, barrels in enumerate(tester_days):
            idx = bisect_left(barrels, poisoned_barrel)
            if idx < len(barrels) and barrels[idx] == poisoned_barrel:
                death_days[t] = POISON_DELAY_DAYS + d
                break
    return death_days


def verify_wine_plan(
    schedule: Schedule,
    decoder: Decoder,
    num_barrels: int = DEFAULT_BARRELS,
) -> bool:
    """Exhaustively verifies that all barrels 1..num_barrels decode uniquely and accurately."""
    for barrel in range(1, num_barrels + 1):
        death_days = simulate_wine_test(schedule, barrel)
        if decoder(death_days) != barrel:
            return False
    return True


def main() -> None:
    test_cases = [
        (10, 742),  # 10 testers (1 tasting day)
        (8, 742),   # 8 testers  (2 tasting days)
        (4, 999),   # 4 testers  (5 tasting days, minimum possible)
        (3, 500),   # 3 testers  (impossible)
    ]

    for i, (testers, poisoned) in enumerate(test_cases, start=1):
        possible, schedule, decoder = designWineTests(testers)
        print(f"Test Case {i}: testers = {testers} -> possible = {possible}")

        if not possible or schedule is None or decoder is None:
            continue

        days_used = len(schedule[0])
        death_days = simulate_wine_test(schedule, poisoned)
        decoded = decoder(death_days)
        all_ok = verify_wine_plan(schedule, decoder)

        print(f"  Tasting Days : {days_used} (result ready on Day {POISON_DELAY_DAYS + days_used - 1})")
        print(f"  Sample Test  : poisoned = #{poisoned}, death_days = {death_days}, decoded = #{decoded}")
        print(f"  All 1000 OK  : {all_ok}\n")


if __name__ == "__main__":
    main()
