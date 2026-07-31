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

## Sources used in this draft

- `dolbeer2000` — Dolbeer, R. A., Wright, S. E., and Cleary, E. C. (2000). “Ranking the Hazard Level of Wildlife Species to Aviation.” *Wildlife Society Bulletin*, 28(2), 372–378. [Full text](https://canadianbirdstrike.ca/wp-content/uploads/2018/02/Dolbeer_et_al_2000_0.pdf)

- `devault2011` — DeVault, T. L., Belant, J. L., Blackwell, B. F., and Seamans, T. W. (2011). “Interspecific Variation in Wildlife Hazards to Aircraft: Implications for Airport Wildlife Management.” *Wildlife Society Bulletin*, 35(4), 394–402. [https://doi.org/10.1002/wsb.75](https://doi.org/10.1002/wsb.75)

- `devault2018` — DeVault, T. L., Blackwell, B. F., Seamans, T. W., Begier, M. J., Kougher, J. D., Washburn, J. E., Miller, P. R., and Dolbeer, R. A. (2018). “Estimating Interspecific Economic Risk of Bird Strikes With Aircraft.” *Wildlife Society Bulletin*, 42(1), 94–101. [https://doi.org/10.1002/wsb.859](https://doi.org/10.1002/wsb.859)

- `ross2025` — Ross, C. D., Schank, M., Begier, M. J., Blackwell, B. F., and DeVault, T. L. (2025). “Assessing Relative Hazard, Risk, and Seasonal Differences of Wildlife-Aircraft Collisions.” *Wildlife Society Bulletin*, 49, e1609. [https://doi.org/10.1002/wsb.1609](https://doi.org/10.1002/wsb.1609)

- `faaAC32C` — Federal Aviation Administration. (2024). *Advisory Circular 150/5200-32C: Reporting Wildlife Aircraft Strikes*. U.S. Department of Transportation. [Official PDF](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC-150-5200-32C-Wildlife-Strikes.pdf)

- `misra2022` — Misra, S., Toppo, I., and Mendonca, F. A. C. (2022). “Assessment of Aircraft Damage Due to Bird Strikes: A Machine Learning Approach.” *International Journal of Sustainable Aviation*, 8(2), 136–151. [https://doi.org/10.1504/IJSA.2022.122328](https://doi.org/10.1504/IJSA.2022.122328)

- `putrada2023` — Putrada, A. G., and Prabowo, R. M. (2023). “ImbGAFS: GA Feature Selection for AUC in Bird Strike Prediction.” *CS & IT Conference Proceedings*, 203–216. [https://doi.org/10.5121/csit.2023.131614](https://doi.org/10.5121/csit.2023.131614)

- `pfeiffer2018` — Pfeiffer, M. B., Blackwell, B. F., and DeVault, T. L. (2018). “Quantification of Avian Hazards to Military Aircraft and Implications for Wildlife Management.” *PLOS ONE*, 13(11), e0206599. [https://doi.org/10.1371/journal.pone.0206599](https://doi.org/10.1371/journal.pone.0206599)

- `powell2025` — Powell, J. A. (2025). *Aircraft Bird Strike Risk Prediction Using Machine Learning and Analytic Hierarchy Process*. Doctoral dissertation, Embry-Riddle Aeronautical University. [Repository record](https://commons.erau.edu/edt/923/)

- `wright2005` — Wright, S. E., and Dolbeer, R. A. (2005). “Percentage of Wildlife Strikes Reported and Species Identified Under a Voluntary Reporting System.” *Proceedings of the 7th Joint Annual Meeting, Bird Strike Committee USA/Canada*. [Full-text record](https://digitalcommons.unl.edu/birdstrike2005/11/)

- `parsons2025` — Parsons, D., Leib, S., and Martin, W. L. (2025). “A Review of Wildlife Strike Reporting in Aviation: Systems, Uses and Standards.” *Wild*, 2(3), 29. [https://doi.org/10.3390/wild2030029](https://doi.org/10.3390/wild2030029)
