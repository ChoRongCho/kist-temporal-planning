"""A small Simple Temporal Network example using integer minutes.

Run from the repository root with python3 code/stn_example/stn.py.
"""


def solve_stn(
    reference: str, constraints: list[tuple[str, str, int, int]]
) -> dict[str, int] | None:
    """Find a schedule relative to reference, or return None if inconsistent.

    Each constraint (start, end, lower, upper) means
    lower <= time[end] - time[start] <= upper.
    """
    times = {reference: 0}
    edges: list[tuple[str, str, int]] = []
    for start, end, lower, upper in constraints:
        times[start] = 0
        times[end] = 0
        # Each edge (source, target, bound) means time[target] <= time[source] + bound.
        edges.append((start, end, upper))
        edges.append((end, start, -lower))

    # Bellman-Ford with all time points initially reachable at cost zero.
    for _ in range(len(times)):
        changed = False
        for source, target, bound in edges:
            candidate = times[source] + bound
            if candidate < times[target]:
                times[target] = candidate
                changed = True
        if not changed:
            offset = times[reference]
            return {point: time - offset for point, time in times.items()}

    # An update on the final pass implies a negative cycle.
    return None


if __name__ == "__main__":
    tasks = [
        ("zero", "prep_start", 2, 4),  # Start between minutes 2 and 4.
        ("prep_start", "prep_end", 3, 3),  # Preparation takes 3 minutes.
        ("prep_end", "delivery", 1, 2),  # Deliver 1 to 2 minutes later.
    ]

    schedule = solve_stn("zero", tasks + [("zero", "delivery", 0, 8)])
    print(f"Deadline at minute 8: {schedule}")

    # The earliest possible delivery is at minute 2 + 3 + 1 = 6.
    schedule = solve_stn("zero", tasks + [("zero", "delivery", 0, 5)])
    print(f"Deadline at minute 5: {schedule} (inconsistent)")
