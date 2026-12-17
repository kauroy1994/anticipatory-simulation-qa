# Anticipatory simulation question answering

**Evaluating Direct and Latent Fallback Predictors in Budget-Constrained, Anticipatory Tool-Based Simulation Question Answering**

Yuxin Zi (HPE Labs) · Ashraf Abdul-Muumin and Kaushik Roy (The University of Alabama)

[Project website](https://kauroy1994.github.io/anticipatory-simulation-qa/) · [Choose a tool](https://kauroy1994.github.io/anticipatory-simulation-qa/#experiment) · [Compare predictors](https://kauroy1994.github.io/anticipatory-simulation-qa/#results) · [Inspect forecasts](https://kauroy1994.github.io/anticipatory-simulation-qa/#forecast)

An agent observes a simulation and commits to at most *K* tools before it sees the question. If those tools cannot answer the question, a learned predictor supplies an estimate. We ask whether forecasting an intermediate representation helps, and how the evaluation protocol affects the answer.

## Reproduce the table comparisons

Use Python 3.9 or newer. The analysis uses only the standard library.

```bash
git clone https://github.com/kauroy1994/anticipatory-simulation-qa.git
cd anticipatory-simulation-qa
python3 verify.py
```

The script checks both CSVs against the website, recomputes weighted means within rounding tolerance, identifies the best matched predictors, checks the Plancraft boosting changes and counts policy reversals. Expect 17 answerers, 100,296 calls, 1,104 futures and 11 reversals. Open [docs/index.html](docs/index.html) locally for the offline explorer.

| Research question | How to read the evidence |
|---|---|
| Which predictor leads? | In [accuracy.csv](data/accuracy.csv), compare the five Single rows within each domain. The original pipelines differ in feature construction or targets. |
| Does the decoder matter? | In [forecasts.csv](data/forecasts.csv), compare native and matched linear readouts separately on true encodings and forecasts. |
| Can a forecast answer every question? | Compare Query and Future rows. For tethered load, matched JEPA answers 273 of 800 questions correctly but completes only two of 200 four-question sets. |
| Does tool selection affect rankings? | The last two columns of accuracy.csv subtract frequency-based selection accuracy from direct language-model selection accuracy in percentage points. The policies leave different calls unresolved. |
| Does boosting help? | Subtract each single-stage score from its four-stage counterpart. Plancraft JEPA gains 2.75 points while the direct MLP loses 4.04 points. |

## Evaluation units

The matrix crosses two acquisition policies, three language models, four prompt variants and budgets of 0, 1, 2, 3, 4, 6 or 10 tools. Each of 990 questions appears in 168 settings. Of 166,320 question–setting pairs, 100,296 reach a fallback. Calls are repeated observations, so they should not be treated as independent questions.

| Domain | Questions | Fallback calls |
|---|---:|---:|
| Plancraft | 496 | 51,744 |
| ScienceWorld | 194 | 21,466 |
| CLEVRER | 200 | 23,652 |
| SimPhysQA | 100 | 3,434 |

Pooled accuracy weights calls equally. Macro accuracy averages the four domain percentages. All accuracy columns are percentages. The separate study covers 4,816 queries about 1,104 futures. Its delta and interval columns report matched JEPA minus matched PCA–MLP in percentage points, with 95% source-group bootstrap intervals. We report differences computed before rounding.

## Scope of this release

This package supports analysis of reported aggregates. The demo replays a fixed case. The repository excludes training data, fitted models, private logs and the original setting archive. It cannot independently regenerate predictions or bootstrap intervals from raw simulations.

With an existing experiment export, run `python3 verify.py ICWM_2027_results.zip`. The optional check reads `matched_backup_by_setting.csv` and compares each named predictor’s domain scores, pooled and macro accuracy, and both policy gaps with the reported values. The required identifiers are dataset, model, prompt, budget, policy and gate. Each row also supplies calls and per-predictor correct counts.
