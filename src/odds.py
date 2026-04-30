"""Odds math.

American odds → implied probability:
  positive (e.g. +150): 100 / (odds + 100)
  negative (e.g. -200): -odds / (-odds + 100)

Decimal odds (used by international books): probability = 1 / decimal.

EV calculation:
  ev = (true_prob * win_payout) - ((1 - true_prob) * stake)
"""

from __future__ import annotations

from dataclasses import dataclass


def american_to_implied_prob(odds: int) -> float:
    if odds > 0:
        return 100 / (odds + 100)
    return -odds / (-odds + 100)


def american_to_decimal(odds: int) -> float:
    if odds > 0:
        return 1 + odds / 100
    return 1 + 100 / -odds


def remove_vig(odds_a: int, odds_b: int) -> tuple[float, float]:
    """No-vig fair probabilities for a 2-way market.

    Returns (true_prob_a, true_prob_b). Used as the 'true' line when
    computing EV against a different book's posted line.
    """
    p_a = american_to_implied_prob(odds_a)
    p_b = american_to_implied_prob(odds_b)
    total = p_a + p_b
    return p_a / total, p_b / total


@dataclass
class EVOpportunity:
    market: str
    bet_side: str            # description of the bet
    bookA_odds: int          # the book offering this line
    bookA_name: str
    fair_prob: float          # de-vigged from a different book
    fair_book: str
    ev_pct: float             # expected value as % of stake
    kelly_fraction: float     # quarter-Kelly recommended sizing


def compute_ev(*, posted_odds: int, fair_prob: float) -> float:
    """Return EV as % of stake on $1 bet."""
    decimal_payout = american_to_decimal(posted_odds) - 1   # net payout per $1
    return fair_prob * decimal_payout - (1 - fair_prob)


def quarter_kelly(*, posted_odds: int, fair_prob: float) -> float:
    """Quarter-Kelly is a common bankroll-discipline default."""
    decimal_odds = american_to_decimal(posted_odds)
    b = decimal_odds - 1
    p = fair_prob
    q = 1 - p
    full = (b * p - q) / b if b > 0 else 0.0
    return max(0.0, full / 4)
