# Species Hazard Prediction for Airport Wildlife Management

**Advanced AI in Businesses and Organizations — seminar project**
Status as of 2026-07-30. Notebooks 01 to 04 complete. Modelling not started.

---

## 1. Research question

> Conditional on a wildlife strike occurring, how does the probability of aircraft
> damage depend on the species involved and the circumstances of the encounter —
> and how much of the apparent relationship in the FAA database is an artifact of
> how strikes are reported rather than of the strike itself?

The model estimates `P(damage | species, phase of flight, aircraft class, season, …)`.
It is applied **before any strike occurs**, to score scenarios an airport wildlife
manager can actually construct from field surveys.

---

## 2. Decision context

Per requirements §7.3:

| Question | Answer |
|---|---|
| Who uses the prediction? | Airport wildlife hazard manager; FAA regional safety office |
| What decision does it inform? | Where to spend a fixed mitigation budget — habitat modification, dispersal, patrol scheduling |
| When is it available? | Ex ante. Species presence is known from wildlife surveys; no strike need have occurred |
| What action could change? | Prioritisation of species and seasons for mitigation at a given airport |
| Cost of errors | False negative: an unmitigated hazard species causes a damaging strike. False positive: mitigation effort spent on a harmless species |
| Which model properties matter? | Interpretability above all — a manager must be able to see and defend *why* a species ranks high. Calibration matters more than raw discrimination, because the output feeds a ranking |

The prediction is genuinely unknown at the decision point. This distinguishes it
from scoring strikes that have already happened, where the operator already knows
whether the aircraft was damaged.

---

## 3. Positioning against prior work

Dolbeer et al. (2000), *Ranking the Hazard Level of Wildlife Species to Aviation*,
established the standard method: rank species by the **percentage of strikes in the
FAA database that caused damage**. It remains the reference approach, extended most
recently by Ross et al. (2025) to seasonal differences.

This project improves on it in three ways:

1. **Multivariate conditioning.** The published rankings are univariate. A species
   struck mainly on approach at low speed appears safer than one struck at cruise
   for reasons unrelated to the animal. Conditioning on phase of flight, aircraft
   class, height and speed separates species hazard from its confounders.
2. **Out-of-sample temporal validation.** The published rankings are descriptive;
   no one has tested whether they hold on data from a later period. A chronological
   split does exactly that.
3. **A correction to the method itself.** Computing damage percentages over the raw
   database — which is what the standard method does — mixes in records where damage
   was structurally impossible (see §5.3). That biases species hazard estimates, and
   biases them unevenly across species. This is the project's methodological
   contribution and rests on the audit in notebook 02.

**References**
- Dolbeer, R. A., Wright, S. E., & Cleary, E. C. (2000). Ranking the hazard level of
  wildlife species to aviation. *Wildlife Society Bulletin*.
  <https://canadianbirdstrike.ca/wp-content/uploads/2018/02/Dolbeer_et_al_2000_0.pdf>
- Ross, et al. (2025). Assessing relative hazard, risk, and seasonal differences of
  wildlife-aircraft collisions. *Wildlife Society Bulletin*.
  <https://wildlife.onlinelibrary.wiley.com/doi/full/10.1002/wsb.1609>
- TRIPOD (2015), on temporal versus random splits.
  <https://www.acpjournals.org/doi/10.7326/m14-0698>

---

## 4. Data

| | |
|---|---|
| Source | <https://wildlife.faa.gov/assets/database_excel.zip> |
| Archive SHA-256 | `6f6b48ed96a3a690f2f7911187172c6900daf3243cd60a4f464c5bd9de5ec817` |
| Server `Last-Modified` | Fri, 24 Jul 2026 |
| Retrieved | 2026-07-29 |
| Raw shape | 350,156 rows × 102 columns |
| Date range | 1990-01-02 … 2026-07-23 |

Acquired by `scratch/download_raw_data.py`, converted to
`data/raw/faa_full.parquet` (46.2 MB) by notebook 01. The FAA database is updated
continuously; the checksum identifies the exact snapshot these results rest on.

---

## 5. Audit findings

All figures produced by `notebooks/02_audit_and_population.ipynb` and
`notebooks/03_exploratory_analysis.ipynb` on the snapshot above.

