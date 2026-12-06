from pathlib import Path

import pytest

from hts_eval.cli import main
from hts_eval.core import ESCALATE, Case, load_cases, score, validate


def test_cases_load_and_validate() -> None:
    cases = load_cases()
    assert len(cases) == 14
    assert all(
        c.url and c.url.startswith("https://rulings.cbp.gov/ruling/") for c in cases if c.ruling
    )


def test_perfect_predictions_score_full_marks() -> None:
    cases = load_cases()
    s = score(cases, {c.id: c.expected for c in cases})
    assert s.correct_at == s.scored_at
    assert s.escalated_correctly == s.escalation_cases == 4
    assert s.false_escalations == 0 and s.missing == []


def test_compare_digits_limits_the_levels() -> None:
    old = Case("X", "ruling", "d", "123456", 1995, "7326.90.8590", 6, "")
    s = score([old], {"X": "7326.90.8688"})
    assert s.correct_at[6] == 1 and s.scored_at[8] == 0 and s.scored_at[10] == 0


def test_escalating_a_ruling_case_counts_as_false_escalation() -> None:
    case = Case("X", "ruling", "d", "N1", 2020, "7326.90.8688", 10, "")
    s = score([case], {"X": ESCALATE})
    assert s.false_escalations == 1 and s.correct_at[6] == 0


@pytest.mark.parametrize(
    "bad",
    [
        Case("X", "ruling", "d", None, None, "7326.90.8688", 10, ""),
        Case("X", "ruling", "d", "N1", None, "73269086", 10, ""),
        Case("X", "escalation", "d", "N1", None, ESCALATE, 0, ""),
        Case("X", "guess", "d", None, None, ESCALATE, 0, ""),
    ],
)
def test_invalid_cases_rejected(bad: Case) -> None:
    with pytest.raises(ValueError):
        validate([bad])


def test_score_command(tmp_path: Path, capsys) -> None:  # type: ignore[no-untyped-def]
    p = tmp_path / "p.csv"
    p.write_text("case_id,prediction\nR-001,7326.90.8688\nE-001,ESCALATE\n")
    assert main(["score", str(p)]) == 0
    out = capsys.readouterr().out
    assert "no prediction for" in out


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    assert "cautious baseline" in capsys.readouterr().out
