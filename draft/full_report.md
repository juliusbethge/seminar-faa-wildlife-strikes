# Abstract

Historical species hazard rankings cannot account for variation in the circumstances of a wildlife strike. This study examines whether animal, aircraft and encounter characteristics improve prediction of reported aircraft damage and support prioritization under limited management capacity. The analysis uses 128,422 records from the FAA National Wildlife Strike Database between 2010 and 2025. Models were developed on 2010 to 2023 and evaluated chronologically on 23,038 records from 2024 and 2025. Baselines, linear models, tree ensembles and neural networks were compared using precision-recall performance and probability calibration. Histogram gradient boosting improved test PR-AUC from 0.360 for the species damage rate benchmark to 0.462 and produced well-calibrated probabilities at the highest risks in the test period. Animal size and species group provided most predictive information, while aircraft and encounter conditions added contextual resolution. At a 5% capacity threshold, selected scenarios contained 45.2% of damaging strikes with 52.7% precision. Scenario-based prediction can therefore complement established species rankings and concentrate attention within a defined capacity. The model estimates reported aircraft damage conditional on a strike being represented in the restricted FAA reporting population. It does not estimate strike occurrence or demonstrate the effectiveness of a management intervention.

# Introduction

Wildlife strikes create an uneven aviation risk. Many reports record no aircraft damage, while a smaller share involve operational disruption or repairs. Airport wildlife managers must concentrate limited monitoring and management capacity. FAA guidance therefore treats wildlife hazard management as a continuing responsibility [@faaAC32C].

Historical species rankings provide an established basis for this prioritization and remain relevant in current wildlife strike research [@ross2025]. They summarize the consequences previously associated with each species, but cannot account for variation in the aircraft and encounter conditions under which a strike occurs. This creates a role for conditional prediction that complements rather than replaces species knowledge.

This study asks:

*To what extent can animal, aircraft and encounter characteristics improve prediction of reported aircraft damage beyond a species damage rate benchmark in later FAA wildlife strike records and how can these predictions support capacity constrained prioritization?*

The analysis uses FAA wildlife strike records from 2010 to 2025. Model development ends in 2023, while 2024 and 2025 form the chronological test period. Every predictor must be available before damage is known. Baselines, linear models, tree ensembles and neural networks share one expanding validation design. The selected model is compared with an interpretable reference and the species damage rate benchmark.

The study makes four contributions. It predicts scenario level damage rather than a fixed score per species. It evaluates later years through precision recall, calibration and capacity based operating points. It tests whether explicit missingness indicators contribute information under voluntary reporting. It also quantifies the performance retained by an interpretable linear alternative.

The results indicate that conditioning on the scenario improves later-period risk prioritization beyond the species damage rate benchmark. This claim is limited to reported aircraft damage conditional on a strike being represented in the restricted FAA reporting population and does not cover strike occurrence or intervention effects.

The remainder of the report reviews relevant hazard and prediction research, defines the analytical population, describes model development, presents the held out results and discusses their operational meaning and limitations.


# Related Work

Relevant work covers species hazard rankings, multivariable prediction, and reporting validity. These streams establish the benchmark and research gap.

## Species hazard rankings

Dolbeer, Wright, and Cleary combined the shares of strikes causing damage, major damage, and an effect on flight into a Relative Hazard Score [@dolbeer2000]. DeVault et al. confirmed the importance of body mass and found multiple-animal strikes especially consequential for larger species [@devault2011]. Their later economic-risk extension added strike frequency and already excluded carcass-only records [@devault2018]. Seasonal updates and FAA guidance show that composite species rankings remain relevant [@ross2025; @faaAC32C]. However, they assign one historical score to a species. The benchmark here is a target-aligned species damage rate, not the complete published Relative Hazard Score.

## Multivariable prediction

Misra et al. predict FAA strike damage with six classifier families and identify size, impact height, speed, and aircraft mass as influential [@misra2022]. The available article information does not establish chronological validation, test prevalence, PR-AUC, or calibration. Putrada and Prabowo use a random split and fields such as effect on flight that are unavailable ex ante [@putrada2023]. Military evidence also shows that airframe and body mass interact [@pfeiffer2018]. Powell forecasts short-term strike occurrence or risk and is therefore complementary rather than a direct competitor [@powell2025]. This study instead limits predictors to scenario inputs and evaluates later calendar years with PR-AUC and calibration.