### 5.1 Structure and integrity

- 3 constant columns (`REPORTED_NAME`, `REPORTED_TITLE`, `TRANSFER`);
  `NR_FATALITIES` is 100% missing.
- `INDEX_NR` repeats for 8 incidents (16 rows) — the same event logged twice with
  different species labels (`Squirrels` / `Tree squirrels`).
- **10,440 groups (24,382 rows, 7.0%)** share date + airport + operator + species.
  Correlated records that must not straddle the train/test boundary.
- Dates are clean: 0 unparseable, 0 disagreements with `INCIDENT_YEAR`.
- Coordinates are clean: 14 unparseable latitudes, 4 longitudes, **0** out of range.
- Physical values are largely plausible: 1 record above 600 knots, 652 with
  out-of-service above 365 days, 74,560 at ground level (legitimate).

### 5.2 Target

`INDICATED_DAMAGE` is binary and never missing; prevalence 6.31% over the full file.

`DAMAGE_LEVEL` codes severity, confirmed against cost and downtime:

| Code | Meaning | Records | Median repair cost | Median days out of service |
|---|---|---:|---:|---:|
| `N` | None | 204,910 | $317 | 1 |
| `M` | Minor | 8,787 | $5,596 | 18 |
| `M?` | Uncertain | 8,821 | $20,321 | 30 |
| `S` | Substantial | 4,408 | $68,932 | 72 |
| `D` | Destroyed | 91 | $253,266 | 2,328 |

**`DAMAGE_LEVEL` determines `INDICATED_DAMAGE`** with 7 exceptions in 350,156 rows,
all from the incomplete 2026 partial year. It is the target restated, not a feature.

Blank `DAMAGE_LEVEL` (123,139 rows) is **not** the same as `N`: 79.0% have an
unidentified aircraft, against 0.4% for `N`. Blank means no aircraft was assessed.

### 5.3 Reporting artifacts — the core finding

| Group | Rows | Damage rate |
|---|---:|---:|
| `PERSON == "Carcass Found"` | 96,099 | **0.0000** |
| `AIRCRAFT == "UNKNOWN"` | 98,252 | 0.0011 |
| Aircraft identified | 251,904 | 0.0873 |

27% of the database consists of records where damage was structurally impossible —
an animal was found on the ground, with no aircraft involved. Including them
deflates every species' apparent hazard, and does so unevenly.

**Missingness alone predicts the target.** Count of missing fields per row gives
ROC-AUC **0.711** (in-sample), spanning a 146× range in damage rate:

| Missing fields | Rows | Damage rate |
|---|---:|---:|
| 7–17 | 53,270 | 14.6% |
| 30–36 | 86,468 | 0.27% |
| 36–43 | 13,455 | 0.10% |

**Single fields carry most of the signal** (in-sample ROC-AUC): `SIZE` 0.751,
missing-field count 0.711, aircraft identified 0.647.

### 5.4 Temporal structure

**Seasonality dominates the trend.** Damage rate ranges 2.24% (July) to 7.66%
(March) — a **3.4×** swing, against only **1.3×** across 2015–2025. Volume moves
inversely, peaking in migration season with low-consequence records.

**Reporting regime break at 2010:**

| | 1990–2009 | 2010–2026 |
|---|---:|---:|
| Damage rate | 11.0% | 4.41% |
| Aircraft `UNKNOWN` | 19.2% | 31.7% |
| `FAA Form 5200-7` (paper) | 38.2% | 1.3% |
| `FAA Form 5200-7-E` (electronic) | 28.5% | 75.9% |

The reporting instrument changed. Electronic filing enlarged the denominator with
low-consequence records; the damage rate halves as a result, not because aircraft
became safer.

**Label maturity.** `LUPDATE` lag is a median of 133 days, 75th percentile 385 days.
2026 is structurally incomplete — 9 records in June 2026 against 2,180 in June 2025.

### 5.5 Leakage in free text

`REMARKS` states the outcome rather than describing the encounter:

| Keyword | Remarks containing | Damage rate present | absent |
|---|---:|---:|---:|
| `CRACK` | 1,170 | 90.7% | 6.0% |
| `REPAIR` | 2,135 | 89.4% | 5.8% |
| `NO DAMAGE` | **58,287 (16.6%)** | 1.0% | 7.4% |

