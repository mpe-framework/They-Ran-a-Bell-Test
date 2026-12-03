# Lab Book

*A walkthrough of the Bell test experiments, one step at a time, written for someone learning interpretability by doing it.*

The essay (this repository's README) says what the idea is. [EXPERIMENTS.md](../EXPERIMENTS.md) and the dated prediction files say what was tested. This folder says how it was done. Each entry covers one step: what was done, why, the exact command, what the code does in plain language, what came out, and what that result does and does not mean. Anyone should be able to start at entry 00 and reproduce every step on their own machine. Nothing here needs a GPU.

The entries are written in the order the work happened. Mistakes, dead ends and failed predictions stay in. A lab book that only records what worked teaches less than one that records what broke and why. The first prediction in this repository failed, and that entry is one of the most useful.

## How to Read an Entry

Every entry has the same parts. **What was done** is the step in two or three sentences. **Why** is the reason this step comes where it does. **Run it yourself** gives the command and what needs to be installed. **What the code does** walks through the code in plain language, a piece at a time. **What came out** gives the numbers, unedited. **What it means** and **what it does not mean** say how far the result reaches and where it stops. **Pitfalls** collects small practical traps, so the next person does not trip on them.

New terms are explained the first time they appear, and collected in [GLOSSARY.md](GLOSSARY.md).

## Entries

| Entry | Step | Status |
| --- | --- | --- |
| [00](00_how_this_started.md) | How this started: the paper, the essay, the question, and why the plan came first | Done |
| [01](01_cleaning_the_repo.md) | Cleaning the repository without breaking its record | Done |
| [02](02_stage1_glass_toy.md) | Stage 1, the glass toy: the paper's equation by hand. The prediction failed | Done, null |
| [03](03_the_diagnostic.md) | The diagnostic after the null, and why it is not evidence | Done |
| [04](04_narrow_band_rerun.md) | The narrow-band rerun, pre-registered as PREREG_002 | Done, holds at the primary setting |
| [05](05_stage2_bert.md) | Stage 2: the same measurements on BERT itself. Rates reproduce; the beam is real but barely touches the choice | Done, P4 holds, P5 fails |
| [06](06_stage3_heads.md) | Stage 3: the heads that knew. A tug-of-war near the edge; the heads that "knew" are used, not overridden | Done, T1 holds, T2 and T3 fail |
| [07](07_where_this_stops.md) | Where this stops, for now: what was found, the reading, and the open questions | Paused here |

## What You Need

- **Stages 1 and 1b:** Python 3 and NumPy. A laptop is enough; each run takes seconds to minutes.
- **Stage 2:** Python 3, PyTorch, Hugging Face `transformers`, NLTK and pyarrow, about 2 GB of disk for the model and the Wikipedia text, and about half an hour of CPU time on four cores for the full sample (or minutes for a smaller one).
- **Stage 3:** the same, plus the Stage 2 outputs, and about an hour of CPU time on four cores.

## What This Is Not

It is not a textbook. It explains what this experiment needs and stops there. The glossary entries are working definitions, accurate enough to follow the work, not complete accounts of each idea.

Companion lab books, in the same format, live in the [Seam Test](https://github.com/mpe-framework/seam-test/tree/main/labbook) and [Worldline](https://github.com/mpe-framework/worldline-public/tree/main/labbook) repositories.

*The work is the lesson. The lesson is written down.*
