"""sports-ev-scanner CLI."""

from __future__ import annotations

import json
from pathlib import Path

import click

from .odds import compute_ev, quarter_kelly, remove_vig


@click.group()
def cli() -> None:
    """Sports +EV / arbitrage scanner."""


@cli.command(name="ev")
@click.option("--posted", type=int, required=True, help="American odds at the book you'd bet")
@click.option("--fair-a", type=int, required=True, help="American odds at fair-line book, side A")
@click.option("--fair-b", type=int, required=True, help="American odds at fair-line book, side B")
@click.option("--side", type=click.Choice(["a", "b"]), default="a", show_default=True)
def ev_cmd(posted: int, fair_a: int, fair_b: int, side: str) -> None:
    """Compute EV given a posted line and a 2-book fair-line market."""
    pa, pb = remove_vig(fair_a, fair_b)
    fair_prob = pa if side == "a" else pb
    ev = compute_ev(posted_odds=posted, fair_prob=fair_prob)
    qk = quarter_kelly(posted_odds=posted, fair_prob=fair_prob)
    click.echo(f"Fair probability: {fair_prob*100:.1f}%")
    click.echo(f"EV per $1:        {ev*100:+.2f}%")
    click.echo(f"Quarter-Kelly:    {qk*100:.2f}% of bankroll")


@cli.command(name="from-file")
@click.argument("markets_json", type=click.Path(exists=True, path_type=Path))
@click.option("--min-ev-pct", type=float, default=2.0, show_default=True)
def from_file(markets_json: Path, min_ev_pct: float) -> None:
    """Process many markets from a JSON file. Schema:
    [
      {"market": "Lakers vs Warriors ML", "bookA_odds": -110, "bookA_name": "DK",
       "fair_a_odds": -125, "fair_b_odds": +105, "fair_book": "Pinnacle"}
    ]
    """
    rows = json.loads(markets_json.read_text(encoding="utf-8"))
    for m in rows:
        pa, _ = remove_vig(m["fair_a_odds"], m["fair_b_odds"])
        ev = compute_ev(posted_odds=m["bookA_odds"], fair_prob=pa)
        if ev * 100 < min_ev_pct:
            continue
        qk = quarter_kelly(posted_odds=m["bookA_odds"], fair_prob=pa)
        click.echo(f"  +{ev*100:.2f}%  {m['market']:50s}  "
                   f"{m['bookA_name']} @ {m['bookA_odds']:+d}  "
                   f"qk={qk*100:.2f}%")


if __name__ == "__main__":
    cli()
