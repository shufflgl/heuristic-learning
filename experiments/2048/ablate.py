"""Two-ply ablations of the line value function."""
from functools import partial
from axes import make_value, search

no_cost = partial(search, value=make_value(cost=0))
no_pair = partial(search, value=make_value(pair=0))
neither = partial(search, value=make_value(cost=0, pair=0))
