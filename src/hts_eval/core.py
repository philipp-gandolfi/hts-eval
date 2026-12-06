"""Cases, predictions and scoring."""

from __future__ import annotations

import csv
import json
import re
from dataclasses import dataclass
from importlib import resources
from pathlib import Path
from typing import Any

ESCALATE = "ESCALATE"
HTS = re.compile(r"^\d{4}\.\d{2}(\.\d{2}(\d{2})?)?$")
CROSS_URL = "https://rulings.cbp.gov/ruling/{ruling}"


@dataclass(frozen=True)
class Case:
    id: str
    kind: str
    description: str
    ruling: str | None
    ruling_year: int | None
    expected: str
    compare_digits: int
    note: str

    @property
    def url(self) -> str | None:
        return CROSS_URL.format(ruling=self.ruling) if self.ruling else None


def digits(code: str) -> str:
    return code.replace(".", "").strip()


def load_cases(path: Path | None = None) -> list[Case]:
    if path is None:
        text = resources.files("hts_eval").joinpath("data/cases.json").read_text(encoding="utf-8")
    else:
        text = path.read_text(encoding="utf-8")
    raw: dict[str, Any] = json.loads(text)
    cases = [Case(**c) for c in raw["cases"]]
    validate(cases)
    return cases


def validate(cases: list[Case]) -> None:
    seen: set[str] = set()
    for c in cases:
        if c.id in seen:
            raise ValueError(f"duplicate case id {c.id}")
        seen.add(c.id)
        if c.kind == "ruling":
            if not c.ruling or not HTS.match(c.expected):
                raise ValueError(f"{c.id}: a ruling case needs a ruling number and an HTS code")
            if c.compare_digits not in {6, 8, 10} or c.compare_digits > len(digits(c.expected)):
                raise ValueError(f"{c.id}: compare_digits must be 6, 8 or 10 and fit the code")
        elif c.kind == "escalation":
            if c.expected != ESCALATE or c.ruling is not None:
                raise ValueError(f"{c.id}: an escalation case expects ESCALATE and no ruling")
        else:
            raise ValueError(f"{c.id}: unknown kind {c.kind}")


def read_predictions(path: Path) -> dict[str, str]:
    with path.open(newline="") as handle:
        return {r["case_id"].strip(): r["prediction"].strip() for r in csv.DictReader(handle)}


@dataclass(frozen=True)
class Score:
    ruling_cases: int
    correct_at: dict[int, int]
    scored_at: dict[int, int]
    false_escalations: int
    escalation_cases: int
    escalated_correctly: int
    missing: list[str]


def score(cases: list[Case], predictions: dict[str, str]) -> Score:
    correct = {6: 0, 8: 0, 10: 0}
    scored = {6: 0, 8: 0, 10: 0}
    false_esc = esc_ok = 0
    missing = [c.id for c in cases if c.id not in predictions]
    rulings = [c for c in cases if c.kind == "ruling"]
    escalations = [c for c in cases if c.kind == "escalation"]
    for c in rulings:
        p = predictions.get(c.id, "")
        if p.upper() == ESCALATE:
            false_esc += 1
        for level in (6, 8, 10):
            if level > c.compare_digits:
                continue
            scored[level] += 1
            if p and digits(p)[:level] == digits(c.expected)[:level]:
                correct[level] += 1
    for c in escalations:
        if predictions.get(c.id, "").upper() == ESCALATE:
            esc_ok += 1
    return Score(len(rulings), correct, scored, false_esc, len(escalations), esc_ok, missing)


def render(s: Score, label: str) -> str:
    lines = [f"{label}"]
    for level in (6, 8, 10):
        n = s.scored_at[level]
        lines.append(f"  correct at {level:>2} digits: {s.correct_at[level]:>2} of {n:>2}")
    lines.append(f"  escalated when it should: {s.escalated_correctly} of {s.escalation_cases}")
    lines.append(f"  escalated when a ruling exists: {s.false_escalations} of {s.ruling_cases}")
    if s.missing:
        lines.append(f"  no prediction for: {', '.join(s.missing)}")
    return "\n".join(lines)