## Reporting validity

FAA reports are not representative of all collisions. Wright and Dolbeer estimated that 10.7–21.0% of known strikes entered the database [@wright2005]. The FAA states that damaging strikes are reported preferentially and that reporting differs across airport types [@faaAC32C]. A recent review also finds reporting standards misaligned with modern hazard management [@parsons2025]. This study therefore restricts the reporting population and audits missingness. This improves comparability but does not remove the unknown reporting probability.

## Comparison and research gap

| Study                      | Target          | Evaluation                 | Difference from this study                    |
| -------------------------- | --------------- | -------------------------- | --------------------------------------------- |
| Dolbeer et al. (2000)      | Species hazard  | Descriptive                | No scenario probability                       |
| Misra et al. (2022)        | Strike damage   | Not verified from abstract | No verified temporal, PR, or calibration test |
| Putrada and Prabowo (2023) | Strike damage   | Random split, ROC-AUC      | Uses non-ex-ante fields                       |
| Powell (2025)              | Occurrence/risk | Later-year holdout         | Different target and unit                     |
| This study                 | Scenario damage | 2024–2025 holdout          | PR-AUC, calibration, reporting audit          |

To the best of our knowledge, no published FAA database study combines circumstance-conditioned strike-damage probabilities with chronological evaluation, calibration, precision–recall assessment and an audit of reporting-population and missing-data artifacts.


# Data

## Source and unit of analysis

The analysis uses the FAA National Wildlife Strike Database [@faaDatabase]. The latest snapshot, retrieved on 29 July 2026, contains 350,156 rows and 102 columns spanning 2 January 1990 to 23 July 2026. The file is updated continuously. The unit is one strike record. Multiple records from the same event are retained and linked by `EVENT_ID` so resampling can keep them together.

## Analytical population

The population is restricted to comparable, manager-specifiable scenarios. The period begins in 2010 after a change in reporting regime and ends in 2025 because 2026 is incomplete. Records with `AIRCRAFT == UNKNOWN` or `PERSON == Carcass Found` are removed because they lack a comparable aircraft assessment. Animal size must also be known, but exact species identification is not required.

| Population step            |    Rows | Damage rate |
| -------------------------- | ------: | ----------: |
| Raw FAA snapshot           | 350,156 |       6.31% |
| + Complete years 2010–2025 | 242,456 |       4.41% |
| + Aircraft involved        | 165,109 |       6.45% |
| + Known animal size        | 128,422 |       7.06% |

The final population contains 9,072 damaging strikes. Species is named in 65.7% of records; the remainder retain a size class. The higher damage rate after filtering reflects removal of non-comparable records, especially carcass-found observations, rather than creation of additional damage cases.

## Outcome and temporal sample

The binary target `INDICATED_DAMAGE` records whether aircraft damage was reported. It is preferred to `DAMAGE_LEVEL`, whose coding changes sharply: among damaging strikes, the uncertain `M?` category rises from 19% in 2010 to 84% in 2025. A secondary target limited to substantial or destroyed aircraft has only 74 test positives and is therefore not used as a confirmatory outcome.

![Share of recorded damage grades by incident year. The changing composition makes the detailed severity code unsuitable as a temporally stable secondary target.](../outputs/figures/04_severity_grade_drift.png)

The chronological division uses 2010–2023 for training and 2024–2025 for testing. Damage prevalence falls from 7.34% to 5.83%, so test prevalence is the no-skill reference for test PR-AUC.

| Partition | Years     |    Rows | Damaging strikes | Prevalence | Unique events |
| --------- | --------- | ------: | ---------------: | ---------: | ------------: |
| Training  | 2010–2023 | 105,384 |            7,730 |      7.34% |       103,335 |
| Test      | 2024–2025 |  23,038 |            1,342 |      5.83% |        22,463 |

## Reporting and measurement limitations

The sample remains a reporting population, not a census. FAA guidance acknowledges preferential reporting of damaging strikes and differences across airport types [@faaAC32C]. Encounter fields are often incomplete, and completeness is associated with damage. Optional missing fields do not cause row exclusion; they are handled and audited in the modelling pipeline. The estimand is therefore reported aircraft damage conditional on a strike being represented in the restricted FAA reporting population, not damage among all real-world collisions.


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


