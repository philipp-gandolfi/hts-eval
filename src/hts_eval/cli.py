"""Command line: hts-eval cases | score PREDICTIONS.csv | demo."""

from __future__ import annotations

import argparse
from pathlib import Path

from hts_eval import __version__
from hts_eval.core import ESCALATE, Case, load_cases, read_predictions, render, score


def keyword_baseline(case: Case) -> str:
    """A deliberately naive baseline: one code per keyword, never asks a question."""
    text = case.description.lower()
    if "almond" in text or "nuts" in text:
        return "0802.12.0015"
    if "faucet" in text:
        return "8481.80.5060"
    if "tube" in text:
        return "7304.41.6045"
    return "7326.90.8688"


def cautious_baseline(case: Case) -> str:
    """The same baseline, but it escalates when the description names no material."""
    text = case.description.lower()
    materials = ("steel", "stainless", "almond", "rubber", "plastic", "brass")
    if not any(m in text for m in materials) or "nuts, shelled" in text:
        return ESCALATE
    return keyword_baseline(case)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hts-eval")
    parser.add_argument("--version", action="version", version=f"hts-eval {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("cases", help="list the cases with their sources")
    s = sub.add_parser("score", help="score a CSV with columns case_id,prediction")
    s.add_argument("predictions", type=Path)
    sub.add_parser("demo", help="score two simple baselines")
    args = parser.parse_args(argv)

    cases = load_cases()
    if args.command == "cases":
        for c in cases:
            source = c.url or "constructed"
            print(f"{c.id}  {c.expected:<13} {c.description[:60]:<60}  {source}")
        return 0
    if args.command == "score":
        print(render(score(cases, read_predictions(args.predictions)), str(args.predictions)))
        return 0
    rulings = sum(c.kind == "ruling" for c in cases)
    print(f"{len(cases)} cases: {rulings} tied to CBP rulings, {len(cases) - rulings} escalation")
    for name, fn in (
        ("keyword baseline", keyword_baseline),
        ("cautious baseline", cautious_baseline),
    ):
        print(render(score(cases, {c.id: fn(c) for c in cases}), name))
    print("The baselines are toys to show the scoring; they are not classifiers.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