`REMARKS` and `COMMENTS` are excluded from the feature set.

---

## 6. Design decisions

### Population

| Filter | Rows remaining | Damage rate |
|---|---:|---:|
| All records | 350,156 | 6.31% |
| 2010–2025 (post regime break, excluding incomplete 2026) | 242,456 | 4.41% |
| Aircraft involved (not `UNKNOWN`, not `Carcass Found`) | 165,109 | 6.45% |
| Animal size known (`SIZE` is not null) | **128,422** | **7.06%** |

Each exclusion is justified by §5.3 and must be stated explicitly in the report —
the difference between the naive and restricted populations *is* the methodological
contribution. The damage rate rises because records that were never candidates for
a positive are being removed, not because the signal is being inflated.

**Why the last filter is size, not species identification.** Only 84,404 of the
aircraft-involved records name a species. The other 80,705 are logged as
`Unknown bird`, and 44,018 of those still record a size — `Unknown bird - large`
and its siblings. Size separates the target strongly within that group (2.2% /
11.5% / 31.3% for small, medium, large), so discarding them would throw away usable
signal. What is dropped is the 36,687 records where nothing at all is known about
the animal, which correspond to no scenario a manager could specify.

Consequence: **65.7% of the modelling population carries a named species**, the rest
a size class only, and the feature encoding has to degrade gracefully between the
two. Note also that within a size class, named-species strikes damage more often
(Large 41.3% vs 31.3%). Remains collection drives identification (91.7% vs 12.1%)
but is barely associated with damage (6.69% vs 6.23%), so this is unlikely to be
selection on the outcome — more plausibly `Large` is measured more precisely when it
comes from a species code than from a reporter's estimate. It belongs in
limitations.

### Target

`INDICATED_DAMAGE` (binary). Prevalence 7.06% on the modelling population
(9,072 damaging strikes of 128,422).

Secondary analysis: `DAMAGE_LEVEL ∈ {S, D}` — the ICAO/NTSB threshold — as a
robustness check that results are not an artifact of a lenient damage definition.

**That check cannot be run as specified.** Among damaging strikes, the share graded
`M?` rises from 19% in 2010 to 84% in 2025 while `INDICATED_DAMAGE` stays flat across
the same years. Every damaging strike carries a grade, so this is not missingness. It
is a change in coding practice, and it lands in the middle of the training window. The
test period holds **74 positives**, not the 200 to 250 assumed above.

`DAMAGE_SEVERE` is still built and written so the drift can be reported as a finding,
but the robustness check resting on it needs reframing or dropping. It also
strengthens the primary target: `INDICATED_DAMAGE` is the one outcome column in this
database that means the same thing in 2025 as it did in 2010.

### Features

The criterion is not "known in advance", because nobody knows the circumstances of a
strike that has not happened. The manager **specifies** them, as in "strikes on
approach, in daylight, on turbofan aircraft". A column is usable if it describes **the
situation in which a strike could occur**, and barred if it describes **the collision
itself**.

19 features survive that test:

| Group | Features |
|---|---|
| Animal | `SPECIES_GROUP` (160 levels), `SIZE` |
| Encounter | `PHASE_OF_FLIGHT`, `HEIGHT`, `SPEED`, `DISTANCE`, `WARNED` |
| Timing and conditions | `INCIDENT_MONTH`, `TIME_OF_DAY`, `SKY`, `PRECIP_RAIN`, `PRECIP_FOG`, `PRECIP_SNOW` |
| Aircraft | `AC_CLASS`, `AC_MASS`, `TYPE_ENG`, `NUM_ENGS` |
| Geography | `STATE`, `FAAREGION` |

Only the animal block, the month and the aircraft block are effectively always
present. Everything describing the encounter runs 17% to 54% missing, which matches
how the model will be used: a manager knows the animal and the season, not the
circumstances of a future strike.

Excluded, with reasons: `DAMAGE_LEVEL` (target restated), `STR_*`/`DAM_*`/`ING_*`
(post-assessment), `COST_*`/`AOS` (post-assessment), `REMARKS`/`COMMENTS` (state the
outcome), `NUM_STRUCK`/`NUM_SEEN` (collision attributes, see below), `AIRPORT_ID`
(identifier, see below), constant columns. 63 of 102 columns are excluded in total.

