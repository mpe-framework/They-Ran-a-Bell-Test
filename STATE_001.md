# STATE_001 — They Ran a Bell Test

*Updated 3 December 2026. Status: PAUSED after Stage 3. Anchor document for the Bell test thread. Read this first in any new session. Do not assume prior session context.*

## Goals

1. **Experiment:** test whether the weak distance–contextuality link in Lo, Sadrzadeh and Mansfield is explained by the angle between the sentence pointer and the word line (the beam), and whether near the flip line the model's heads disagree (Stage 3).
2. **Essay:** a clean rewrite of *They Ran a Bell Test on a Language Model*, reporting only what the experiments show.
3. **Repo:** github.com/mpe-framework/They-Ran-a-Bell-Test (public).
4. **Lab book:** a step-by-step, didactic walkthrough in `labbook/`, same format as the Seam Test and Worldline lab books, no first person.

## Before anything is pushed (required)

- [x] Remove all personal material from every committed file, and from every past version (history rewritten 2 Dec 2026, dates preserved).
- [x] Personal emails removed from all commits; commits use the GitHub no-reply address.
- [x] archive/ removed (Troy's decision), from history too.
- [ ] Check every file added to the repo for personal material before each commit. (Ongoing.)
- [ ] Troy: turn on GitHub → Settings → Emails → "Keep my email addresses private" and "Block command line pushes that expose my email".
- [ ] Troy: after the clean-up, consider a branch ruleset on main (restrict deletions, block force pushes).

## Current status

| Item | Status | Location |
| --- | --- | --- |
| EXPERIMENTS.md | Pre-registered 25 Nov 2026, unedited | Repo |
| Stage 1 (glass toy) | Run 30 Nov; re-run 2 Dec, identical. P1 holds, P2 fails (null stands), P3 moot | Repo toy/ |
| Narrow-band diagnostic | Not pre-registered. Re-run 2 Dec, identical | Repo toy/ |
| PREREG_002 (N1–N3) | Committed 2 Dec before the run. N1, N2, N3 hold at the primary setting (SF and CbD). Sweep: effect vanishes for random word directions and with bias spread | Repo toy/ |
| Stage 2 (BERT) | Run 2 Dec. Rates reproduce (sheaf 0.119% vs 0.148%; CbD 69.4% vs 71.1%; similar subset 0.42% / 78.4% vs 0.50% / 81.83%). C1 passes (6.4e-6). P4 holds (pointer cosine 0.42). P5 fails (alignment adds little) | Repo bert/ |
| PREREG_003 (Stage 3, T1–T3) | Approved by Troy as written, committed 2 Dec before the run | Repo heads/ |
| Stage 3 (heads) | Run 2 Dec. Checks pass. T1 holds (tug-of-war); T2 fails narrowly (1.45 vs 1.5); T3 fails (heads that knew are used, not overridden: 19% vs 60%) | Repo heads/ |
| Lab book | Entries 00–07 and glossary committed; 07 is the pause entry with open questions | Repo labbook/ |
| Essay rewrite | Approved by Troy 3 Dec 2026 and pushed, with the five follow-up experiments written to be picked up | Repo README.md |

## What happened (2 December 2026)

**1. Clean-up.** History rewritten so no past version holds personal material or personal emails; every commit kept its date and order, so the 25 Nov pre-registration date stands. archive/ removed. Force-pushed to main.

**2. Stage 1 brought in and re-run.** toy/PREREGISTRATION.md (copy), the two scripts and RESULTS.md committed separately, unchanged. Re-run matches to every digit.

**3. PREREG_002.** Committed, then the script (master seed 20261202), then run. All three predictions hold at the primary setting. Across 36 setting combinations: N2 always; N1 24/36 (SF); N3 12/36 (SF). The beam gain disappears when the word line is a random direction in 768-d (almost square to the beam) and, in the narrowest band, with bias spread.

**4. Stage 2.** Recipe rebuilt from Simple English Wikipedia (1 Nov 2023 dump; documented substitute for the paper's March 2022 snapshot) with NLTK, as in the paper. 221,998 phrases (paper 219,633). The paper does not state its pair rule; the rule fixed before the run (share ≥ 5 adjectives) gives 1.82M pairs vs 866k; kept. Sample: 2,000 random + 2,000 top-1%-similar pairs, 240,000 cases. Rates match closely; weak law reproduces (SF R², similar subset 0.077 vs paper 0.080). Beam is real (0.42). But real word lines sit almost square to it (median |cos θ| 0.047; random ≈ 0.03), so it barely affects the two-noun choice. Alignment raises SF R² from 0.0041 to 0.0127 (full) and 0.077 to 0.090 (similar): P5 fails. Δl itself explains 87–91% of SF. Real distances map to toy units 1.4–1.7, inside the toy's 1.0–2.0 band.

**5. Exploratory, not pre-registered.** Guess: the beam is the direction all words share, cancelling in Δx. Wrong: the beam's cosine with the mean noun vector is −0.09; noun vectors themselves lie almost square to the beam.

**6. Stage 3.** PREREG_003 approved and committed, then the script, then the run (2,000 near-flip + 2,000 far sentences, 144 mean-ablations each). Near the flip line the heads push as hard as when certain (activity ratio 0.95) and nearly cancel (total push ~57× the remaining gap): a tug-of-war. Opposing heads' share is 1.45× higher near the line (line was 1.5×). Heads whose readout favors the other noun are more influential than their layer's median in 81% of cases: used, not overridden.

## Reading

The isotropy assumption is false as stated but does little harm: the beam is nearly orthogonal to every word line, so it shifts both nouns' scores almost equally. The gap decides contextuality, as the paper says, but neither distance nor the global beam sets the gap. It is set sentence by sentence. The toy's primary setting (angles spread evenly) does not describe BERT; its random-direction setting does.

## Paused (3 December 2026)

The thread is paused at a clean point: the paper reproduced, the angle idea failed, the gap decides and each sentence sets it, and near the edge the heads are in a near-cancelling tug-of-war. Steering at the edge was not tested in this repo. Open questions are in labbook/07_where_this_stops.md and, written to be picked up, in RESULTS.md "Five Experiments Left to Run": (1) word frequency (bias Δb already shown to matter little; frequency in the vectors untested); (2) a sentence- or pair-specific direction; (3) steering at the edge; (4) a better lens for T3; (5) other models. On return: update the lab book, STATE, and essay together.

## Next steps

- [x] Troy approved the essay; pushed as README.md (3 Dec 2026).
- [x] PREREG_003 approved, committed, run.
- [ ] Five follow-up experiments, each needing its own pre-registration before it runs: see RESULTS.md, "Five Experiments Left to Run".

## What this state does not establish

It does not establish that any head "knew" anything; Stage 3's readout is crude and also flags 60% of far sentences. Stage 2 results hold for bert-base-uncased, this schema and this sample, and test alignment with one global direction only. The toy is a didactic, not a measurement of a real model.

*STATE_001 — They Ran a Bell Test | December 2026*
