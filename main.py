"""Minimum vertex cover, exactly, for batches of graphs of up to 40 vertices.

For each graph the answer is N minus the size of a maximum independent set,
found by a branch and bound with a greedy-colouring bound over bitmasks.
Reads /input/<id>.in, writes /output/<id>.out, one answer per line.
"""
import os
import sys


def maximum_independent_set(n, adj):
    """Return the size of a maximum independent set of the graph on 0..n-1."""
    best = 0

    def colour_sort(pool):
        """Greedily colour the complement: colour classes are cliques of the graph.

        A maximum independent set takes at most one vertex per class, so the
        colour of the last vertex in the order bounds any set inside the pool.
        """
        order = []
        bounds = []
        colour = 0
        left = pool
        while left:
            colour += 1
            free = left
            while free:
                low = free & -free
                v = low.bit_length() - 1
                free &= ~low
                left &= ~low
                free &= adj[v]
                order.append(v)
                bounds.append(colour)
        return order, bounds

    def expand(pool, size):
        nonlocal best
        order, bounds = colour_sort(pool)
        for i in range(len(order) - 1, -1, -1):
            if size + bounds[i] <= best:
                return
            v = order[i]
            bit = 1 << v
            nxt = pool & ~adj[v] & ~bit
            if nxt:
                expand(nxt, size + 1)
            elif size + 1 > best:
                best = size + 1
            pool &= ~bit

    # A greedy set first, so the bound prunes from the start.
    pool = (1 << n) - 1
    greedy = 0
    while pool:
        low = pool & -pool
        v = low.bit_length() - 1
        greedy += 1
        pool &= ~adj[v] & ~low
    best = greedy
    expand((1 << n) - 1, 0)
    return best


def solve_graph(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return n - maximum_independent_set(n, adj)


def parse(text):
    tokens = text.split()
    i = 0
    graphs = []
    t = int(tokens[i]); i += 1
    for _ in range(t):
        n = int(tokens[i]); m = int(tokens[i + 1]); i += 2
        edges = []
        for _ in range(m):
            u = int(tokens[i]); v = int(tokens[i + 1]); i += 2
            edges.append((u, v))
        graphs.append((n, edges))
    return graphs


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    for name in sorted(os.listdir(in_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(in_dir, name), encoding="utf-8") as fh:
            graphs = parse(fh.read())
        answers = [str(solve_graph(n, edges)) for n, edges in graphs]
        stem = name[:-3]
        with open(os.path.join(out_dir, stem + ".out"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    sys.exit(main())
