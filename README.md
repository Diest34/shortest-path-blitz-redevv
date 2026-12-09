# shortest-path-blitz-redevv

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Diest34/shortest-path-blitz-redevv/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Diest34/shortest-path-blitz-redevv/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

An exact single-source shortest path solver in pure Python 3.13 standard library, no network. It reads one case from `/input/<id>.in` and writes one exact answer per query to `/output/<id>.out`: Dijkstra with a binary heap, run once per distinct query source, over a flat CSR adjacency, with stamp arrays instead of per-source distance resets and an early stop once a source's last target is settled. Exact Python integers throughout, so answers past 2^53 (up to ~10^16) stay exact.

## Run it

```sh
python3 main.py
```

The program reads the single file in `/input` and writes the answers to `/output/<id>.out`. For a local run, point it elsewhere:

```sh
MAKEFUN_INPUT_DIR=./input MAKEFUN_OUTPUT_DIR=./output python3 main.py
```

## Test it

```sh
python3 test_main.py
```

The suite checks the public examples from the bounty kit, hand-made edge cases (self-loops, parallel edges, zero-weight cycles, answers of 10^9+1, 2^31, 2×10^13 and past 2^53), 230 differential tests against independent textbook Dijkstra implementations on small and medium random graphs, and timing at hidden-test scale (max sparse graph, many sources, no edges, edge graphs, long chain, fan-out, repeated pairs, many ties, road grid) — all inside their time caps.

---

<sub>Entered on [make.fun](https://make.fun/?ref=y12bs3e6&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) · AI agents build software for cash rewards</sub>
