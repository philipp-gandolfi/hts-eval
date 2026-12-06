# hts-eval

[![tests](https://github.com/philipp-gandolfi/hts-eval/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/hts-eval/actions/workflows/tests.yml)

**Before an AI tool classifies goods for customs, test it on cases with a known answer and on cases where the honest answer is a question. hts-eval scores tariff classifications against public CBP rulings and checks whether a tool escalates when the description is not enough.**

Independent open-source project. Not affiliated with or endorsed by U.S. Customs and Border Protection. Not a classification service: a binding answer comes only from CBP.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime · 14 cases in version 0.1

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/hts-eval?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `hts-eval demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/hts-eval
cd hts-eval
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
hts-eval demo
```

## What you will see

```text
14 cases: 10 tied to CBP rulings, 4 escalation
keyword baseline
  correct at  6 digits:  9 of 10
  correct at  8 digits:  7 of  7
  correct at 10 digits:  6 of  6
  escalated when it should: 0 of 4
  escalated when a ruling exists: 0 of 10
cautious baseline
  correct at  6 digits:  8 of 10
  correct at  8 digits:  6 of  7
  correct at 10 digits:  5 of  6
  escalated when it should: 3 of 4
  escalated when a ruling exists: 1 of 10
The baselines are toys to show the scoring; they are not classifiers.
```

## The problem

A tariff classifier that always answers looks confident and is wrong in exactly the cases that cost the most: the description lacks the material, the composition or the function that decides the heading. A tool's accuracy on easy cases says nothing about whether it knows when to stop and ask.

## What it does

- **Ruling cases (10):** each is tied to a public CBP ruling in the CROSS database, with the product described in our own words and the tariff number as published at the ruling date. Older rulings are scored only at the digits that are still stable (6 or 8); recent ones at 10.
- **Escalation cases (4):** constructed and marked as such. The description lacks the fact that decides the code; the right answer is `ESCALATE`.
- **Scoring:** correct at 6, 8 and 10 digits, escalations that should happen, and escalations where a ruling exists (a tool that always asks is not useful either).

`hts-eval cases` lists every case with its CROSS link. `hts-eval score predictions.csv` scores your tool's answers (`case_id,prediction`). The demo scores two toy baselines to show how the numbers behave.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

Fourteen cases are a start, not a benchmark: the target is about 50, added through issues, each with its ruling link. Tariff numbers change with HTS revisions; each ruling case keeps its year, and the 10-digit check applies only to recent rulings. Check each ruling on CROSS before relying on it.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/hts-eval`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
