import os


def greedy_independent(adj, cand):
    size = 0
    while cand:
        scan = cand
        degree = len(adj)
        chosen = 0
        while scan:
            bit = scan & -scan
            scan ^= bit
            d = (adj[bit.bit_length() - 1] & cand).bit_count()
            if d < degree:
                degree = d
                chosen = bit
                if d == 0:
                    break
        cand &= ~(chosen | adj[chosen.bit_length() - 1])
        size += 1
    return size


def sparse_mis(adj):
    full = (1 << len(adj)) - 1
    best = greedy_independent(adj, full)

    def expand(cand, cur):
        nonlocal best
        while True:
            scan = cand
            max_degree = -1
            chosen = 0
            while scan:
                bit = scan & -scan
                scan ^= bit
                neighbors = adj[bit.bit_length() - 1] & cand
                if not (neighbors & (neighbors - 1)):
                    cand &= ~(bit | neighbors)
                    cur += 1
                    break
                d = neighbors.bit_count()
                if d > max_degree:
                    max_degree = d
                    chosen = bit
            else:
                break
        if not cand:
            if cur > best:
                best = cur
            return
        if cur + cand.bit_count() <= best:
            return

        # Each clique contributes at most one independent vertex.
        remaining = cand
        branch = chosen
        count = 0
        limit = best - cur
        while remaining:
            count += 1
            if count > limit:
                break
            pool = remaining
            while pool:
                if not (pool & (pool - 1)):
                    remaining ^= pool
                    break
                # Any clique gives a valid bound; avoid rescanning for degrees.
                chosen = pool & -pool
                remaining ^= chosen
                pool &= adj[chosen.bit_length() - 1]
        else:
            return

        chosen = branch
        rest = cand ^ chosen
        expand(rest & ~adj[chosen.bit_length() - 1], cur + 1)
        expand(rest, cur)

    expand(full, 0)
    return best


def dense_mis(adj):
    n = len(adj)
    full = (1 << n) - 1
    best = greedy_independent(adj, full)
    order = sorted(range(n), key=lambda v: adj[v].bit_count())
    comp = []
    for i, v in enumerate(order):
        mask = 0
        for j, w in enumerate(order):
            if i != j and not (adj[v] >> w & 1):
                mask |= 1 << j
        comp.append(mask)

    def expand(cand, cur):
        nonlocal best
        remaining = cand
        # Store each color class as one mask instead of parallel vertex lists.
        classes = []
        color = 0
        while remaining:
            color += 1
            pool = remaining
            group = 0
            while pool:
                bit = pool & -pool
                v = bit.bit_length() - 1
                remaining ^= bit
                pool ^= bit
                pool &= ~comp[v]
                group |= bit
            classes.append(group)
        for i in range(color - 1, -1, -1):
            if cur + i + 1 <= best:
                return
            group = classes[i]
            while group:
                v = group.bit_length() - 1
                bit = 1 << v
                group ^= bit
                nxt = cand & comp[v]
                if nxt:
                    expand(nxt, cur + 1)
                elif cur + 1 > best:
                    best = cur + 1
                cand ^= bit

    expand(full, 0)
    return best


def component_alpha(adj):
    n = len(adj)
    color = [-1] * n
    color[0] = 0
    queue = [0]
    bipartite = True
    for v in queue:
        scan = adj[v]
        while scan:
            bit = scan & -scan
            scan ^= bit
            w = bit.bit_length() - 1
            if color[w] < 0:
                color[w] = color[v] ^ 1
                queue.append(w)
            elif color[w] == color[v]:
                bipartite = False
                break
        if not bipartite:
            break
    if bipartite:
        left = [v for v in range(n) if color[v] == 0]
        left.sort(key=lambda v: adj[v].bit_count())
        match = [-1] * n
        seen = [0] * n
        stamp = 0

        def augment(v):
            scan = adj[v]
            while scan:
                bit = scan & -scan
                scan ^= bit
                w = bit.bit_length() - 1
                if seen[w] != stamp:
                    seen[w] = stamp
                    if match[w] < 0 or augment(match[w]):
                        match[w] = v
                        return True
            return False

        matching = 0
        for v in left:
            stamp += 1
            matching += augment(v)
        return n - matching
    if sum(mask.bit_count() for mask in adj) < 5 * n:
        return sparse_mis(adj)
    return dense_mis(adj)


def minimum_cover(adj):
    n = len(adj)
    unseen = (1 << n) - 1
    alpha = 0
    while unseen:
        seed = unseen & -unseen
        unseen ^= seed
        if not adj[seed.bit_length() - 1]:
            alpha += 1
            continue
        component = seed
        frontier = seed
        while frontier:
            bit = frontier & -frontier
            frontier ^= bit
            added = adj[bit.bit_length() - 1] & unseen
            unseen ^= added
            frontier |= added
            component |= added
        if component == (1 << n) - 1:
            return n - component_alpha(adj)
        vertices = []
        scan = component
        while scan:
            bit = scan & -scan
            scan ^= bit
            vertices.append(bit.bit_length() - 1)
        positions = {v: i for i, v in enumerate(vertices)}
        local = []
        for v in vertices:
            mask = 0
            scan = adj[v]
            while scan:
                bit = scan & -scan
                scan ^= bit
                mask |= 1 << positions[bit.bit_length() - 1]
            local.append(mask)
        alpha += component_alpha(local)
    return n - alpha


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    filename = min(name for name in os.listdir(input_dir) if name.endswith('.in'))
    with open(os.path.join(input_dir, filename), 'rb') as source:
        values = iter(map(int, source.read().split()))
    answers = []
    for _ in range(next(values)):
        n, m = next(values), next(values)
        adj = [0] * n
        for _ in range(m):
            u, v = next(values), next(values)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(minimum_cover(adj)))
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, filename[:-3] + '.out'), 'w') as target:
        target.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