#### Species encoding, which degrades to size

| Level | Applies to |
|---|---|
| the species name | 108 named species with at least 100 training strikes |
| `Group <letter>, <size>` | rarer named species, grouped by the leading character of `SPECIES_ID`, the FAA taxonomic code |
| `Unnamed, <size>` | records carrying no species name |

Every fallback level is defined by size, which is present on every row by
construction, so **zero levels appear only in the test period** and the model never
meets an animal it has no level for. Collapsing 810 species to 160 levels costs
nothing out of sample and gains slightly: test ROC-AUC **0.8479** for the grouped
encoding against **0.8446** ungrouped and **0.7779** for size alone.

The taxonomic fallback matters. It keeps waterfowl apart from perching birds in the
tail instead of pooling everything medium, which a size-only fallback would do.

#### Three exclusions decided on measurement

**`AIRPORT_ID` is an identifier, not a feature.** Damage rates differ widely across
airports, but the effect does not survive out of sample well enough to justify 2,207
levels. A per airport rate learned on the training period reaches test ROC-AUC
**0.5708** with 154 usable levels, against **0.5905** for `STATE` with 58. It is
carried through for grouping correlated records and for the airport transfer check.

**`NUM_STRUCK` describes the collision, not the situation.** It is fixed at the moment
of impact, at the same instant as the damage. The measurements agree: within a single
species, a damaging strike is up to **2.16 times** more likely to be logged as
multi-bird, and that cannot be separated into genuine causation and the damage
investigation finding carcasses a glancing hit never produces. Crossed with the
species encoding it moves test ROC-AUC from 0.8479 to 0.8486, and standalone it
reaches 0.5419. Flocking is in any case a species property `SPECIES_GROUP` already
carries, from 62% multi-bird for snow bunting to 1% for coyote. `NUM_SEEN` goes with
it on the same grounds, and is 47.7% missing besides.

**`WARNED` stays, with its `Unknown` recoded to missing.** A warning precedes the
strike, and it is the most directly actionable variable in the set, which serves the
explanation-to-action requirement. Warned strikes damage less within every size class,
at 0.80, 0.91 and 0.64 of the unwarned rate for large, medium and small, and the
contrast holds across the split at 0.675 in training against 0.635 in test.

Its `Unknown` level was a form completeness proxy rather than a third answer: those
reports carry 22.2 missing fields on average against 18.4 and 18.8 for the other two,
and leave phase of flight blank on 33.0% of rows against 3.8% and 7.5%. Left as a
level, that artifact would sit inside the values, where the robustness check cannot
reach it. Recoding moves it into `MISSING_WARNED`, measured at 0.82, where the check
can switch it off.

Note that `SPECIES` and `SIZE` are legitimate here precisely because the framing is
ex ante — they are the scenario being conditioned on, not post-hoc predictors of it.
Limitation to state: training-set species come from laboratory identification of
remains, whereas deployment species come from field surveys, so deployment inputs
are noisier.

#### Missing values, and why nothing is dropped for sparsity

No candidate feature is excluded for being mostly empty, because sparsity turned out
to be unrelated to whether a column is safe to use.

Nothing is imputed at feature construction either. The model families to be compared
disagree about missing values, so fixing one strategy beforehand would prejudge the
comparison. A gradient-boosted tree sends missing rows to whichever side of a split
reduces the loss, which means it reads missingness whether asked to or not. A logistic
regression cannot accept a missing value at all and needs one supplied first.

The criterion that does matter is whether a field's *missingness* predicts the
target. Notebook `02` established that form completeness alone predicts damage, so a
missing value indicator can smuggle that artifact back in after the population
filter removed it. Measured on the modelling population in notebook `03` section 3:

