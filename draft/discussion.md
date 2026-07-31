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

## Sources used in this draft

- `dolbeer2000` — Dolbeer, R. A., Wright, S. E. and Cleary, E. C. (2000). “Ranking the Hazard Level of Wildlife Species to Aviation.” *Wildlife Society Bulletin*, 28(2), 372–378. [Full text](https://canadianbirdstrike.ca/wp-content/uploads/2018/02/Dolbeer_et_al_2000_0.pdf)

- `devault2011` — DeVault, T. L., Belant, J. L., Blackwell, B. F. and Seamans, T. W. (2011). “Interspecific Variation in Wildlife Hazards to Aircraft: Implications for Airport Wildlife Management.” *Wildlife Society Bulletin*, 35(4), 394–402. [https://doi.org/10.1002/wsb.75](https://doi.org/10.1002/wsb.75)

- `misra2022` — Misra, S., Toppo, I. and Mendonca, F. A. C. (2022). “Assessment of Aircraft Damage Due to Bird Strikes: A Machine Learning Approach.” *International Journal of Sustainable Aviation*, 8(2), 136–151. [https://doi.org/10.1504/IJSA.2022.122328](https://doi.org/10.1504/IJSA.2022.122328)

- `wright2005` — Wright, S. E. and Dolbeer, R. A. (2005). “Percentage of Wildlife Strikes Reported and Species Identified Under a Voluntary Reporting System.” *Proceedings of the 7th Joint Annual Meeting, Bird Strike Committee USA/Canada*. [Full text](https://digitalcommons.unl.edu/birdstrike2005/11/)

- `faaAC32C` — Federal Aviation Administration. (2024). *Advisory Circular 150/5200-32C: Reporting Wildlife Aircraft Strikes*. U.S. Department of Transportation. [Official PDF](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC-150-5200-32C-Wildlife-Strikes.pdf)