# Results

## Model selection

The validation comparison selected histogram gradient boosting with 15 leaves and a learning rate of 0.05. Its mean PR-AUC of 0.494 exceeded 0.467 for the lasso reference and 0.394 for the species damage rate benchmark. The lasso retained 73% of the validation gain between the benchmark and boosting. Rebalancing did not improve the result. Over-sampling, class weighting and under-sampling reduced boosting PR-AUC to 0.489, 0.487 and 0.469 respectively. They also raised the Brier score from approximately 0.047 to between 0.121 and 0.133.

The leading neural network was close to boosting. Five paired annual folds did not resolve their difference, while an event bootstrap favoured boosting by a small margin. These uncertainty estimates answer different questions and did not fully agree. Boosting was selected because it led under both readings and had better probability calibration, not because the neural network was conclusively inferior. The boosted model and lasso were then frozen before the 2024 to 2025 test period was evaluated.

## Held out performance

The selected model achieved a test PR-AUC of 0.462. This was higher than 0.430 for lasso and 0.360 for the species damage rate benchmark. Event bootstrap intervals did not overlap between boosting and the benchmark. At a test prevalence of 5.83%, boosting delivered 7.93 times the PR-AUC of a no skill classifier. Its ROC-AUC reached 0.875 and its Brier score was 0.040.

| Model                         | PR-AUC |   95% interval | ROC-AUC | Brier | Log loss |
| ----------------------------- | -----: | -------------: | ------: | ----: | -------: |
| Boosting                      |  0.462 | 0.434 to 0.491 |   0.875 | 0.040 |    0.151 |
| Lasso                         |  0.430 | 0.402 to 0.461 |   0.870 | 0.041 |    0.155 |
| Species damage rate benchmark |  0.360 | 0.334 to 0.389 |   0.848 | 0.044 |    0.170 |

![Test performance of the frozen models. Bars show PR-AUC and event bootstrap intervals. The no-skill reference is the test prevalence of 5.83%.](../outputs/figures/07_test_performance.png)

Validation PR-AUC was higher at 0.494, but validation prevalence was also higher. ROC-AUC remained almost unchanged between validation and test. The held out evidence therefore shows no marked loss of ranking performance in the later period.

## Calibration and interpretability

Calibration was strongest at the ends of the risk distribution. In the highest predicted decile, mean predicted risk was 37.0% and observed damage was 36.5%. In the lowest decile, the corresponding values were 0.6% and 0.7%. The model slightly overpredicted some intermediate risks, including a bin with approximately 2.4% predicted risk and 1.3% observed damage. Its probabilities were therefore well aligned in the highest and lowest risk regions of the 2024–2025 test period, with moderate pessimism in part of the middle.

![Decile calibration of boosting and lasso on the 2024 to 2025 test period. Points closer to the diagonal indicate closer agreement between predicted and observed damage.](../outputs/figures/07_calibration.png)

Lasso retained 69% of the test gain from the benchmark to boosting, close to its validation estimate of 73%. It provided slightly weaker ranking and calibration in exchange for directly inspectable coefficients. The performance cost of choosing the interpretable reference was therefore measurable but limited.

## Information used by the model

Permutation importance in the latest validation year was concentrated in animal characteristics. Size was the dominant input, followed by species group and aircraft mass. Encounter context still contributed through height, speed, phase of flight and distance from the airport.

| Predictor       | Permutation importance | Operational role       |
| --------------- | ---------------------: | ---------------------- |
| Size            |                  0.318 | Animal consequence     |
| Species group   |                  0.112 | Potentially actionable |
| Aircraft mass   |                  0.055 | Operating context      |
| Height          |                  0.026 | Planning context       |
| Speed           |                  0.022 | Operating context      |
| Phase of flight |                  0.019 | Planning context       |
| Distance        |                  0.018 | Planning context       |

![Permutation importance for the selected boosted model in the latest validation year. Importance measures the loss of PR-AUC after one feature is shuffled.](../outputs/figures/05c_permutation_importance.png)