| Feature | Missing | Damage when missing | when present | Ratio | Indicator |
|---|---:|---:|---:|---:|---|
| `SPEED` | 56.3% | 4.96% | 9.78% | **0.51** | leaks artifact |
| `PHASE_OF_FLIGHT` | 18.3% | 4.10% | 7.73% | **0.53** | leaks artifact |
| `HEIGHT` | 30.4% | 4.91% | 8.01% | 0.61 | leaks artifact |
| `TIME_OF_DAY` | 21.9% | 5.01% | 7.64% | 0.66 | leaks artifact |
| `SKY` | 28.5% | 5.51% | 7.68% | 0.72 | leaks artifact |
| `STATE` | 21.1% | 6.73% | 7.15% | 0.94 | safe |
| `PRECIPITATION` | **95.0%** | 7.05% | 7.28% | **0.97** | safe |
| `DISTANCE` | 41.4% | 7.41% | 6.82% | 1.09 | safe |

`PRECIPITATION` is the emptiest column in the project and the cleanest by this
measure, while `SPEED` and `PHASE_OF_FLIGHT` are far more complete and far more
contaminated. Where it is recorded it also carries a plausible effect, with fog at
10.3% against a 7.06% base rate.

**The rule, and a correction to it.** Keep every candidate feature. Add a missing
value indicator only where the ratio falls inside the band 0.85 to 1.15, which means
**`PRECIPITATION`, `STATE` and `FAAREGION`**.

`DISTANCE` was expected to be a fourth and is not. Its ratio is 1.09 on the whole
population, as the table above shows, but **1.16 on the training period alone**, which
is outside the band. The table is computed on the full population, so reading the rule
off it would have been a decision made partly with test data. The rule is applied to
training rows only, like every other quantity that shapes an encoding.

All 14 indicators are built and written out regardless. A verdict of "leaks artifact"
applies only to the derived `MISSING_` column and never to the feature: `SPEED` remains
a feature and every recorded speed is still used. What the verdict says is that the
*absence* of a speed tells you more about the report than about the strike.

**Robustness check this produces.** One fit free to use every indicator, against one
restricted to the neutral three. The gap measures how much performance came from
reporting behaviour rather than from the strike itself, which is the report's central
argument in miniature.

**Dropping the leaky indicators is not sufficient on its own.** A model that reads
missing values directly still finds the artifact in the fields themselves once the
indicator column is gone. The restricted fit must therefore also supply values for
those fields, fitted on training rows like everything else. Supplying a value changes
only entries that were already empty, so every recorded value stays in play and only
the missingness is hidden. This is a requirement on the modelling step that did not
exist before.

### Split

- **Window** 2010–2025. Exclude 2026 (incomplete) and pre-2010 (different regime).
- **Chronological**, train ≤ 2023 / test 2024–2025, in whole calendar years —
  seasonality is 3.4× and would otherwise dominate a mid-year boundary.
- **No deduplication.** The soft key includes the incident date and the split is on
  whole calendar years, so **zero of the 2,301 multi-record events straddle the
  boundary**. An `EVENT_ID` is carried on every row instead, so cross-validation and
  the bootstrap can respect the grouping without discarding genuine multiple strikes.
- **`TimeSeriesSplit`** (expanding window) for cross-validation inside the training
  period. Plain K-fold would reintroduce the leakage the outer split prevents.
- **Second design**: `GroupShuffleSplit` on `AIRPORT_ID` with asserted zero overlap,
  answering a different question — does this transfer to unseen airports?
- **Sensitivity check** on label maturity: report test metrics for 2024 alone
  alongside 2024–2025.

### Metrics

PR-AUC as headline, with test-set prevalence stated as the baseline (train and test
prevalence differ by ~20%, so the pooled figure would mislead). Plus ROC-AUC,
Brier score and calibration curve, bootstrap 95% CIs, and recall@k for the
allocation framing.

---

## 7. Alternatives considered and rejected

Recorded so the reasoning is not lost.

