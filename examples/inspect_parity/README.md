# Inspect AI parity example (offline, two logs)

This folder shows how to compare a multi-agent system (MAS) with a single-agent sample pool (SAS) when both were run with
[Inspect AI](https://inspect.aisi.org.uk/), and how to turn the result into a PACE Evaluation Card for a paper appendix.

**The two logs here are SYNTHETIC.** `mas_log.json` and `sas_log.json` were written by `make_fixtures.py`; no model was called, and
every file carries `"synthetic": true`. The numbers illustrate the workflow and say nothing about any model or method.

```bash
python examples/inspect_parity/analyze.py                  # summary, plus a check against expected_card.tex
python examples/inspect_parity/analyze.py --out results    # also writes card.tex, methods.tex, comparison.json
python examples/inspect_parity/analyze.py --mas my_debate.eval --sas my_samples.eval --out results
```

It runs offline with no API key. Reading native `.eval` logs needs the optional extra (`pip install 'pace-eval[inspect]'`);
`.json` logs need nothing beyond `pace-eval`.

## What the synthetic logs encode

| Arm | Design | Tokens per item |
| :-- | :-- | :-- |
| MAS (`mas_log.json`) | 3 agents, 2 rounds, 400 prompt and 100 message tokens per call; one epoch | 3600 (`k_tok` = 7.2) |
| SAS (`sas_log.json`) | 7 independent samples per item (`floor(7.2)`, the refute pool), one per epoch | 3500 |

The token ratio is 1.03, within the 10% parity tolerance, so Category C (resource-matched) is verified. With 40 items the paired
interval is wide and the PACE verdict is INCONCLUSIVE, which is the expected outcome for a sample this small.

## Three lines in your own code

```python
import pace
from pace.importers import inspect_rows

mas = pace.audit(inspect_rows("debate.eval"))                       # epochs = repeated trials of the system
sas = pace.audit(inspect_rows("samples.eval", epochs_as="samples"))  # epochs = independent samples to vote over
pace.compare(mas, sas, baseline_category="C").to_latex("pace_card.tex")
```

`pace.compare` raises an error if Category C is requested but tokens are missing on either arm or differ by more than the
tolerance; pass `strict_category=False` to report the comparison as a retrospective accounting audit instead.

## Caveat: Inspect epoch reducers are not plurality voting

Inspect reduces epochs over *scores*. Its `mode` reducer takes the most common score, and on a multiple-choice task with binary
C/I scores that is not the same as a plurality vote over the extracted answers. Item `q00` of the synthetic SAS log shows the
difference: the seven answers are `B B B A C D D` with gold `B`. The plurality vote picks `B` (correct), while the mode of the
scores `C C C I I I I` is `I` (incorrect). The `mean` reducer reports expected single-sample accuracy, which is also not a vote.

PACE therefore reads every epoch (`epochs_as="samples"`), votes over the scorer's extracted `answer`, and ignores reductions stored
in the log. If your scorer does not record an extracted answer, PACE falls back to the mean sample score and says so in the result.

## Accounting notes

- Token counts come from each sample's `model_usage`. A sample without usage keeps `None` (missing, not zero), and any item with a
  missing count is left out of the token means rather than counted as cheaper.
- `calls` is the number of model events when the log stores events; otherwise it is left missing.
- Some providers report `input_tokens` without cached input tokens; check your provider's convention before comparing prompt tokens.
- Reasoning tokens are assumed to be included in `output_tokens` (the OpenAI usage convention, which other major providers also follow) and are not added twice.
