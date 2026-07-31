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

## Sources used in this draft

- `faaDatabase` — Federal Aviation Administration. *FAA Wildlife Strike Database*. [https://wildlife.faa.gov/](https://wildlife.faa.gov/)

- `faaAC32C` — Federal Aviation Administration. (2024). *Advisory Circular 150/5200-32C: Reporting Wildlife Aircraft Strikes*. U.S. Department of Transportation. [Official PDF](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC-150-5200-32C-Wildlife-Strikes.pdf)
