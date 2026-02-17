# CLAUDE.md — AI for Trading Repository Guide

This file provides context for AI assistants working in this repository. It covers codebase structure, development conventions, key workflows, and important patterns to follow.

---

## Project Overview

This is a **Udacity AI for Trading Nanodegree (nd880)** coursework repository. It covers quantitative finance and algorithmic trading across 8 modules, combining data science, machine learning, and finance concepts.

The repository is a **personal learning portfolio** — not a production system. There is no CI/CD pipeline, no deployment target, and no server-side infrastructure.

---

## Repository Structure

```
AI-for-Trading/
├── README.md                  # Top-level table of contents for all 8 modules
├── CLAUDE.md                  # This file
├── .gitignore                 # Python-focused ignore rules
├── LICENSE
│
├── Projects/                  # 8 graded project submissions (Jupyter notebooks)
│   ├── 1-Trading-with-momentum/
│   ├── 2-Breakout-strategy/
│   ├── 3-Smart-Beta/
│   ├── 4-Multi-factor-Model/
│   ├── 5-Intro-NLP/
│   ├── 6-Sentiment-Analysis/
│   ├── 7-Combining-alphas/
│   └── 8-Backtesting/
│
├── Quiz/                      # Per-module exercise notebooks and solutions
│   ├── m1_quant_basics/
│   ├── m2_advanced_quants/
│   ├── m3_funds_etfs_portfolio_optimization/
│   ├── m4_multifactor_models/
│   ├── m5_financial_statements/
│   ├── m7/
│   └── m8/
│
├── Notes/                     # Markdown study notes, one directory per module
│   ├── 1-Trading-with-momentum/
│   ├── 2-Breakout-strategy/
│   ├── 3-Porfolio-optimization/
│   ├── 4-Alpha-Research-and-Factor-Modeling/
│   ├── 5-Intro-NLP/
│   ├── 6-Sentiment-analysis-with-neutral-networks/
│   ├── 7-Combining-signals-for-enhanced-alpha/
│   ├── 8-Backtesting/
│   └── Statistics/
│
└── Side-projects/             # 3 standalone exploratory notebooks
    ├── 1D-Kalman-filter.ipynb
    ├── Dataframe-indexing-selecting.ipynb
    └── Hypthesis-testing.ipynb
```

---

## Module Summary

| # | Module | Key Topics |
|---|--------|-----------|
| 1 | Trading with Momentum | Stock returns, log returns, momentum signal, portfolio returns |
| 2 | Breakout Strategy | Quant workflow, outliers, regression, time series (GARCH), pair trading |
| 3 | Smart Beta & Portfolio Optimization | ETFs, covariance, CVXPY optimization, risk/return |
| 4 | Alpha Research & Factor Modeling | Factor models, PCA, Zipline pipelines, alphalens |
| 5 | Intro to NLP | Text processing, regex, BeautifulSoup, bag-of-words, TF-IDF, SEC 10-K filings |
| 6 | Sentiment Analysis with Neural Networks | PyTorch, RNNs, Word2Vec, sentiment classification |
| 7 | Combining Signals for Enhanced Alpha | Decision trees, random forests, feature engineering, SHAP, overlapping labels |
| 8 | Backtesting | Transaction costs, overfitting detection, portfolio optimization with costs |

---

## Primary Language and Stack

- **Language:** Python (only)
- **Primary environment:** Jupyter Notebooks (`.ipynb`)
- **No JavaScript, TypeScript, R, or shell scripts** beyond git housekeeping

### Core Libraries

| Library | Usage |
|---------|-------|
| `pandas` | All tabular data manipulation (stock prices, returns, factor data) |
| `numpy` | Numerical computations, matrix operations |
| `scipy` | Statistical tests, distributions |
| `scikit-learn` | Decision trees, random forests, cross-validation, preprocessing |
| `cvxpy` | Convex portfolio optimization |
| `plotly` | Interactive visualizations |
| `matplotlib` | Static visualizations |
| `zipline` | Backtesting framework (Quantopian-era), Zipline Pipeline API |
| `alphalens` | Alpha factor analysis (Quantopian) |
| `statsmodels` | Statistical models (GARCH, regression, time series) |
| `nltk` | NLP tokenization, stemming, lemmatization |
| `BeautifulSoup` | HTML/XML parsing (SEC filings) |
| `PyTorch` | Neural network training (Module 6) |
| `graphviz` | Decision tree visualization |

### Library Version Notes

Library versions vary per project and are **pinned per project** (not global). Some versions are old (e.g., `pandas 0.21.1`, `numpy 1.13.3`). Do not assume modern API compatibility across modules.

---

## Per-Project Structure

Each project directory follows a consistent layout:

```
Projects/<N>-<Name>/
├── project_N_starter.ipynb   # Main notebook — student fills in implementations
├── project_helper.py         # Visualization and helper utilities
├── helper.py                 # Data loading, color scheme config
├── project_tests.py          # Project-specific test functions
├── tests.py                  # Core test framework (assert_output, project_test)
├── requirements.txt          # Pinned dependencies for this project
└── data/                     # (if present) Local CSV price data
```

### Quiz Structure

```
Quiz/m<N>_<topic>/l<lesson>/
├── <exercise>.ipynb           # Exercise notebook (incomplete)
├── <exercise>_solution.ipynb  # Reference solution
├── quiz_tests.py              # Quiz-specific test functions
└── requirements.txt           # (some lessons)
```

