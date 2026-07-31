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