| Option | Evidence | Verdict |
|---|---|---|
| **Strike-level damage prediction, no reframing** | 165k rows, strong signal | **Rejected.** The operator already knows whether the aircraft was damaged. No decision it could inform |
| **Airport-month: will a damaging strike occur?** | 66,048 panel rows. Exposure alone ROC-AUC **0.7527**; adding season and lagged damage reaches 0.7609 (**+0.008**). Recall@20 is *worse* than exposure alone (20.4% vs 24.6%) | **Rejected.** Collapses to ranking airports by traffic. Month-of-year cannot discriminate between airports within a month |
| **Airport damage *rate* with exposure offset** | Overdispersion only 1.21× binomial; year-to-year r = 0.344; decade-to-decade r = 0.475 | **Viable but thin.** A real persistent airport effect, small relative to noise, ~244 effective units |
| **Downtime (`AOS`) or cost prediction** | `AOS` present for 3,293 of 10,690 damaging strikes (30.8%) — but also for 8,989 *non-damaging* ones. `COST_REPAIRS` 2,677; `EFFECT` 2,899; `NR_INJURIES` 114 | **Rejected.** Field presence is a reporting artifact, not a consequence |
| **Substantial-damage (`S`/`D`) as primary target** | 1,499 positives in the 2010–2025 aircraft-involved window; ~200–250 in test | **Demoted to secondary.** Too few test positives for tight CIs as the headline |

---

## 8. Decisions, settled and open

### Settled during feature construction

| Question | Answer | Evidence |
|---|---|---|
| Species long tail | Frequency threshold of 100 training strikes for the head, FAA taxonomic group crossed with size for the tail | Grouped 0.8479 vs ungrouped 0.8446 vs size only 0.7779, test ROC-AUC |
| Indicators on the leaky fields | No. Only `PRECIPITATION`, `STATE` and `FAAREGION` get one. The fields themselves are kept and used by value | Ratios measured on training rows, band 0.85 to 1.15 |
| Species encoding for unnamed records | One column, falling back to taxonomic group crossed with size, then to size alone | Zero test-only levels by construction |
| Duplicate resolution | None needed. `EVENT_ID` carried for grouping instead | Zero of 2,301 multi-record events cross the boundary |

### Settled during modelling

| Question | Answer | Evidence |
|---|---|---|
| Model families to compare | Baselines, linear with three penalties, single tree, random forest, boosting, neural network. Scikit-learn throughout, no further dependency | Five families on identical folds |
| How the restricted fit supplies values | Not needed for the selected model. A tree reads missingness off the NaN branch, so dropping all 14 indicators changes the score by nothing to four decimals on every fold | Boosting with 33 features against 19, fold by fold |
| The `{S, D}` robustness check | Dropped, and reported as a limitation. 74 test positives cannot support a metric | Grade `M?` rises 19% to 84% across the study period |
| Imbalance treatment | None. Untreated wins on both families, and rebalancing roughly triples the Brier score while barely moving the ranking | Four treatments on two models |
| Selected model | Boosting, 15 leaves, learning rate 0.05, on integer coded categories | Five gate rule fixed before the numbers were seen |
| Interpretable reference carried alongside | Lasso at `C=1`, holding 73% of the achievable gain on validation and 69% on test | Declared before the test set was opened |
| Operating point | Set by capacity rather than by convention, reported across four budgets rather than fixed at one | Capacity comes from the airport, not the data |

### Still open

1. **The report and the video**, which are the remaining deliverables.
2. **Restoring the leakage assertions** removed from `04`, since leakage control is an
   explicit requirement and the construction currently carries the protection without
   the proof.
3. **A sweep of the writing rules over this file**, which contains em dashes and
   semicolons written before those rules existed.

---

## 9. Notebook structure

### The organising principle

Each notebook has a one-sentence contract, and the boundary between them is
**row selection versus value transformation**:

- `02` **selects rows** — it decides which population is studied, and never changes
  a value. No parsing, imputation, encoding, or feature construction.
- `04` **transforms values** — and never drops a row for population reasons.

Any question about the data therefore has one obvious owner, and the population
cannot silently diverge between notebooks.

### Pipeline

