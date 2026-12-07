"""Compare two Inspect AI logs (a multi-agent system and a single-agent sample pool) with PACE, fully offline.

    python examples/inspect_parity/analyze.py                 # prints the summary and checks the card against expected_card.tex
    python examples/inspect_parity/analyze.py --out results   # also writes card.tex, methods.tex and comparison.json

The bundled mas_log.json and sas_log.json are SYNTHETIC (see make_fixtures.py); the numbers illustrate the workflow and say nothing about any
model. Swap in your own logs with --mas and --sas (.json, or native .eval with `pip install 'pace-eval[inspect]'`). No API key is used.
"""

from __future__ import annotations

import argparse
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
try:
    import pace
except ImportError:  # running from a source checkout without `pip install pace-eval`
    sys.path.insert(0, str(HERE.parents[1]))
    import pace
from pace.importers import inspect_rows


def epoch_reducer_example(sas_log: Path, item: str = "q00") -> str:
    """Contrast Inspect's `mode` reducer over binary scores with the plurality vote PACE uses, on one item of the SAS log."""
    rows = [r for r in inspect_rows(sas_log, epochs_as="samples") if r["item_id"] == item]
    if not rows:
        return ""
    answers = [r["answer"] for r in rows]
    scores = ["C" if r["correct"] == 1.0 else "I" for r in rows]
    vote = Counter(answers).most_common(1)[0][0]
    mode = Counter(scores).most_common(1)[0][0]
    return ("Epoch reducer check on %s: answers %s, gold %s. Plurality vote = %s (%s); mode of the binary scores %s = %s."
            % (item, " ".join(answers), rows[0]["gold"], vote, "correct" if vote == rows[0]["gold"] else "wrong", " ".join(scores), mode))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--mas", type=Path, default=HERE / "mas_log.json", help="Inspect log of the multi-agent system (epochs = repeated trials)")
    parser.add_argument("--sas", type=Path, default=HERE / "sas_log.json", help="Inspect log of the single-agent baseline (epochs = samples)")
    parser.add_argument("--category", default="C", help="baseline category to check (A, B, C or D)")
    parser.add_argument("--out", type=Path, help="folder for card.tex, methods.tex and comparison.json")
    parser.add_argument("--expected", type=Path, default=HERE / "expected_card.tex", help="card to compare against (bundled logs only)")
    args = parser.parse_args(argv)

    mas = pace.audit(inspect_rows(args.mas, epochs_as="trials"))
    sas = pace.audit(inspect_rows(args.sas, epochs_as="samples"))
    plan = pace.plan_baseline(agents=3, rounds=2, prompt_tokens=400, msg_tokens=100)
    print("Planned pool for a 3-agent, 2-round debate (400/100 tokens): k_tok=%.1f, credit pool %d, refute pool %d."
          % (plan.k_tok, plan.pool_credit, plan.pool_refute))
    result = pace.compare(mas, sas, baseline_category=args.category, strict_category=False)
    print(result.summary())
    note = epoch_reducer_example(args.sas)
    if note:
        print(note)
    card = result.to_latex()

    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
        result.to_latex(args.out / "card.tex")
        (args.out / "methods.tex").write_text(result.methods_text(), encoding="utf-8")
        result.to_json(args.out / "comparison.json")
        print("wrote %s" % ", ".join(str(args.out / n) for n in ("card.tex", "methods.tex", "comparison.json")))

    bundled = args.mas == HERE / "mas_log.json" and args.sas == HERE / "sas_log.json"
    if bundled and args.expected.exists():
        expected = args.expected.read_text(encoding="utf-8").replace("\r\n", "\n")
        if card != expected:
            print("card differs from %s" % args.expected, file=sys.stderr)
            return 1
        print("card matches %s" % args.expected.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
