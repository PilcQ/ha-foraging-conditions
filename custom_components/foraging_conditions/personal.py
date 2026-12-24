"""Personal layer: fits an index to the user's own finds.

Pure functions, no Home Assistant imports. The scoring model in model.py is
never changed here; this layer only remaps its finished 0..100 score.

A find on a day the model scored 40 says that 40 is already a good day in this
forest. The scores of the finds are averaged with a prior worth PRIOR_FINDS
finds at GOOD_SCORE, which gives the anchor: the model score that counts as
good here. Scores are then stretched so that the anchor becomes GOOD_SCORE,
while 0 stays 0 and 100 stays 100. The mapping keeps the order of days, so the
best day does not move, and an out-of-season 0 never rises.
"""

from __future__ import annotations

from collections.abc import Iterable

GOOD_SCORE = 70
PRIOR_FINDS = 5
MIN_ANCHOR = 35.0


def anchor(find_scores: Iterable[int]) -> float:
    """Model score that counts as good, given the model scores of find days.

    A find on a day that already scored well confirms the model. People mostly
    go out on promising days, so it is no evidence that lower days are worse,
    and the anchor therefore never rises above GOOD_SCORE.
    """
    scores = [min(s, GOOD_SCORE) for s in find_scores]
    mean = (PRIOR_FINDS * GOOD_SCORE + sum(scores)) / (PRIOR_FINDS + len(scores))
    return max(MIN_ANCHOR, mean)


def adjust(score: int, good_from: float) -> int:
    """Stretch a model score so that good_from maps to GOOD_SCORE."""
    if good_from >= GOOD_SCORE:
        return score
    if score <= good_from:
        return round(score * GOOD_SCORE / good_from)
    return round(GOOD_SCORE + (score - good_from) * (100 - GOOD_SCORE) / (100 - good_from))
