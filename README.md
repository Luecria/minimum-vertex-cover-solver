[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Luecria/minimum-vertex-cover-solver/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/Luecria/minimum-vertex-cover-solver/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
Start here: [open make.fun with this entry's referral link](https://make.fun/r/t2m0zqpw). Referral code: t2m0zqpw.

# Minimum Vertex Cover: Fast Exact Graph Kernel

An exact, deterministic minimum vertex cover solver for batches of up to 64 undirected graphs with 1–40 vertices each. Python 3.13 standard library only; no dependencies or network access.

## File input and output

The solver reads the lexicographically first `.in` file from `MAKEFUN_INPUT_DIR` (default `/input`). It creates `MAKEFUN_OUTPUT_DIR` (default `/output`) if necessary, then writes the same basename with an `.out` extension. Other file extensions are ignored. It does not read stdin or print answers to stdout.

Input starts with `T`. Each graph supplies `N M`, then `M` pairs `u v` using vertices `0` through `N-1`. Whitespace is interchangeable. Duplicate and reversed edges are deduplicated by bitwise OR. Empty graphs and isolated vertices are supported. Output contains one minimum vertex cover size per graph, in input order, followed by a newline.

## Hybrid algorithm

The answer is `N - alpha(G)`, where `alpha(G)` is the maximum independent set size. Integer adjacency bitmasks support fast intersections and population counts. The entire input is parsed at once.

Connected components are extracted first and remapped to local vertex indices. Remapping is skipped when the component is the entire graph. Their independent set sizes add; isolated vertices contribute one immediately. Each nontrivial component uses this dispatch:

1. **Bipartite:** BFS two-coloring followed by degree-ordered Kuhn augmenting paths. König's theorem gives `alpha = n - maximum_matching_size`.
2. **Non-bipartite, average degree below 5:** independent set branch and bound, seeded by a greedy minimum-degree independent set. Repeated degree-zero/one reductions are exact. Candidate-count and greedy clique-cover upper bounds prune the search. Clique construction chooses the lowest available vertex bit and stops counting once the bound cannot prune. This cheaper choice still partitions candidates into valid cliques. The reduction scan also identifies the maximum-degree branch vertex, avoiding a separate scan. Branching includes that vertex first, then excludes it.
3. **Remaining components:** maximum clique search in the complement, with vertices ordered by ascending original degree. A greedy independent set seeds the lower bound. Tomita-style greedy coloring stores color classes as bitmasks, avoiding parallel vertex/color arrays and their repeated appends. Reverse-order expansion prunes whenever the current size plus the color bound cannot improve the best result.

Component splitting prevents independent searches from multiplying across disjoint unions. The exponential searches remain exact; they use no timeouts or approximation fallbacks.

## Run locally

Put a batch such as `case.in` in an input directory, then run:

```sh
MAKEFUN_INPUT_DIR=/tmp/mvc-input MAKEFUN_OUTPUT_DIR=/tmp/mvc-output python3 -P -s main.py
```

Read the answers from `/tmp/mvc-output/case.out`.

## Measured results

Measured in the build container using its available CPython 3.12.3 interpreter, running a fresh `python3 -P -s main.py` process per batch. Wall time includes startup, parsing, solving, and file output; CPU time is child-process user plus system time. Each table value is the median of five runs, not a Python 3.13 measurement. Random generation uses seed `2026`.

| Batch | Wall seconds | CPU seconds | Validation |
| --- | ---: | ---: | --- |
| ex1-brief | 0.029548 | 0.029062 | Exact reference match: 3, 3, 2 |
| ex2-edges | 0.036910 | 0.036308 | Exact reference match |
| p1-practice | 0.082838 | 0.082436 | Exact reference match |
| 64 disjoint unions of eight C5 cycles (40 vertices each) | 0.038458 | 0.038043 | Every answer is 24 |
| 64 random trees, 40 vertices each | 0.035261 | 0.034845 | Completed |
| 64 random graphs, n=40, p=0.6 | 0.072167 | 0.069402 | Completed |
| 64 random graphs, n=40, p=0.15 | 0.068814 | 0.067623 | Completed |
| K40, every edge listed twice (1,560 edge lines) | 0.030893 | 0.030166 | Answer is 39 |

The original implementation was remeasured in this same optimization session: practice median process wall/CPU time was 0.120940/0.120402 seconds, versus 0.082838/0.082436 after optimization (about 32% less CPU). In-process solver CPU medians over nine runs fell from 0.084967 to 0.048641 seconds (about 43%). Profiling used `cProfile` on the pre-parsed practice graphs; unprofiled runs supplied the solver timings. The baseline profile recorded 500,594 calls, including 131,398 list appends; the optimized profile recorded 193,748 calls and 34,769 appends. Search loops dominated both profiles. A set-bit rewrite of complement construction was measured and discarded because it was slower; parsing and the bipartite matching route were retained.

All requested synthetic batches finished below 0.115 seconds in every measured run, well below 1.9 seconds. An additional 400 random graphs with 1–16 vertices and densities from 0 through 1 matched exhaustive subset enumeration. They include duplicates, reversed edges, isolated vertices, and empty graphs, and were checked through the file interface in batches of at most 64. Another 150 random 40-vertex graphs across five densities matched the original exact solver. The harness also checked sorted `.in` selection, ignored unrelated files, creation of nested output directories, and empty stdout. Test files remain outside the repository.

## License

MIT; copyright Luecria 2026. See [LICENSE](LICENSE).
