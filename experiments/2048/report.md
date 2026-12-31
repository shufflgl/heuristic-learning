# 2048 experiment report

**Across 64 development games, the final policy averaged 74,787.56 points, with a median of 73,978 and a high score of 178,104.** It reached 2048 in 62 games. The 95th percentile of CPU time per decision was 1.883 ms. Two decisions exceeded 25 ms. The policy is frozen. Independent evaluation is pending.

## Research question and scope

With a budget of 25 ms of CPU time and up to 4,096 directional slide attempts per decision, how much can a deterministic program that sees only the current board improve on random play and a greedy policy that maximizes immediate score?

All policy selection used development seeds 0–63. Every small probe used seeds 0–7, and the full comparisons included those eight games. The experiment owner will supply independent seeds after the freeze. Policies started from the same seeds, but once their boards diverged, the sets of empty cells could differ. Later spawns could therefore land in different positions. Repeated selection on these data limits what we can infer about win rates on unseen seeds or the optimality of the chosen policy.

## Rules and measurements

- The board is an immutable 4×4 tuple of rows. Zero denotes an empty cell. Other entries are the actual tile values. Tiles slide together in the chosen direction. Each original tile can merge at most once per move, and each merge adds the resulting value to the score. The environment owns the random number generator for each game. It spawns two tiles at the start and one after each valid move. Each spawn selects an empty cell uniformly and places a 2 with 90% probability or a 4 with 10% probability. Invalid slides consume no randomness. Play continues past 2048 until no legal move remains.
- The random control samples uniformly from legal moves using a separate random stream with a fixed seed. The greedy control maximizes immediate score. Deterministic policies break ties at the root in the order left, right, up, down. The evaluator measures process CPU time for each policy call and checks the limit on return. For a late or illegal proposal, it plays the first legal direction and retains the entire game. This check cannot interrupt arbitrary code mid-call. The p95 is the nearest-rank percentile pooled over all decisions. Wall time includes worker pool startup and aggregation. Decision CPU time sums across workers.
- The machine ran Linux x86-64 on an AMD EPYC 9V45 with 5 visible logical CPUs, a container quota of 4 cores, and 32 GiB of memory. The experiment used Python 3.12.14 and its standard library. Each trial evaluated one policy at a time, distributing games across 4 single-threaded worker processes. After 11 tests passed, we froze the [protocol](protocol.md), environment, baselines, and evaluator. They remained unchanged, as recorded in the [checksum manifest](trials/protocol.sha256).
- We recorded the [initial hypotheses](ideas.md) before running new candidates. The [trial journal](trials/journal.md) preserves decisions and failures in execution order. Trial numbers correspond to JSON files in `trials/`. Each file records the command, versions, scores by game, timings, incidents, and complete sequence of executed moves.

## Small probes

All results below are mean final scores on seeds 0–7 only. The greedy policy averaged 2,627.5 on these eight games.

| Trials | Variants in trial order | Mean scores |
|---|---|---|
| 03–05 | Maximize empty cells, follow a fixed snake path, favor ordered rows and columns | 3,037 / 3,037.5 / 4,346 |
| 06–07 | Add one spawn and response to the ordering heuristic, using expected value or the worst case | 37,611.5 / 25,916.5 |
| 08–10 | Remove the rank cost, the adjacent-pair bonus, or both from 06 | 26,958 / 32,365 / 22,880 |
| 11 | Extend from two moves to three only when the entire tree fits | 58,908.5 |
| 12–14 | Allocate search work in a 9:1 ratio, split it equally, refactor the equal split | 69,265 / 73,534 / 73,534 |
| 15–17 | Reduce the ordering penalty, keep only the top two internal moves, apply both changes | 54,522.5 / 61,784.5 / 69,255 |
| 18–20 | Use trial 14 as the baseline and repeat the feature removals from 08–10 | 70,553 / 61,788 / 53,390.5 |
| 21–24 | Prune by static score gap at the root, internally, or both, then halve the original work budget without pruning | 13,858.5 / 65,449 / 17,511 / 57,546.5 |
| 27–29 | Keep two or three directions after evaluating the first spawn, switch allocation on crowded boards | 57,264.5 / 70,728.5 / 63,690 |
| 30–31 | Penalize parallel lines that favor opposite ends, weakly or strongly | 59,313.5 / 61,374.5 |

**Which structural changes helped?** Trial 06 beat 05 in all 8 games. Switching to worst-case search also lowered the minimum score from 10,392 to 7,924. Seed 5 accounted for about 74% of the net gain from 06 to 11, while seed 6 lost 34,496 points. On retesting seed 6, trial 14 scored 80,552, above the 69,964 in 06. Trials 13 and 14 made exactly the same 26,525 moves.

