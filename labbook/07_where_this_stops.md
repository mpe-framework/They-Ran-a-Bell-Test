# 07 — Where This Stops, For Now

*Three stages are done. This entry gathers what they found, what that is taken to mean, and the questions left open. The work is paused here, not finished.*

## What Was Done

Nothing new was run for this entry. It collects the results of entries 02 to 06 in one place, labels each claim, and writes down the open questions while they are fresh, so the work can be picked up later without rebuilding the context.

## What Was Found

**The paper's results reproduce.** (Established, for this sample.) Rebuilt from public data, BERT's contextuality rates came back close to the published ones: 0.12 percent sheaf-contextual against 0.148, 69 percent CbD-contextual against 71. The paper's equation for the choice, Proposition 7.1, held on every real sentence to rounding error. The weak link between word distance and contextuality reproduced too. As a check on someone else's work, this is a confirmation.

**The idea this repository brought to it did not hold.** (Established, for this sample.) The guess was that the weak link is weak because of the angle between the beam and the word line: a pair whose line lies along the beam should behave very differently from one whose line lies across it. The beam is real (average cosine 0.42). But real word lines lie almost square to it, about as square as random directions, so the beam shifts both nouns' scores almost equally and cannot tip the choice. Adding the angle barely helped. That prediction (P5) failed, and the failure is the result.

**The gap decides, and each sentence sets the gap.** (Established, for this sample.) The logit gap between the two nouns explains 87 to 91 percent of the sheaf measure. Distance, the beam and the angle together explain a few percent at most. What sets the gap is how each sentence's clues move the pointer along that one word line.

**Near the edge, a tug-of-war.** (Established, for this sample.) Where BERT is nearly undecided, its heads push as hard as when it is certain, in both directions, and the pushes nearly cancel. Their total is about 57 times the gap left over. The heads that, read on their own, favored the other noun were not idle. Removing one usually moved the answer more than removing a typical head.

## The Reading

(Reading.) The sentence pointer behaves like a compass needle, and each noun pair is a line drawn on the map. The needle is set by the sentence. The line belongs to the pair. The choice is which end of the line the needle leans toward. The paper's isotropy assumption is wrong as stated, since the needle does favor one broad direction, but that direction lies across almost every line, so it does little harm. Contextuality gathers where the needle lies almost square to the line, and there the model is not empty but balanced: strong opposing forces that nearly cancel.

That near-cancellation is the same kind of state the companion repositories found elsewhere. A state like this should be easy to tip with a small push. That was **not tested here**: no steering experiment was run in this repository. (Proposed.)

## Open Questions

Each would need its own pre-registration before it runs. The essay's section [Five Experiments Left to Run](../README.md#five-experiments-left-to-run) gives each one a test and a starting point in the code.

1. **How much of the choice is word frequency?** Part of it can be answered from Stage 2 already. Each word's fixed score offset, its bias, is where a plain preference for common words would most simply live. Adding the bias difference Δb to distance raised the explained share by less than half a percentage point (0.0041 to 0.0045, full sample), and the median |Δb| was 0.17, against gaps of about 5 on confident sentences. So the fixed offset barely matters. Frequency could still hide in the word vectors themselves (for example, if common words sit in a different part of the space) or in what the pointer has learned to favor. That has not been tested. A clean test: measure each noun's frequency in the training-like text and ask whether, at the same sentence, the more frequent noun wins more often than the gap from other terms predicts.

2. **What in the sentence sets the needle?** The global beam was the wrong direction to check. The next candidate is a direction specific to each sentence or each pair: for example, how far each clue word ("red," "sliced") pulls the pointer along the word line, measured by swapping clues one at a time.

3. **Is the edge easy to steer?** If the edge is a near-cancellation, a small push along the word line should flip the choice there but not on far sentences. The prediction is a steering vector whose flip rate falls steeply with the clean gap.

4. **Did the heads that "knew" really know?** Stage 3's readout was crude: it also flagged 60 percent of sentences where BERT is sure. A tuned lens or Jacobian lens built for BERT, and other kinds of ablation (zeroing, resampling from other sentences), would test T3 properly.

5. **Does it hold beyond one model?** Everything here is bert-base-uncased on one puzzle. A larger BERT, or a model that reads only left to right, would show whether the picture travels.

## What It Does Not Mean

It does not mean the paper was wrong. Its numbers reproduced and its equation is exact. What failed was this repository's proposed explanation for why its distance law is weak. It does not mean the question of hidden knowledge inside a model is closed: Stage 3 found working heads on the losing side, with an instrument too blunt to say more. And it does not mean the model is uncertain in any human sense at the edge; it means two scores are close.

## Pitfalls

**Do not let a failed idea turn into a vague one.** After a null, the temptation is to soften the hypothesis until it cannot fail ("the angle matters in some deeper sense"). The angle was tested as stated, at a line fixed in advance, and it failed. New ideas get new pre-registrations.

**Write the open questions down when the work pauses.** Context fades fast. A list written while the numbers are fresh is worth more than a careful one written later from memory.

*The measurement reproduced. The guess failed. The gap decides, and the sentence sets the gap.*
