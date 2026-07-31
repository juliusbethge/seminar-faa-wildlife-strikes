# Methodology

## Prediction design

The task estimates reported aircraft damage conditional on a strike being represented in the restricted FAA reporting population. Eligible predictors describe circumstances a wildlife manager could specify before an outcome is known. Outcome descriptions, affected components, costs, downtime, and free text are excluded as leakage. `NUM_STRUCK` and `NUM_SEEN` are also excluded because they describe the realized collision and may depend on its investigation.

![Analytical pipeline from population definition to the locked later-period evaluation.](assets/methodology_pipeline.svg)

## Feature construction

The model uses 19 base predictors. In `SPECIES_GROUP`, species with at least 100 training strikes retain their name, rarer species fall back to FAA taxonomic group crossed with size, and unnamed wildlife falls back to size. This preserves long-tail information while ensuring every test observation has a training-derived representation. All levels and thresholds are fixed from training data.

| Group                 | Predictors                                                                         |
| --------------------- | ---------------------------------------------------------------------------------- |
| Animal                | `SPECIES_GROUP`, `SIZE`                                                            |
| Encounter             | `PHASE_OF_FLIGHT`, `HEIGHT`, `SPEED`, `DISTANCE`, `WARNED`                         |
| Timing and conditions | `INCIDENT_MONTH`, `TIME_OF_DAY`, `SKY`, `PRECIP_RAIN`, `PRECIP_FOG`, `PRECIP_SNOW` |
| Aircraft              | `AC_CLASS`, `AC_MASS`, `TYPE_ENG`, `NUM_ENGS`                                      |
| Geography             | `STATE`, `FAAREGION`                                                               |

## Preprocessing and missing values

Every transformation is fitted inside its validation fold. For linear and neural models, categorical gaps become an explicit `missing` level before one-hot encoding, categories occurring fewer than 20 times are grouped. Numeric variables are median-imputed and standardized. Tree models instead receive one integer code per categorical level, code unseen levels as `-1`, pass numeric variables without scaling and retain missing values for native branch handling.

Fourteen `MISSING_` indicators test whether form completeness contributes information. Training-period damage-rate ratios classified only those for precipitation, state, and FAA region as comparatively neutral. Full and restricted indicator sets were compared. This does not eliminate reporting artifacts because trees can infer missingness from native branches even without explicit indicators.

## Benchmarks and candidate models

All approaches use identical folds. Baselines measure progressively richer information, while four predictive families add flexibility.

| Group     | Configurations and purpose                                                                     |
| --------- | ---------------------------------------------------------------------------------------------- |
| Baselines | Prevalence, size, report-completeness count, species damage rate, smoothed species damage rate |
| Linear    | Unpenalized logistic regression, ridge, lasso, elastic net                                     |
| Trees     | Decision tree, random forest, histogram gradient boosting                                      |
| Neural    | Multilayer perceptrons with alternative hidden-layer structures and early stopping             |

The species damage rate benchmark predicts each species' training damage rate and assigns unseen species the overall prevalence. It is related to Dolbeer's Relative Hazard Score but is not the full published score, which also includes major damage and effect on flight.

## Validation and evaluation

The 2024–2025 test set remains unopened during development. Within 2010–2023, five expanding folds train on all years preceding a complete validation year. This custom procedure keeps validation after training and preserves the seasonal cycle. Records sharing an `EVENT_ID` remain together.

PR-AUC is primary because damage is rare and precision–recall evaluation is informative under imbalance [@saito2015]. Each period's prevalence is its no-skill reference. ROC-AUC assesses ranking, while Brier score, log loss, and decile calibration assess probability quality [@vancalster2019]. Paired 95% bootstrap intervals resample events rather than rows and capacity-based recall supports operational prioritization. The chronological design evaluates earlier models on later, non-overlapping data [@moons2015].

## Imbalance treatment and model selection

Untreated fitting is compared with class weighting, over-sampling, and under-sampling for representative linear and boosting models. Treatments are judged on PR-AUC and probability quality.

Five selection gates are fixed before testing. A candidate must beat the species damage rate benchmark and remain within 10% of the best Brier score. The highest remaining PR-AUC model becomes the accuracy candidate. Ties favor readable coefficients, then traceable splits, then feature-importance-only explanations [@rudin2019]. The selected and best interpretable models are refitted on all training observations, serialized, and frozen.

## Reproducibility

The pipeline records the data fingerprint, population, folds, comparisons, and frozen estimators. Shared functions give every candidate identical observations, folds, and metrics.

## Sources used in this draft

- `saito2015` — Saito, T., and Rehmsmeier, M. (2015). “The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets.” *PLOS ONE*, 10(3), e0118432. [https://doi.org/10.1371/journal.pone.0118432](https://doi.org/10.1371/journal.pone.0118432)

- `vancalster2019` — Van Calster, B., et al. (2019). “Calibration: The Achilles Heel of Predictive Analytics.” *BMC Medicine*, 17, 230. [https://doi.org/10.1186/s12916-019-1466-7](https://doi.org/10.1186/s12916-019-1466-7)

- `moons2015` — Moons, K. G. M., Altman, D. G., Reitsma, J. B., Ioannidis, J. P. A., Macaskill, P., Steyerberg, E. W., Vickers, A. J., Ransohoff, D. F., and Collins, G. S. (2015). “Transparent Reporting of a Multivariable Prediction Model for Individual Prognosis or Diagnosis: Explanation and Elaboration.” *Annals of Internal Medicine*, 162(1), W1–W73. [https://doi.org/10.7326/M14-0698](https://doi.org/10.7326/M14-0698)

- `rudin2019` — Rudin, C. (2019). “Stop Explaining Black Box Machine Learning Models for High Stakes Decisions and Use Interpretable Models Instead.” *Nature Machine Intelligence*, 1, 206–215. [https://doi.org/10.1038/s42256-019-0048-x](https://doi.org/10.1038/s42256-019-0048-x)