**Simplification and a counterexample.** In both rounds of feature ablation, removing either term or both lowered the mean. Trial 18 had two timeouts, one of which changed the move, so we cannot isolate the effect of the scoring change. At move 349 (zero-based) on seed 3, trial 21 retained only right and down. Both ended the game immediately if a 2 spawned. Both discarded moves allowed play to continue after either a 2 or a 4. This case is now a regression test. Late in a game, a static preference for order can obscure opportunities to survive the next spawn. See the [development notes](memory.md) and [methodological recommendation](next-skill.md).

## Selected policy

[policy.py](policy.py) depends only on the Python standard library. Call `choose(board)` on a nonterminal board. The policy uses expectimax. For each legal slide, it considers all possible spawn positions and tile values, then averages the best responses using the known spawn probabilities. It uses no runtime training, network calls, random sampling, or information about future spawns.

The heuristic scores the board after a slide and before the next spawn by summing scores for the four rows and four columns. A tile’s rank is the base-2 logarithm of its value. Empty cells have rank 0. Each line earns 270 per empty cell and 700 per adjacent pair of equal ranks after gaps are removed. Each occupied rank r incurs a cost of 11 × r^3.5. To measure order, raise all ranks to the fourth power, including zeros. Add up all the rises between adjacent cells and, separately, the magnitudes of all the falls. Subtract 47 times the smaller total. This lets each line favor either direction. The pair bonus measures potential opportunities, so three equal tiles in a row count as two pairs. The actual slide still limits each tile to one merge. Search assigns −10⁹ to nodes confirmed to have no legal move.

**Work bound.** A decision can expand at most 1,024 decision nodes, each trying four directions. The root uses one node and splits the rest equally among legal moves. If a slide leaves E empty cells and fewer than 2E nodes remain, the policy uses the static value. Otherwise, it reserves one decision for each combination of position and tile value. It allocates the remaining B nodes in proportion to spawn probability. At each position, the 2 and 4 branches receive 9B/(10E) and B/(10E) nodes respectively, each rounded down. The total cannot exceed B. Each branch then divides its share equally among legal replies. Caching can only reduce actual expansions. Only row lookup tables independent of game history persist between decisions. The search therefore attempts at most 4,096 directions. The equal-split variant changes the work allocation. Both variants use the true 9:1 probabilities when computing expectations.

## Selection on the full development set

The two-move search in 25 provided a low-cost structural control. The two local budget allocations ranked in opposite orders by mean and median on eight games, so both advanced to all 64 games. The equal split in 26 beat 25 on 58 seeds and lost on 6. The weighted split in 32 beat 26 on 33 seeds and lost on 31. Its mean advantage was 6,486.06 points, but the median paired difference was only 150 points. We selected the weighted variant on the prespecified primary metric. Even so, the lowest maximum tile across games was higher with the equal split.

| Trial | Mean | Median | Maximum | p95 / peak CPU ms | Decision CPU s | Wall s | Invalid / timeouts |
|---|---:|---:|---:|---:|---:|---:|---:|
| 01 Random | 1114.69 | 1080 | 2356 | 0.006 / 1.341 | 0.037 | 0.039 | 0 / 0 |
| 02 Greedy | 3377.69 | 3056 | 12868 | 0.006 / 1.060 | 0.077 | 0.070 | 0 / 0 |
| 25 Two-move expectimax | 31799.38 | 28048 | 77636 | 0.390 / 6.341 | 21.571 | 5.951 | 0 / 0 |
| 26 Equal split | 66392.12 | 67084 | 135004 | 2.124 / 12.643 | 238.043 | 61.508 | 0 / 0 |
| 32 Weighted prototype | 72878.19 | 72150 | 178104 | 1.997 / 126.744 | 283.600 | 74.012 | 0 / 5 |
| 33 Standalone implementation | 74787.56 | 73978 | 178104 | 1.883 / 161.610 | 266.755 | 70.525 | 0 / 2 |

| Maximum tile per game | 32 | 64 | 128 | 256 | 512 | 1024 | 2048 | 4096 | 8192 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 01 Random | 2 | 25 | 31 | 6 | 0 | 0 | 0 | 0 | 0 |
| 02 Greedy | 0 | 3 | 19 | 31 | 10 | 1 | 0 | 0 | 0 |
| 25 Two-move expectimax | 0 | 0 | 1 | 0 | 3 | 13 | 32 | 15 | 0 |
| 26 Equal split | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 39 | 7 |
| 32 Weighted prototype | 0 | 0 | 0 | 0 | 0 | 2 | 14 | 37 | 11 |
| 33 Standalone implementation | 0 | 0 | 0 | 0 | 0 | 2 | 14 | 35 | 13 |

