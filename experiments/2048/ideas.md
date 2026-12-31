# Hypotheses before candidate runs

Use the paired protocol in protocol.md. Probe numbers are screening observations on seeds 0–7. Compare the same eight games of the relevant control. Improvement here is necessary to justify expensive follow-up on that branch, not proof of generalization. For simple heuristics also check the boards cited below. A mechanism can fail even if the average rises.

Observed in the controls (zero-based turns, replay.py):

* Random 23/109 chose up for zero with one gap. Both horizontal moves merge twice for 16. Two actions remained including that choice. Test **space** by preferring the most empty cells after sliding, then gain. This should also prefer two small merges to one big merge. Reject if it misses the horizontal move or does not beat greedy.
* Greedy 8/127 took left in a three-way zero tie with one gap and a 128. The 4 spawn killed the game. Up would put a gap between 4s in the bottom row, next to a 2 above, allowing a merge for either spawn. On 58/143 with one gap and a 128, greedy could instead cash an 8 vertically and played another 631 moves. These cases differ in both geometry and immediate merge availability. Plausible failures include breaking a high-tile chain and leaving no compatible spawn, not just low space.

| Idea | Prediction and distinguishing check | Reject or stop |
|---|---|---|
| Fixed snake | Assign decreasing weights along a single serpentine path. Prefer moving a high tile toward the top left even if space ties. Check corner placement versus space on a lone movable maximum. | No advantage over greedy on the probe or no corner preference. |
| Axis order | Reward space and available pairs, penalize reversals along each row and column, more strongly for large ranks. Allows any corner. Unlike the snake it should preserve a descending chain reflected to the opposite edge. | Fails to beat greedy or routinely breaks ordered edges in inspected losses. |
| Spawn expectation | After each root move enumerate every empty position and both values, then take the best next slide before averaging. Penalize terminal children. Test whether greedy 8/127's tie changes and whether it beats the same static value. | No paired mean gain over static, or misses the CPU target. |
| Worst case | Replace the chance average by the minimum over spawns. Might avoid one-hole traps at a cost on benign boards. Inspect disagreements and low scores against expectation. | Lower mean with no improvement at the low end, or timeouts. |
| Selective extra ply | Spend another ply on congested positions, where branching is low. Predict improvement over two plies late in games. Compare scores, changed actions and cost against the same two-ply rule. | No gain or insufficient CPU headroom. |
| Simplify features | Remove a term that competes with future merges, e.g. rank cost or pair bonus. A large rank cost might impede building high tiles. Compare with and without each on identical search. | Retain a term if its removal hurts the mean and surviving alternatives fail to compensate. |

No future spawn or seed is provided to any candidate. Record additional ideas and decisions in the trial journal as evidence arrives.