| Notebook | Status | Input | Output |
|---|---|---|---|
| `01_data_preparation` | **done** | `data/raw/download/database_excel.zip` | `data/raw/faa_full.parquet` |
| `02_audit_and_population` | **done** | `faa_full.parquet` | `data/derived/population.parquet` |
| `03_exploratory_analysis` | **done** | `population.parquet` | tables and figures only |
| `04_features_and_split` | **done** | `population.parquet` | `data/derived/train.parquet`, `test.parquet` |
| `05a_baselines` | **done** | `train.parquet` | `outputs/05a_cv_baseline.csv` |
| `05b_linear_models` | **done** | `train.parquet` | `outputs/05b_cv_linear.csv` |
| `05c_tree_ensembles` | **done** | `train.parquet` | `outputs/05c_cv_tree.csv` |
| `05d_neural_network` | **done** | `train.parquet` | `outputs/05d_cv_neural.csv` |
| `05e_class_imbalance` | **done** | `train.parquet` | `outputs/05e_cv_imbalance.csv` |
| `06_model_selection` | **done** | `outputs/*_cv_*.csv`, `train.parquet` | `outputs/06_selection.csv`, `06_final_model.joblib` |
| `07_final_evaluation` | **done** | `test.parquet`, `06_final_model.joblib` | `outputs/07_test_results.csv`, `07_species_hazard.csv` |
| `08_decision_support` | **done** | `test.parquet`, `06_final_model.joblib` | `outputs/08_operating_points.csv`, `08_scenarios.csv`, `08_feature_roles.csv` |

Every output file is prefixed with the notebook that wrote it, so the directory sorts
in pipeline order and any result can be traced to one place without opening it.

Two modules are shared rather than copied into each notebook. `modelling.py` holds the
folds, the metrics, the two preprocessing routes, the benchmark estimator and the
recording helpers, which is what makes every comparison in the project a like for like
one. `plotstyle.py` holds the palette, so the figures read as one set.

### Section structure

**`01_data_preparation`** — 13 cells
1. Locate and fingerprint the raw archive (SHA-256)
2. Load the workbook from inside the zip
3. Cast mixed-type columns to string, with a pre-cast type report
4. Write the Parquet table
5. Optional round-trip check

**`02_audit_and_population`** — 41 cells. Runs evidence → decision → proof → persist.
1. Column inventory
2. Record integrity — duplicates, near-duplicates, field validity
3. Candidate targets — definition options, `EFFECT` recorded and rejected
4. Temporal structure — by year, seasonality, 2010 regime break
5. Reporting channel and population structure
6. Column families and prediction timing
7. Free-text and identifier columns — outcome words in the narrative
8. **Population definition** — the filter chain
9. **Does the restriction actually work?** — adversarial diagnostics across the chain
10. Write the modelling population
11. What this notebook settles

**`03_exploratory_analysis`** — 35 cells
1. Species hazard — ranking with Wilson intervals, concentration, long tail
2. Size class, and what species adds on top of it, including hazard by phase of flight
3. Feature availability, and whether each field's missingness leaks the reporting artifact
4. How each feature relates to the target — categorical, binned numeric, seasonality, airport spread
5. Single-field power
6. The chronological split in prospect — train against test period
7. What this suggests for modelling

Figures are drawn from the shared palette in `notebooks/plotstyle.py`.

**`04_features_and_split`** — 33 cells
1. The feature contract — situation versus collision, exclusion by prefix family
2. Targets — primary, plus the severity grade drift
3. Value parsing — whitespace, numeric coercion, `PRECIPITATION` as multi-label
4. Encoding species so it degrades to size
5. Categorical encoding — levels fixed from the training period
6. Missing values, and which of them may be flagged
7. Correlated records — `EVENT_ID`, and whether any crosses the boundary
8. The chronological split
9. Write the modelling tables
10. What this notebook settles

Outputs are typed tables rather than a one hot matrix, because the families to be
compared want different encodings. Column roles are readable from the names: the
`MISSING_` prefix marks an indicator, `INDICATED_DAMAGE` and `DAMAGE_SEVERE` are the
targets, `INDEX_NR`, `INCIDENT_YEAR`, `AIRPORT_ID` and `EVENT_ID` are identifiers, and
every remaining column is a feature.

**`05a_baselines`** — 12 cells
1. The validation protocol — expanding window folds on whole calendar years
2. The primary metric, named before anything is compared
3. Five baselines — prevalence, `SIZE` only, missing-field count, the Dolbeer ranking,
   the Dolbeer ranking shrunk
4. What this sets

**`05b_linear_models`** — 19 cells
1. Preprocessing, and why it lives inside the fold
2. Ordinary least squares, and why the rest of the family exists
3. The family — ridge, lasso and elastic net as one `l1_ratio` dial
4. What the reference model says
5. What this family settles