## Final results, regressions, and retests

**The final implementation in 33 averaged 74,787.56 points on the development set, 22.14 times the greedy mean.** It beat greedy on all 64 seeds by an average of 71,409.88 points. It reached 2048 in 62 games, 4096 in 48, and 8192 in 13. The highest score came on seed 44, where a downward slide at move 3,762 made 8192. The lowest score was 15,756 on seed 12, where 1024 and 512 finished on opposite sides of the board. The final policy averaged 8,395.44 points more than the equal split but lost 30 games, including a 100,752-point deficit on seed 7. For reaching 2048 every game, the equal split was more reliable on these seeds.

Against the two-move search, the final implementation won 56 games and lost 8. Of the six seeds where 26 regressed, 33 beat the two-move control on 0, 2, 20, and 41. It still trailed by 14,628 and 46,660 points on 34 and 62 respectively. It also regressed on 1, 8, 21, 29, 35, and 49. The policies usually diverged much earlier in the game, so these losses cannot be attributed directly to a particular endgame move.

**Time limits and reproducibility.** Trial 33 implements the rules of 32 without the experimental switches or repository dependencies. It passes the per-call cache explicitly instead of using a recursive closure. Trials 32 and 33 produced identical action strings in 61 games. On seeds 40 and 55, timeouts in 32 triggered fallback moves to the left. Trial 33 moved up and right respectively. Among 216,380 calls in 33, moves 1,855 and 1,856 on seed 58 took 26.692 and 161.610 ms respectively. Both proposed down and fell back to left. Timeouts explain the first divergence in each of these three games. The difference in means cannot be credited to the refactor.

After the freeze, trial 34 reran all 5 development seeds with a timeout in 32 or 33. Across 19,186 decisions, it recorded no timeouts and a peak of 24.626 ms. Seeds 24, 31, 40, and 55 matched 33 exactly. Seed 58 matched 32 exactly, dropping from 113,660 points in 33 to 71,984. We also tested the 7 boards where those timeouts occurred, calling the policy 30 times per board in isolation. The slowest call took 3.620 ms. The cause of the spikes remains unknown. There is no hard real-time guarantee. We kept the original statistics from 33 without substituting retest scores.

## Freeze and reproduction

- The search took 9 minutes and 30 seconds from the first baseline to the freeze (02:24:53–02:34:23 UTC). We stopped within the 30-minute budget after completing the planned comparisons, ablations, and implementation retest. The 33 batches before the freeze covered 600 games, 1,232,480 decisions, 0 illegal proposals, and 11 timeouts. Total decision CPU time was 1,395.57 seconds. Batch wall times summed to 402.48 seconds. The 600 games include repeated seeds. Trial 34 took another 7.72 seconds after the freeze. Exploration time excludes report writing and archive verification.
- The final [policy.py](policy.py) has SHA-256 `2cf50be8f9c7731aaebbe62ac2daa145ec813fbc7dc959f7aa0e7b366c36fc74`. It uses only the standard library. Separate hashes cover the environment, protocol, and evaluator. Independent held-out evaluation remains pending until the experiment owner supplies independent seeds. Do not tune the policy on held-out results.
- Start at the repository root and run the commands below. Omitting `--out` prints metrics only. To save a new trial, specify a previously unused path. Each trial JSON contains its full original command in the `command` field.

```sh
cd experiments/2048
sha256sum -c trials/protocol.sha256
sha256sum -c trials/frozen.sha256
sha256sum -c trials/archive.sha256
python3 -m unittest discover -s tests -v
python3 verify.py
python3 evaluate.py baselines:random_legal --factory --seeds 0-63 --workers 4
python3 evaluate.py baselines:greedy --seeds 0-63 --workers 4
python3 evaluate.py axes:expect --seeds 0-63 --workers 4
python3 evaluate.py allocation:choose --seeds 0-63 --workers 4
python3 evaluate.py budget:choose --seeds 0-63 --workers 4
python3 evaluate.py policy:choose --seeds 0-63 --workers 4
python3 compare.py trials/25_expect.json trials/26_equal.json trials/33_final.json
python3 replay.py trials/33_final.json --seed 44 --move 3762 -1
python3 replay.py trials/33_final.json --seed 58 --move 1855 1856
```

For independent evaluation, use the same `policy:choose` command and replace the `--seeds` argument with the owner’s list of integers or inclusive range. These seeds must be disjoint from the development set. Check the frozen hashes first and save results separately. Replaying stored action strings avoids any effect from CPU timing variation on a new run.