All 14 explicit missingness indicators had zero measured permutation importance. This is reassuring but does not establish that missingness played no role. The boosting model can route missing values through native branches even when an explicit indicator contributes nothing.

## Agreement with the species damage rate benchmark

The conditional model broadly preserved the established ordering of well observed species. Among 76 species represented by at least 200 strikes, its scenario ranking had a Spearman correlation of 0.88 with the species damage rate benchmark. The correlation fell to 0.60 among 84 species with fewer observations.

![Agreement between model based scenario hazard and the species damage rate benchmark for frequently and less frequently observed species.](../outputs/figures/07_species_rank_agreement.png)

The stronger agreement in the well observed group shows that the model recovers much of the species signal where direct evidence is abundant. Greater divergence among rarer species is consistent with less precise raw rates and with the model pooling information through size and taxonomic group. The comparison cannot determine which explanation accounts for each individual disagreement.

## Temporal and subgroup checks

Performance was stable across the two test years. PR-AUC was 0.455 in 2024 and 0.469 in 2025, while Brier scores were 0.0396 and 0.0403. This gives no indication that one test year alone generated the headline result.

Only 179 test records, or 0.78%, came from airports absent during training. Their prevalence was unusually high at 28.5% and their PR-AUC was 0.788. The subgroup is too small and atypical to support a general claim about transfer to new airports. A planned analysis of substantial or destroyed aircraft was also not reported because the test period contained only 74 positive cases.

## Operational concentration

Capacity based thresholds translated the ranking into alternative workloads. At 5% capacity, approximately 575 scenarios per test year were flagged. Their precision was 52.7% compared with a population prevalence of 5.83% and they contained 45.2% of all damaging strikes. Reducing capacity to 2% increased precision to 69.3% but reduced recall to 23.7%. Expanding it to 20% captured 78.0% of damaging strikes at a precision of 22.7%.

| Share flagged | Flagged per year | Precision | Recall |  Lift |
| ------------: | ---------------: | --------: | -----: | ----: |
|            2% |              229 |     69.3% |  23.7% | 11.89 |
|            5% |              575 |     52.7% |  45.2% |  9.05 |
|           10% |            1,151 |     36.5% |  62.7% |  6.27 |
|           20% |            2,303 |     22.7% |  78.0% |  3.90 |

![Precision and recall as the share of scenarios selected for intervention increases. Markers identify the four predefined capacity levels.](../outputs/figures/08_capacity_curve.png)

Constructed scenarios illustrate how this threshold can differentiate situations. Turkey vultures at the departure end received a predicted damage probability of 52.3%, deer on a runway at night 48.4% and a Canada goose flock crossing an approach path 31.4%. All exceeded the 5% capacity threshold of 29.7%. The same Canada goose flock beside a parked aircraft received 16.2% and did not. These examples vary specified inputs while holding remaining inputs at common training values. They demonstrate model behaviour rather than observed intervention effects or causal relationships.

# Discussion

## Principal finding

Conditioning on animal, aircraft and encounter characteristics improved prediction beyond the species damage rate benchmark. The advantage remained in the later test period and calibration was close at the highest risks. The result supports scenario-based prioritization within the restricted FAA reporting population. It does not show that the model covers every wildlife encounter or that acting on a high score prevents damage.

Boosting performed best, but lasso retained 69% of its test gain over the benchmark. This leaves a choice between a modest performance advantage and direct interpretability. Lasso suits decisions requiring transparent justification, while boosting suits performance first ranking.

## Relationship to earlier research

The importance of size and species is consistent with established research. Dolbeer et al. rank species from recorded consequences [@dolbeer2000]. DeVault et al. associate body mass with damage [@devault2011]. The present results support rather than replace this work. Size was the strongest predictor and rankings closely matched historical rates for common species.

The difference is the unit of prediction. A species score gives one historical value per animal, while this model estimates a probability for a specified situation. The importance of height, speed and aircraft mass agrees with earlier machine learning [@misra2022]. This study combines such inputs with chronological testing, calibration, precision recall evaluation and a reporting audit.

## Species and circumstance

Strong agreement among common species shows why existing tools remain valuable. Agreement was weaker for sparse species, which is compatible with noisier raw rates and pooling through size and taxonomic group. The comparison cannot determine the explanation for an individual species.

