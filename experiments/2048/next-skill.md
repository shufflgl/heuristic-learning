# Proposal for separate review — test action pruning with counterexamples

Use this method when the environment responds stochastically and a tight decision budget calls for pruning actions before search.

1. For the same observation, record all legal actions before pruning, their static scores, the retained actions and the probability of continuing after one environment response to each action. Use only the publicly specified transition distribution. Examine positions where the pruned and full policies disagree, especially the last state before failure with more than one legal action.
2. If every retained action has a higher probability of immediate failure than some discarded action, save that state as a regression case. Test pruning at the root only, at internal nodes only and at both. Count the work of pruning itself. Check the mean score and tail performance over complete episodes.
3. In trial 21, seed 3, move 349, each of the two directions retained by static pruning had a 90% chance of ending the game immediately. Both discarded moves guaranteed another turn. Root-only pruning lost all eight paired comparisons. Internal pruning still won four. The cost of pruning depends on where it occurs.

Surviving one more turn may have little effect on the final reward. Avoid treating estimated survival probability as a hard constraint when the transition distribution is unknown, the response space is too large or stopping voluntarily can pay off. Where necessary, estimate uncertainty on independent development samples. Use the task's primary metric for the final decision.
