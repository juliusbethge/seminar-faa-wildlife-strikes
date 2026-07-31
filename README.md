# Species hazard prediction for airport wildlife management

Given that a wildlife strike has occurred, how does the probability of aircraft damage
depend on the species and on the circumstances of the encounter? And how much of the
apparent relationship is an artifact of how strikes get reported?

The analysis is built on the FAA National Wildlife Strike Database. It is applied ex
ante, so a wildlife manager can describe a situation from a field survey and read a
damage probability back, rather than waiting for a strike to be recorded.

This repository holds the notebooks, the shared modelling code and the LaTeX source of
the report.

## Setup

Python 3.11.3.

```sh
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Data

The raw data is not in version control. Download the archive and place it at
`data/raw/download/database_excel.zip`:

<https://wildlife.faa.gov/assets/database_excel.zip>

The FAA updates the database continuously, so a download taken on another day will not
match. The results here were built on the archive with this SHA-256, which the first
notebook prints so the run can be checked:

```text
6f6b48ed96a3a690f2f7911187172c6900daf3243cd60a4f464c5bd9de5ec817
```

Everything under `data/` is rebuilt from that one file by the first two notebooks.

## Running the analysis

```sh
.venv/bin/python run_notebooks.py            # 03 to 08, the usual case
.venv/bin/python run_notebooks.py --all      # including 01 and 02, slow
.venv/bin/python run_notebooks.py 06 07 08   # a subset, by prefix
.venv/bin/python run_notebooks.py --check    # execute without saving outputs
```

Each notebook runs in a fresh kernel, which is what makes this different from clicking
through them by hand: a cell that only works because of a variable left behind by an
earlier notebook fails here rather than in front of a marker. Outputs are written back
into the `.ipynb` files unless `--check` is passed.

`01` and `02` are skipped by default. They rebuild the Parquet files from the raw
archive, which is slow. Neither changes unless its own code does.

The notebooks can also be run by hand in a Jupyter session. They expect the working
directory to be `notebooks/`, so `import modelling` and the relative data paths resolve
without any path handling.

## The pipeline

The order below is the dependency order rather than alphabetical chance.

| Notebook | What it does |
| --- | --- |
| `01_data_preparation` | Converts the FAA workbook into a type-stable Parquet table |
| `02_audit_and_population` | Audits the raw file, then selects the modelling population |
| `03_exploratory_analysis` | Species hazard, feature availability, reporting artifacts |
| `04_features_and_split` | Feature construction, then the chronological train and test split |
| `05a_baselines` | The validation protocol, the primary metric and the benchmark |
| `05b_linear_models` | Least squares, logistic regression and the three penalties |
| `05c_tree_ensembles` | Single tree, random forest and gradient boosting |
| `05d_neural_network` | A network run for completeness of the comparison |
| `05e_class_imbalance` | Class weighting and resampling, measured rather than assumed |
| `06_model_selection` | Applies a selection rule fixed in advance, then freezes two models |
| `07_final_evaluation` | Opens the held out period for the first time |
| `08_decision_support` | Operating points, described situations and what the model does not license |

Two modules sit beside the notebooks. `modelling.py` holds the validation harness, so
every model is scored on the same folds with the same metrics rather than on protocols
that drifted apart per notebook. `plotstyle.py` holds the palette and the matplotlib
defaults, so the figures read as one set.

The population covers 2010 to 2025, with 2010 to 2023 for training and 2024 to 2025 held
out. The split is on whole calendar years because the seasonal swing in damage rate is
larger than the swing across years.

## Outputs

| Path | Contents |
| --- | --- |
| `outputs/*_cv_*.csv` | Per fold scores, one file per notebook that fits models |
| `outputs/06_final_model.joblib` | The selected model and the interpretable reference, both frozen |
| `outputs/06_selection.csv` | The selection decision |
| `outputs/07_*.csv` | Held out results and the species hazard ranking |
| `outputs/08_*.csv` | Operating points, scored situations and feature roles |
| `outputs/figures/` | Figures as PNG at 300 dpi |

## Layout

```text
faa-wildlife-strikes/
├── data/              # not in version control, rebuilt from the FAA archive
│   ├── raw/           # the download and a Parquet copy of it
│   └── derived/       # population, train and test tables
├── notebooks/         # the analysis, plus modelling.py and plotstyle.py
├── outputs/           # fold scores, the frozen models, figures
├── report/            # LaTeX source, see report/README.md
├── requirements.txt
└── run_notebooks.py
```

## Report

The report is a self-contained LaTeX project that builds independently of the notebooks.

```sh
make -C report pdf
```

See [`report/README.md`](report/README.md) for the other build targets.