Circumstances complement species rather than rival it. Animal characteristics moved predictions most, yet encounter and aircraft context could move otherwise similar cases across an operating threshold. A fixed species score cannot make this distinction.

Pooling by size may stabilize rare species estimates, but it may also suppress genuine differences within a size class. Rare species scores are therefore estimates rather than precise facts.

## Operational interpretation

Capacity evaluation avoids imposing a universal cutoff. At 5% capacity, the selected group contained nearly half of all damaging test strikes. The appropriate point depends on staff, cost and the consequences of false alarms and missed damage.

The model supports ranking and triage but does not determine the response. Species presence can sometimes be influenced, while aircraft mass, speed and weather describe context. Phase, time and location indicate where attention may be useful.

The model does not establish that dispersal, habitat modification or warnings reduce damage. Prevented strikes are absent and actions were not assigned experimentally. A high score can justify attention, but not a claim about intervention benefit.

## Limitations

The central limitation is selection into the FAA database. Reporting is incomplete and damaging strikes are more likely to be reported [@wright2005; @faaAC32C]. The model estimates reported aircraft damage conditional on a strike being represented in the restricted FAA reporting population. It does not estimate risk per aircraft movement, wildlife encounter or unit of wildlife abundance. Population restrictions improve comparability but cannot recover the unknown reporting probability.

Explicit missingness indicators had no measurable importance, but boosting can still use native missing value branches. Separate indicators added no value, which does not prove that reporting completeness was irrelevant.

External validity is unresolved because almost all test records came from known airports. The small unseen group had unusually high prevalence, so its performance does not establish transfer. Changing severity codes left only 74 severe test cases. Moderate risks were also overestimated, so local recalibration may be needed.

## Further research

Future work should connect reports to aircraft movements and wildlife abundance. Prospective studies could test transfer and calibration. Hierarchical models could make rare species pooling and uncertainty explicit.

Intervention effectiveness requires repeated observations around management changes, ideally with comparable untreated airports. Until such evidence exists, the model can concentrate attention within reported strike scenarios but cannot prove that an action works.


# Conclusion

Species damage rates are useful, but they assign the same priority to every situation involving a species. This study tested whether animal, aircraft and encounter characteristics provide a more specific estimate of reported aircraft damage.

FAA strike reports from 2010 to 2023 were used for development, while 2024 and 2025 were reserved for testing. Boosting achieved a test PR-AUC of 0.462, compared with 0.360 for the species damage rate benchmark. Lasso retained most of this improvement and offers an interpretable alternative.

Animal size and species group remained the strongest sources of information. Aircraft mass, strike height, speed, phase of flight and distance added contextual resolution. The conditional model is therefore a complement to established species rankings rather than a replacement. Its main benefit appears when circumstances distinguish situations that a species score treats as identical.

Capacity evaluation showed how the ranking can concentrate limited resources. At 5% capacity, selected scenarios contained 45% of damaging test strikes. Airports must still choose their threshold according to staff, cost and the consequences of missed damage.

The claim remains bounded by the data. The model estimates reported aircraft damage conditional on a strike being represented in the restricted FAA reporting population. It does not estimate strike occurrence per aircraft movement and cannot show that dispersal, habitat modification or another management action prevents damage. Within these limits, scenario-based modelling can complement species hazard rankings and provide more targeted evidence for airport wildlife risk prioritization.

# Overview of Tools Used

Generative coding assistants were used during analysis and report preparation. The following table identifies each product and its role in the project.

| Technology utilized | Declared objective           | Operational application                                                                                                                                                                                           | Degree of integration                            |
| ------------------- | ---------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| Claude Code         | Research and project support | Used to support research, provide coding suggestions, assist with debugging, plan report chapters and revise language. All suggestions were reviewed by the author before inclusion and modified where necessary. | Regularly during analysis and report preparation |
| OpenAI Codex        | Research and project support | Used to support research, provide coding suggestions, assist with debugging, plan report chapters and revise language. All suggestions were reviewed by the author before inclusion and modified where necessary. | Regularly during analysis and report preparation |

Neither product is treated as an academic source. External claims are attributed to the original publications and numerical statements were checked against project outputs. The author remains responsible for the final report.