**`05c_tree_ensembles`** — 21 cells
1. What a tree needs instead — ordinal codes, no scaling, no imputation
2. A single tree, and where it breaks
3. Random forest
4. Boosting, including how the categories reach it
5. Where the model gets its information — permutation importance
6. The missingness indicators, put to the test
7. What this family settles

**`05d_neural_network`** — 11 cells
1. Preprocessing, and the one setting that matters
2. Against everything measured so far
3. What this settles

**`05e_class_imbalance`** — 10 cells
1. The distribution, and what was already done about it
2. Four treatments — untreated, class weighting, under-sampling, over-sampling
3. What this settles

**`06_model_selection`** — 16 cells
1. The selection rule, fixed in advance
2. How much of this is noise — paired folds and a record level bootstrap
3. Applying the rule, gate by gate
4. What this settles

**`07_final_evaluation`** — 19 cells
1. Headline results, and why they look lower
2. Calibration
3. Comparing to the Dolbeer ranking
4. Robustness, and what could not be checked
5. What this settles

**`08_decision_support`** — 16 cells
1. Where to draw the line, and what the capacity model leaves out
2. Scoring a situation that has not happened yet
3. From explanation to action
4. What this settles

### Data artifacts

| Path | Written by | Contents |
|---|---|---|
| `data/raw/download/database_excel.zip` | `scratch/download_raw_data.py` | Untouched FAA download, 129.4 MB |
| `data/raw/faa_full.parquet` | `01` | Faithful full conversion, 350,156 × 102, 46.2 MB |
| `data/derived/population.parquet` | `02` | Filtered rows, all columns, 128,422 × 102, 23.1 MB |
| `data/derived/train.parquet` | `04` | 105,384 rows x 39 columns, 2010 to 2023, 2.4 MB |
| `data/derived/test.parquet` | `04` | 23,038 rows x 39 columns, 2024 to 2025, 0.5 MB |
| `outputs/05?_cv_*.csv` | `05a` to `05e` | Per fold scores, one file per family, 53 models in total |
| `outputs/06_selection.csv` | `06` | The selected model, the interpretable reference and the benchmark |
| `outputs/06_final_model.joblib` | `06` | Both models, refitted on the whole training period and frozen |
| `outputs/07_test_results.csv` | `07` | Test metrics with bootstrap intervals |
| `outputs/07_species_hazard.csv` | `07` | 160 species, model hazard against the Dolbeer rate |
| `outputs/08_*.csv` | `08` | Operating points, scored scenarios, feature roles |

### Consistency guards

`03` asserts the population it loads has 128,422 rows and a prevalence of 0.0706, so
if `02`'s filter changes without `03` being revisited the notebook fails loudly rather
than quietly describing a different dataset.

`04` carries no assertions. It was built with a drift guard and a block of leakage
checks covering the excluded columns, the whole-year split, event grouping and
categorical levels, and these were removed by choice. The protections they proved are
still in the construction itself: `FEATURES` is built by subtraction from the excluded
set, so an excluded column cannot reappear, and categorical levels are fixed from
training rows, so a test-only level cannot appear either. What is gone is the proof
that ran every time. Worth restoring before submission, since leakage control is an
explicit requirement.

---

## 10. Requirements mapping

| Requirement | Where satisfied |
|---|---|
| §7.2 supervised learning, predictors precede decision point | §1, §2 — ex ante scenario scoring |
| §7.3 decision relevance | §2 |
| §8.3 leakage controls | §5.5, §6 feature exclusions |
| §8.4 data documentation | §4, notebook 01 provenance cell |
| §9.1 exploratory analysis | notebook 02 |
| §9.2 model comparison | notebooks 04–05 |
| §10.1 split strategy | §6, justified against TRIPOD |
| §10.3 metrics | §6 |
| §10.4 class imbalance | 7.06% prevalence; PR-AUC and calibration |
| §10.5 statistical significance | bootstrap CIs |
| §10.6 robustness | `S`/`D` secondary target, group split, label-maturity check |
| §11 interpretability | logistic reference model; permutation importance; species ranking |
| §11.4 explanation to action | Species and size are contextual; habitat management and seasonal scheduling are the actionable levers |
