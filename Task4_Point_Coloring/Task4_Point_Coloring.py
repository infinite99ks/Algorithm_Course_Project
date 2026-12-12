from typing import List, Tuple


def colorPoints(n: int, points: List[Tuple[int, int]]) -> List[str]:
    if n == 0:
        return []

    # Map distinct x and y coordinates to compact 0-based IDs in O(n)
    x_id, y_id = {}, {}
    deg_u, deg_v = [], []
    pts = []
    for x, y in points:
        if x not in x_id:
            x_id[x] = len(deg_u)
            deg_u.append(0)
        if y not in y_id:
            y_id[y] = len(deg_v)
            deg_v.append(0)
        u, v = x_id[x], y_id[y]
        deg_u[u] += 1
        deg_v[v] += 1
        pts.append((u, v))

    num_u, num_v = len(deg_u), len(deg_v)
    s = 0
    u_dummy = 1 + num_u + num_v
    v_dummy = u_dummy + 1
    t = v_dummy + 1
    total_nodes = t + 1

    adj = [[] for _ in range(total_nodes)]
    to, cap = [], []

    def add_edge(u: int, v: int, c: int) -> int:
        idx = len(to)  # Forward residual at idx, backward residual at idx ^ 1
        adj[u].append(idx)
        to.append(v)
        cap.append(c)
        adj[v].append(idx + 1)
        to.append(u)
        cap.append(0)
        return idx

    # Point edges (capacity 1): saturated (cap == 0) -> 'B', unsaturated -> 'W'
    point_edges = [add_edge(1 + u, 1 + num_u + v, 1) for u, v in pts]

    # Source -> U and V -> Sink capacities = ceil(deg / 2)
    for u, d in enumerate(deg_u):
        add_edge(s, 1 + u, (d + 1) // 2)
    for v, d in enumerate(deg_v):
        add_edge(1 + num_u + v, t, (d + 1) // 2)

    # Parity dummy edges for odd-degree lines
    odd_u = [u for u, d in enumerate(deg_u) if d % 2 == 1]
    odd_v = [v for v, d in enumerate(deg_v) if d % 2 == 1]
    for u in odd_u:
        add_edge(1 + u, v_dummy, 1)
    for v in odd_v:
        add_edge(u_dummy, 1 + num_u + v, 1)
    if len(odd_u) % 2 == 1:
        add_edge(u_dummy, v_dummy, 1)

    add_edge(s, u_dummy, (len(odd_v) + 1) // 2)
    add_edge(v_dummy, t, (len(odd_u) + 1) // 2)

    # Ford-Fulkerson Iterative Improvement via DFS on residual network
    visited = [0] * total_nodes

    def dfs_augment(token: int) -> int:
        stack_node = [s]
        stack_pos = [0]
        stack_edge = []
        visited[s] = token

        while stack_node:
            u = stack_node[-1]
            if u == t:
                delta = min(cap[idx] for idx in stack_edge)
                for idx in stack_edge:
                    cap[idx] -= delta
                    cap[idx ^ 1] += delta
                return delta

            pos = stack_pos[-1]
            edges = adj[u]
            if pos < len(edges):
                stack_pos[-1] = pos + 1
                idx = edges[pos]
                v = to[idx]
                if cap[idx] > 0 and visited[v] != token:
                    visited[v] = token
                    stack_node.append(v)
                    stack_pos.append(0)
                    stack_edge.append(idx)
            else:
                stack_node.pop()
                stack_pos.pop()
                if stack_edge:
                    stack_edge.pop()
        return 0

    token = 1
    while dfs_augment(token):
        token += 1

    return ['B' if cap[idx] == 0 else 'W' for idx in point_edges]


def verify_coloring(n: int, points: List[Tuple[int, int]], colors: List[str]) -> bool:
    if len(colors) != n:
        return False
    x_counts = {}
    y_counts = {}
    for (x, y), c in zip(points, colors):
        if c not in ('B', 'W'):
            return False
        xb, xw = x_counts.get(x, (0, 0))
        yb, yw = y_counts.get(y, (0, 0))
        if c == 'B':
            x_counts[x] = (xb + 1, xw)
            y_counts[y] = (yb + 1, yw)
        else:
            x_counts[x] = (xb, xw + 1)
            y_counts[y] = (yb, yw + 1)
    return (
        all(abs(b - w) <= 1 for b, w in x_counts.values())
        and all(abs(b - w) <= 1 for b, w in y_counts.values())
    )


if __name__ == "__main__":
    print("=" * 68)
    print("  TASK 4: POINT COLORING (Iterative Improvement - Ford-Fulkerson)")
    print("=" * 68)

    tests = [
        (
            "Test Case 1",
            "n=4 (even 2x2 square grid)",
            4,
            [(0, 0), (0, 1), (1, 0), (1, 1)],
        ),
        (
            "Test Case 2",
            "n=4 (staircase with odd horizontal lines)",
            4,
            [(1, 1), (1, 2), (2, 2), (2, 3)],
        ),
        (
            "Test Case 3",
            "n=7 (asymmetric grid, negative & mixed-parity lines)",
            7,
            [(-2, 0), (-2, 1), (-2, 4), (0, 0), (0, 1), (3, 1), (3, 4)],
        ),
    ]

    for label, desc, n, pts in tests:
        res = colorPoints(n, pts)
        ok = verify_coloring(n, pts, res)
        status = "PASSED (valid balanced coloring)" if ok else "FAILED"
        print(f"\n[{label}] {desc}")
        print(f"  Points       : {pts}")
        print(f"  Colors       : {res}")
        print(f"  Verification : {status}")
        assert ok, f"{label} failed verification!"