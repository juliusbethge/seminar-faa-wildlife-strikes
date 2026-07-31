"""Shared validation harness for the modelling notebooks.

Every model in this project is scored the same way: the same folds, the same
metrics, the same seed. Keeping that in one module rather than repeating it per
notebook is what makes the comparison a like for like one, instead of several
notebooks that drifted into slightly different protocols.

Notebooks run with the working directory set to `notebooks/`, so a plain
`import modelling` resolves without any path handling.

Usage:
    from modelling import (SEED, cross_validate_model, load_training_data,
                           numeric_pipeline, record, summarise, tree_pipeline)

    train, X, y = load_training_data()
    scores = cross_validate_model(estimator, X, y, train["INCIDENT_YEAR"])
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder, StandardScaler

# --- protocol ------------------------------------------------------------------
SEED = 20260712
N_SPLITS = 5          # the last five training years are validated on, one per fold

REPO_DIR = Path.cwd().parent
TRAIN_PATH = REPO_DIR / "data" / "derived" / "train.parquet"
TEST_PATH = REPO_DIR / "data" / "derived" / "test.parquet"
RESULTS_DIR = REPO_DIR / "outputs"

# the two frozen models, written by the selection step and read by everything after it.
# Named here rather than at each call site so the path cannot drift between notebooks.
FINAL_MODEL = RESULTS_DIR / "06_final_model.joblib"

# the benchmark, ranked by the share of a species' strikes that caused damage, after
# Dolbeer, Wright and Cleary (2000). Their ranking combines damage with effect on
# flight, while the version here uses damage alone, which is what this target measures.
BENCHMARK = "Dolbeer ranking"

TARGET = "INDICATED_DAMAGE"
SECONDARY_TARGET = "DAMAGE_SEVERE"
IDENTIFIERS = ["INDEX_NR", "INCIDENT_YEAR", "AIRPORT_ID", "EVENT_ID"]

# the primary metric, named before any model is compared
PRIMARY_METRIC = "pr_auc"


def load_training_data(indicators: str = "all") -> tuple[pd.DataFrame, pd.DataFrame, pd.Series]:
    """Load the training table and split it into features and target.

    `indicators` selects which missing value indicators the model may see:
    `"all"` for every one, `"neutral"` for the three whose missingness does not
    predict the target, `"none"` for a model that sees no indicator at all. The
    test table is never opened here.
    """
    train = pd.read_parquet(TRAIN_PATH)

    every_indicator = [c for c in train.columns if c.startswith("MISSING_")]
    neutral = ["MISSING_PRECIPITATION", "MISSING_STATE", "MISSING_FAAREGION"]
    keep = {"all": every_indicator, "neutral": neutral, "none": []}[indicators]

    dropped = [c for c in every_indicator if c not in keep]
    features = [
        c for c in train.columns
        if c not in [TARGET, SECONDARY_TARGET] + IDENTIFIERS + dropped
    ]

    return train, train[features], train[TARGET]


def folds(years: pd.Series) -> list[tuple[np.ndarray, np.ndarray]]:
    """Expanding window folds on whole calendar years.

    Each fold trains on everything before a year and validates on that year, so
    every validation block genuinely follows its training data. Scikit-learn's
    `TimeSeriesSplit` cannot be used here: it slices by row position, and the
    training table is not stored in date order, so its folds would not be
    chronological at all.

    Whole years matter for the same reason they matter in the outer split. The
    seasonal swing in damage rate is larger than the swing across years, so a fold
    boundary inside a year would split the seasonal cycle and show up as drift.
    """
    years = pd.Series(years).reset_index(drop=True)
    validation_years = sorted(years.unique())[-N_SPLITS:]

    return [
        (np.flatnonzero(years < year), np.flatnonzero(years == year))
        for year in validation_years
    ]


def column_kinds(X: pd.DataFrame) -> tuple[list[str], list[str]]:
    """Split feature names into categorical and numeric."""
    categorical = [c for c in X.columns if str(X[c].dtype) == "category"]
    numeric = [c for c in X.columns if c not in categorical]
    return categorical, numeric


def numeric_pipeline(X: pd.DataFrame, scale: bool = True) -> ColumnTransformer:
    """Preprocessing for models that cannot take a missing value or a category.

    Categories are one hot encoded with an explicit `missing` level, so an absent
    value stays visible to the model rather than being silently dropped. Numeric
    columns are median imputed. Everything is fitted inside the fold, never on the
    whole training set, which is why it is a transformer rather than a step run
    once up front.
    """
    categorical, numeric = column_kinds(X)

    numeric_steps = [("impute", SimpleImputer(strategy="median"))]
    if scale:
        numeric_steps.append(("scale", StandardScaler()))

    return ColumnTransformer([
        ("categorical", Pipeline([
            ("fill", SimpleImputer(strategy="constant", fill_value="missing")),
            ("encode", OneHotEncoder(handle_unknown="ignore", min_frequency=20,
                                     sparse_output=False)),
        ]), categorical),
        ("numeric", Pipeline(numeric_steps), numeric),
    ], remainder="drop")


def tree_pipeline(X: pd.DataFrame) -> ColumnTransformer:
    """Preprocessing for models that split rather than multiply.

    A tree needs neither a scale nor a dummy column per level: it asks whether a
    value is above a threshold, so an integer code per category is enough and 160
    species stay in one column instead of becoming 160. Missing values are left as
    they are, because the tree implementations used here send them down a branch
    of their own rather than requiring a filled in number.

    Unseen levels are coded as -1, which puts them on one side of every split
    instead of raising at prediction time.
    """
    categorical, numeric = column_kinds(X)

    return ColumnTransformer([
        ("categorical", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1,
                                       encoded_missing_value=np.nan), categorical),
        ("numeric", "passthrough", numeric),
    ], remainder="drop").set_output(transform="pandas")


class RateLookup(BaseEstimator, ClassifierMixin):
    """Predict the training damage rate of the level a record falls in.

    This is the published method expressed as an estimator, so it runs through the
    same folds and the same scoring as everything else. `smoothing` shrinks a level's
    rate toward the overall rate in proportion to how little data supports it, at 0
    reproducing the published method exactly. Levels absent from a training fold fall
    back to the overall rate.

    It lives here rather than in one notebook because the benchmark is needed wherever
    a model has to justify its complexity, which is more than one place.
    """

    def __init__(self, column: str = "SPECIES_GROUP", smoothing: float = 0.0):
        self.column = column
        self.smoothing = smoothing

    def fit(self, X, y):
        self.classes_ = np.array([0, 1])
        self.prior_ = float(y.mean())
        counts = y.groupby(X[self.column].astype("object"), observed=True).agg(["sum", "size"])
        self.rates_ = ((counts["sum"] + self.smoothing * self.prior_)
                       / (counts["size"] + self.smoothing))
        return self

    def predict_proba(self, X):
        rate = (X[self.column].astype("object").map(self.rates_)
                .astype("float64").fillna(self.prior_).to_numpy())
        return np.column_stack([1 - rate, rate])


def score_predictions(y_true: np.ndarray, y_prob: np.ndarray) -> dict[str, float]:
    """The metric set every model reports, so no metric is chosen after the fact."""
    return {
        "pr_auc": average_precision_score(y_true, y_prob),
        "roc_auc": roc_auc_score(y_true, y_prob),
        "log_loss": log_loss(y_true, y_prob, labels=[0, 1]),
        "brier": brier_score_loss(y_true, y_prob),
        "prevalence": float(np.mean(y_true)),
    }


def cross_validate_model(estimator, X: pd.DataFrame, y: pd.Series,
                         years: pd.Series, name: str = "") -> pd.DataFrame:
    """Fit and score across the expanding window folds, one row per fold.

    Per fold rows are kept rather than averaged away, because a paired comparison
    across folds needs them and a mean alone hides an unstable model.
    """
    from sklearn.base import clone

    rows = []
    for train_idx, valid_idx in folds(years):
        model = clone(estimator)
        model.fit(X.iloc[train_idx], y.iloc[train_idx])
        y_prob = model.predict_proba(X.iloc[valid_idx])[:, 1]

        scores = score_predictions(y.iloc[valid_idx].to_numpy(), y_prob)
        scores.update(model=name,
                      valid_year=int(pd.Series(years).reset_index(drop=True).iloc[valid_idx[0]]),
                      n_train=len(train_idx), n_valid=len(valid_idx))
        rows.append(scores)

    return pd.DataFrame(rows)


def cross_validate_predictions(estimator, X: pd.DataFrame, y: pd.Series,
                               years: pd.Series, events: pd.Series | None = None) -> pd.DataFrame:
    """Out of fold predictions, one row per validation record rather than per fold.

    A summary metric cannot answer what a model would do at a chosen threshold, since
    that question needs the individual predictions back. Every record appears exactly
    once, predicted by a model that was fitted without it.

    `events` is carried through untouched when it is supplied, because a confidence
    interval on these predictions has to resample the unit the data actually supplies
    rather than the row. Passing it here is what lets the caller reach for
    `bootstrap_indices` afterwards.
    """
    from sklearn.base import clone

    years = pd.Series(years).reset_index(drop=True)
    if events is not None:
        events = pd.Series(events).reset_index(drop=True)

    frames = []
    for train_idx, valid_idx in folds(years):
        model = clone(estimator).fit(X.iloc[train_idx], y.iloc[train_idx])
        fold = pd.DataFrame({
            "valid_year": years.iloc[valid_idx].to_numpy(),
            "y_true": y.iloc[valid_idx].to_numpy(),
            "y_prob": model.predict_proba(X.iloc[valid_idx])[:, 1],
        })
        if events is not None:
            fold["event"] = events.iloc[valid_idx].to_numpy()
        frames.append(fold)

    return pd.concat(frames, ignore_index=True)


def bootstrap_indices(events, n_draws: int = 1000, seed: int = SEED) -> Iterator[np.ndarray]:
    """Row positions for each of `n_draws` resamples, drawn by event rather than by row.

    Records sharing a date, an airport, an operator and a species are one event reported
    more than once or several strikes filed together, so they are not independent draws.
    Resampling rows one at a time treats them as though they were, which understates the
    spread and returns an interval narrower than the evidence supports. Whole events are
    drawn with replacement instead, and each drawn event brings all of its rows, so the
    resample varies slightly in length around the original row count.

    A generator rather than an array, because a thousand index sets over forty thousand
    rows is a few hundred megabytes held for no reason when the caller consumes them one
    at a time.
    """
    events = np.asarray(events)
    order = np.argsort(events, kind="stable")
    ordered = events[order]
    starts = np.flatnonzero(np.r_[True, ordered[1:] != ordered[:-1]])
    groups = np.split(order, starts[1:])

    rng = np.random.default_rng(seed)
    for _ in range(n_draws):
        yield np.concatenate([groups[k] for k in rng.integers(0, len(groups), len(groups))])


def summarise(results: pd.DataFrame) -> pd.DataFrame:
    """Mean and spread per model, sorted by the primary metric."""
    summary = results.groupby("model").agg(
        pr_auc=("pr_auc", "mean"),
        pr_auc_sd=("pr_auc", "std"),
        roc_auc=("roc_auc", "mean"),
        log_loss=("log_loss", "mean"),
        brier=("brier", "mean"),
        folds=("valid_year", "count"),
    )
    return summary.sort_values(PRIMARY_METRIC, ascending=False).round(4)


def record(results: pd.DataFrame, family: str, notebook: str) -> Path:
    """Write this notebook's per fold scores to its own file, and return the path.

    One file per notebook rather than one shared log. Re-running a notebook rewrites
    only its own results, so nothing it does can duplicate or drop another
    notebook's rows, and there is no append logic to get wrong. The selection step
    reads all of them together.

    The file name carries the notebook that produced it, so the outputs directory
    sorts in pipeline order and every result can be traced back to one place without
    opening it. `family` stays a plain name because that is what later notebooks ask
    for, and it is written into the table as a column as well.

    These are results rather than data, which is why they sit in `outputs` and are
    written as readable CSV. A few dozen rows gain nothing from a binary columnar
    format and lose the ability to be read or diffed directly.
    """
    path = RESULTS_DIR / f"{notebook}_cv_{family}.csv"
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    results.assign(family=family).to_csv(path, index=False)
    return path


def read_results(*families: str) -> pd.DataFrame:
    """Load recorded fold scores for one or more families, by family name.

    Callers ask for `"linear"` rather than for a file name, so the notebook prefix on
    the file is a detail of where results are stored rather than something every
    reader has to know. A missing family fails loudly instead of quietly returning a
    comparison with one model absent from it.
    """
    frames = []
    for family in families:
        matches = sorted(RESULTS_DIR.glob(f"*_cv_{family}.csv"))
        if not matches:
            raise FileNotFoundError(
                f"no recorded results for {family!r} in {RESULTS_DIR}, run its notebook first")
        frames.append(pd.read_csv(matches[-1]))

    return pd.concat(frames, ignore_index=True)
