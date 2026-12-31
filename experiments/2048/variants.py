"""Prespecified variation of budgeted lookahead."""
from functools import partial
from allocation import choose
from axes import make_value

relaxed = partial(choose, value=make_value(order=8))
narrow = partial(choose, width=2)
both = partial(choose, width=2, value=make_value(order=8))
no_cost = partial(choose, value=make_value(cost=0))
no_pair = partial(choose, value=make_value(pair=0))
neither = partial(choose, value=make_value(pair=0, cost=0))
