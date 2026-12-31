# Cued task switching with digits (PsychoPy)

A task-switching experiment built in PsychoPy Builder, with a Python script that generates the trial sequences.

**Status:** work in progress. The experiment runs from start to finish. No participant data have been collected.

## The task

On each trial a digit (1-9, without 5) appears inside a frame. The frame tells the participant which rule to use. Both rules share the same two keys.

| Frame | Rule | F | J |
|---|---|---|---|
| Blue square | odd or even? | odd | even |
| Orange diamond | lower or higher than 5? | lower | higher |

**Trial:** fixation cross (500 ms), empty frame (500 ms), digit inside the frame until response (maximum 2.5 s).

**Blocks:**

1. First rule: 16 practice trials, then 32 test trials
2. Second rule: 16 practice trials, then 32 test trials
3. Both rules mixed: 17 practice trials, then two blocks of 65 test trials

The order of the first two rules is counterbalanced (groups A and B). Practice trials show feedback and a reminder of the keys. Test trials do not.

## What it measures

- **Switch cost:** switch trials minus repeat trials, within the mixed blocks
- **Mixing cost:** repeat trials in the mixed blocks minus single-rule blocks
- **Congruency effect:** digits that need different keys under the two rules minus digits that need the same key

## Trial sequences

`make_sequences.py` creates 10 versions of every block. In each mixed block:

- 32 switch and 32 repeat trials, plus a first trial that is neither
- each digit appears twice in every combination of rule and transition, so congruency is balanced
- the same digit never appears twice in a row

Each version uses a fixed random seed, so running the script again gives the same sequences.

## How to run it

1. Open `task_switching.psyexp` in PsychoPy (made with version 2026.2.5 on Windows).
2. Choose the sequence version (1-10) and the group (A or B) in the start window.
3. Use **Run** mode for data collection. It takes about 10 minutes.

To create the sequences again, run `make_sequences.py`. It needs `openpyxl`, which is included in PsychoPy.

## Files

| File | Content |
|---|---|
| `task_switching.psyexp` | the experiment |
| `make_sequences.py` | generates the trial sequences |
| `sequences/` | the generated sequences, one folder per version |
| `blocksA.xlsx`, `blocksB.xlsx` | block order and instructions for each group |

## Main output columns

| Column | Meaning |
|---|---|
| `practice` | 1 = practice, 0 = test |
| `transition` | `single`, `first`, `repeat` or `switch` |
| `congruent` | 1 = same key under both rules, 0 = different keys |
| `resp.corr` | 1 = correct, 0 = wrong or no response |
| `resp.rt` | response time from digit onset, in seconds |

## Known limitation

There is one frame per rule, so every rule switch is also a cue switch. The switch cost measured here mixes the two. Using two cues per rule separates them (Schneider & Logan, 2011). I kept one cue per rule to make the task easier to learn.

## References

- Kiesel, A., Steinhauser, M., Wendt, M., Falkenstein, M., Jost, K., Philipp, A. M., & Koch, I. (2010). Control and interference in task switching: A review. *Psychological Bulletin, 136*(5), 849-874. https://doi.org/10.1037/a0019842
- Meiran, N. (1996). Reconfiguration of processing mode prior to task performance. *Journal of Experimental Psychology: Learning, Memory, and Cognition, 22*(6), 1423-1442. https://doi.org/10.1037/0278-7393.22.6.1423
- Rogers, R. D., & Monsell, S. (1995). Costs of a predictible switch between simple cognitive tasks. *Journal of Experimental Psychology: General, 124*(2), 207-231. https://doi.org/10.1037/0096-3445.124.2.207
- Schneider, D. W., & Logan, G. D. (2011). Task-switching performance with 1:1 and 2:1 cue-task mappings: Not so different after all. *Journal of Experimental Psychology: Learning, Memory, and Cognition, 37*(2), 405-415. https://doi.org/10.1037/a0021967

Thomas Giannini, December 2026