---

## Testing Conventions

There is **no standard test runner** (no pytest, unittest, or Makefile target). All tests are invoked from inside Jupyter notebooks.

### Test Framework Pattern

Each project uses a custom decorator-based framework defined in `tests.py`:

```python
# tests.py pattern
from tests import project_test

@project_test
def test_compute_log_returns(fn):
    # calls assert_output(...) to compare actual vs expected
```

`assert_output(fn, fn_inputs, fn_expected_outputs)` uses `np.isclose` for floating-point comparisons.

### Running Tests

Tests are called within notebook cells like:

```python
from project_tests import test_resample_prices
test_resample_prices(resample_prices)
```

A passing test prints `Tests Passed`. There is no CLI test command.

**Do not attempt to run tests via terminal.** They depend on kernel state and imports set up in notebook cells.

---

## Data Files

- **End-of-day stock price data** is stored in large CSV files (e.g., `eod-quotemedia.csv`, 15–31 MB), present in some project directories.
- Data is loaded inside notebooks via `helper.py` (which handles Quandl API downloads or local CSV loading).
- `.env` files (for API keys) are `.gitignore`d and should never be committed.
- Data files are local only — no remote data pipeline.

---

## Helper File Conventions

### `helper.py`

- Handles Quandl/QuoteMedia data downloads (API calls, zip extraction, CSV filtering)
- Defines color schemes for Plotly visualizations
- Usually thin; project-specific logic goes in `project_helper.py`

### `project_helper.py`

- Contains plotting functions specific to the project (e.g., `plot_stock`, `plot_resampled_prices`, `plot_returns`, covariance heatmaps)
- Should not contain business logic — only visualization

### `project_tests.py`

- Contains all test functions for the project
- Imports from `tests.py` for framework utilities
- Defines inputs/expected outputs as static data or generated via `generate_random_tickers()` / `generate_random_dates()`

---

## Notes / Documentation Conventions

The `Notes/` directory contains Markdown study guides. Key conventions:

- One directory per module, named after the module
- Files are `.md` format, written in plain prose with occasional code snippets
- Notes are **explanatory**, not executable — they document concepts learned, not project code
- Do not add new note files unless explicitly asked; prefer updating existing ones

---

## Git Conventions

- Default development branch: `master`
- No branch protection rules or PR requirements (personal repo)
- Commit messages are informal (this is a learning repo)
- `.gitignore` excludes: `__pycache__/`, `*.pyc`, `.env`, `venv/`, `.ipynb_checkpoints/`, `.coverage`, `*.egg-info/`

---

## What NOT to Do

- **Do not add CI/CD configuration** — this repo intentionally has none
- **Do not add a `setup.py` or `pyproject.toml`** — dependencies are managed per-project via `requirements.txt`
- **Do not run tests from the terminal** — they are notebook-embedded
- **Do not commit `.env` files** or data credentials
- **Do not modernize library versions** across the board — version pins are intentional for reproducibility with the Udacity grading environment
- **Do not refactor or combine project files** across projects — each project is self-contained
- **Do not add `__init__.py` files** — the project structure is flat, not a package

---

## Common Task Patterns

### Adding a new notebook exercise

1. Create the notebook in the appropriate `Quiz/m<N>_<topic>/l<lesson>/` directory
2. If it needs tests, create or extend `quiz_tests.py` in that directory using the `project_test` + `assert_output` pattern from `tests.py`
3. Add a solution notebook named `<exercise>_solution.ipynb`

### Adding a note

1. Find or create the relevant file in `Notes/<module>/`
2. Use Markdown; keep it explanatory and concise
3. Update `README.md` if the note is a new top-level topic

### Fixing a bug in a project

1. Read the project notebook (`project_N_starter.ipynb`) to understand context
2. Check `project_tests.py` for the expected function signature and output
3. Edit the function inside the notebook cell or in `project_helper.py` if it's a helper
4. Verify using the in-notebook test call

---

## Environment Setup (per project)

```bash
# Create a virtual environment (recommended per project)
python -m venv venv
source venv/bin/activate

# Install project-specific dependencies
pip install -r requirements.txt

# Launch Jupyter
jupyter notebook
```

There is no root-level `requirements.txt`. Each project manages its own dependencies.

---

## Key File Locations Quick Reference

| Purpose | Path |
|---------|------|
| Main README / ToC | `README.md` |
| Project 1 notebook | `Projects/1-Trading-with-momentum/project_1_starter.ipynb` |
| Project 1 tests framework | `Projects/1-Trading-with-momentum/tests.py` |
| Project 1 test cases | `Projects/1-Trading-with-momentum/project_tests.py` |
| SEC 10-K scraper | `Quiz/m5_financial_statements/download10k.py` |
| Bag-of-words solutions | `Quiz/m5_financial_statements/bagofwords_solutions.py` |
| Factor model utils | `Quiz/m4_multifactor_models/m4l2/utils.py` |
| Feature engineering notebook | `Quiz/m7/m7l3/feature_engineering.ipynb` |
| SHAP feature importance | `Quiz/m7/m7l6/calculate_shap.ipynb` |
| Kalman filter side project | `Side-projects/1D-Kalman-filter.ipynb` |
