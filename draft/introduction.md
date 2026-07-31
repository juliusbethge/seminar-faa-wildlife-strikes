# Introduction

Wildlife strikes create an uneven aviation risk. Many reports record no aircraft damage, while a smaller share involve operational disruption or repairs. Airport wildlife managers must concentrate limited monitoring and management capacity. FAA guidance therefore treats wildlife hazard management as a continuing responsibility [@faaAC32C].

Historical species rankings provide an established basis for this prioritization and remain relevant in current wildlife strike research [@ross2025]. They summarize the consequences previously associated with each species, but cannot account for variation in the aircraft and encounter conditions under which a strike occurs. This creates a role for conditional prediction that complements rather than replaces species knowledge.

This study asks:

*To what extent can animal, aircraft and encounter characteristics improve prediction of reported aircraft damage beyond a species damage rate benchmark in later FAA wildlife strike records and how can these predictions support capacity constrained prioritization?*

The analysis uses FAA wildlife strike records from 2010 to 2025. Model development ends in 2023, while 2024 and 2025 form the chronological test period. Every predictor must be available before damage is known. Baselines, linear models, tree ensembles and neural networks share one expanding validation design. The selected model is compared with an interpretable reference and the species damage rate benchmark.

The study makes four contributions. It predicts scenario level damage rather than a fixed score per species. It evaluates later years through precision recall, calibration and capacity based operating points. It tests whether explicit missingness indicators contribute information under voluntary reporting. It also quantifies the performance retained by an interpretable linear alternative.

The results indicate that conditioning on the scenario improves later-period risk prioritization beyond the species damage rate benchmark. This claim is limited to reported aircraft damage conditional on a strike being represented in the restricted FAA reporting population and does not cover strike occurrence or intervention effects.

The remainder of the report reviews relevant hazard and prediction research, defines the analytical population, describes model development, presents the held out results and discusses their operational meaning and limitations.

## Sources used in this draft

- `faaAC32C` — Federal Aviation Administration. (2024). *Advisory Circular 150/5200-32C: Reporting Wildlife Aircraft Strikes*. U.S. Department of Transportation. [Official PDF](https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC-150-5200-32C-Wildlife-Strikes.pdf)

- `ross2025` — Ross, C. D., Schank, M., Begier, M. J., Blackwell, B. F. and DeVault, T. L. (2025). “Assessing Relative Hazard, Risk, and Seasonal Differences of Wildlife-Aircraft Collisions.” *Wildlife Society Bulletin*, 49, e1609. [https://doi.org/10.1002/wsb.1609](https://doi.org/10.1002/wsb.1609)
