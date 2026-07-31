# From Species Rankings to Scenario Risk

**Seminar project on predicting aircraft damage from FAA wildlife-strike reports**

[Read the latest report](https://juliusbethge.github.io/seminar-faa-wildlife-strikes/report.pdf) ·
[View build status](https://github.com/juliusbethge/seminar-faa-wildlife-strikes/actions/workflows/publish-report-pdf.yml)

[![Report build](https://github.com/juliusbethge/seminar-faa-wildlife-strikes/actions/workflows/publish-report-pdf.yml/badge.svg)](https://github.com/juliusbethge/seminar-faa-wildlife-strikes/actions/workflows/publish-report-pdf.yml)

This repository contains the analysis and LaTeX report for a study of reported
aircraft damage in the FAA National Wildlife Strike Database. It tests whether
animal, aircraft, and encounter characteristics can improve later-period risk
prioritization beyond a historical species damage rate benchmark.

## Key findings

- The analytical population contains 128,422 reported strikes from 2010 to 2025.
  Models were developed on 2010–2023 and tested on 23,038 records from 2024–2025.
- Histogram gradient boosting achieved a test PR-AUC of 0.462, compared with 0.360
  for the species damage rate benchmark.
- Animal size and species group supplied most predictive information, while
  aircraft and encounter characteristics added contextual resolution.
- At a 5% capacity threshold, selected scenarios contained 45.2% of damaging test
  strikes with 52.7% precision.

![Held-out performance of the frozen models](outputs/figures/07_test_performance.png)

*The conditional models improve held-out precision-recall performance beyond the
species damage rate benchmark.*

## Reproduce the analysis

The project uses Python 3.11.3. Create a local environment and install the pinned
dependencies:

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Download the FAA database archive and place it at
`data/raw/download/database_excel.zip`:

<https://wildlife.faa.gov/assets/database_excel.zip>

The FAA updates the database continuously. The reported results use the archive
with this SHA-256 checksum:

```text
6f6b48ed96a3a690f2f7911187172c6900daf3243cd60a4f464c5bd9de5ec817
```

Run the usual analysis pipeline with:

```sh
.venv/bin/python run_notebooks.py
```

| Command                                      | Purpose                                  |
| -------------------------------------------- | ---------------------------------------- |
| `.venv/bin/python run_notebooks.py`          | Run notebooks 03–08                      |
| `.venv/bin/python run_notebooks.py --all`    | Rebuild the data and run notebooks 01–08 |
| `.venv/bin/python run_notebooks.py 06 07 08` | Run selected notebooks by prefix         |
| `.venv/bin/python run_notebooks.py --check`  | Execute without saving notebook outputs  |

Each notebook runs in a fresh kernel. This prevents hidden state from an earlier
interactive session from affecting the results. Notebooks 01 and 02 are skipped by
default because they rebuild the Parquet datasets from the raw archive.

The notebooks can also be run manually with the working directory set to
`notebooks/`.

## Analysis pipeline

The notebooks follow this dependency order:

| Notebook                  | Purpose                                                            |
| ------------------------- | ------------------------------------------------------------------ |
| `01_data_preparation`     | Convert the FAA workbook to a type-stable Parquet table            |
| `02_audit_and_population` | Audit the source and define the analytical population              |
| `03_exploratory_analysis` | Examine species hazard, reporting patterns, and candidate features |
| `04_features_and_split`   | Construct predictors and create the chronological split            |
| `05a_baselines`           | Define validation, metrics, and benchmarks                         |
| `05b_linear_models`       | Evaluate linear and penalized logistic models                      |
| `05c_tree_ensembles`      | Evaluate trees, random forests, and gradient boosting              |
| `05d_neural_network`      | Complete the model-family comparison with a neural network         |
| `05e_class_imbalance`     | Test class weighting and resampling                                |
| `06_model_selection`      | Apply the selection rule and freeze the final models               |
| `07_final_evaluation`     | Evaluate the frozen models on 2024–2025                            |
| `08_decision_support`     | Examine capacity thresholds and representative scenarios           |

Shared code in `notebooks/modelling.py` keeps validation and metrics consistent
across model families. `notebooks/plotstyle.py` provides common figure styling.

## Build the report

The report requires a TeX distribution with pdfLaTeX, Biber, and `latexmk`.

```sh
make -C report pdf
```

The generated report is written to `report/build/main.pdf`. Notebook figures are
referenced directly from `outputs/figures`, so the report must be built within the
repository. See [`report/README.md`](report/README.md) for additional build targets.

Every push to `main` builds and publishes the current PDF through GitHub Pages.
Pull requests compile the report without replacing the published version.

## Repository layout

```text
.
├── .github/workflows/ # Automated report build and publication
├── data/              # Local raw and derived data; not version controlled
├── notebooks/         # Analysis pipeline and shared modelling code
├── outputs/           # Scores, frozen models, decision tables, and figures
├── report/            # LaTeX source and report-specific assets
├── requirements.txt   # Pinned Python dependencies
└── run_notebooks.py   # Reproducible notebook runner
```