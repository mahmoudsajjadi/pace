"""Deterministic synthetic onboarding rows; not experimental evidence."""
def demo_rows():
    """40 paired synthetic tasks; target 32 correct, reference 28 correct.
    Two independent reference draws per task, agreeing within each task.
    Target resource row summarizes one complete two-call run, not individual calls.
    Values are fabricated for onboarding only; no model inference was performed.
    """
    target, baseline = [], []
    for i in range(40):
        item = f"synthetic-{i:02d}"
        target.append(dict(item_id=item, trial_id="0", correct=int(i < 32),
                           prompt_tokens=140, completion_tokens=60, calls=2))
        # 24 shared correct, 4 reference-only correct, 8 target-only correct, 4 both wrong.
        correct = i < 24 or 32 <= i < 36
        for j in range(2):
            baseline.append(dict(item_id=item, trial_id="0", sample_id=str(j),
                                 answer="A" if correct else "B", gold="A",
                                 prompt_tokens=70, completion_tokens=30, calls=1))
    return target, baseline

