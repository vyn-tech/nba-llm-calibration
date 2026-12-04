# NBA LLM Calibration

Natural Language Processing project that evaluates how well a language model estimates the chance that an NBA player will exceed a scoring threshold.

The project compares direct and structured prompting with statistical baselines, then tests whether post-hoc calibration improves the forecasts.

## Features

- NBA player-game data from the 2025–26 regular season
- Scoring thresholds based on each player's previous 10 appearances
- Chronological training, calibration, and test splits
- Direct and structured prompts using the same player statistics
- Constant probability, historical frequency, and logistic regression baselines
- Platt-style scaling, reliability diagrams, and player-clustered bootstrap intervals
- Cached predictions keyed by player and game

## How Forecasts Work

### Scoring Threshold

For each game, the scoring threshold is the previous 10-game scoring average rounded down, plus 0.5 points.

```text
Previous 10-game average = 24.1 points
Scoring threshold        = 24.5 points
An over                  = 25 points or more
```

All input statistics come from earlier appearances. Each forecast is a probability between 0 and 1.

### Direct and Structured Prompting

Both prompts give GPT-5 mini the same anonymous player statistics. The direct prompt asks for a probability. The structured prompt also guides the model to consider recent over frequency, scoring averages, variability, and trend.

### Post-Hoc Calibration

A separate logistic model is fitted to each prompt's raw probabilities on the calibration split. The fitted mapping is then applied to the test forecasts.

## Project Structure

```text
nba-llm-calibration/
├── data/
│   └── processed/                  # Player-game data and chronological splits
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_baselines.ipynb
│   ├── 03_llm_experiments.ipynb
│   ├── 04_calibration.ipynb
│   └── utils/
│       ├── __init__.py
│       └── prediction_keys.py
├── results/                        # Predictions, metrics, and figures
├── requirements.txt
├── .gitignore
└── README.md
```

## Requirements

- Python 3.13, verified with Python 3.13.6 on Windows
- Python packages listed in `requirements.txt`
- An OpenAI API key for generating new LLM predictions

Major libraries include Jupyter, pandas, NumPy, scikit-learn, Matplotlib, `nba_api`, and the OpenAI Python SDK.

## Installation

### 1. Clone the repository

```cmd
git clone https://github.com/vyn-tech/nba-llm-calibration.git
cd nba-llm-calibration
```

### 2. Create a virtual environment

```cmd
python -m venv .venv
```

### 3. Activate the virtual environment

On Windows Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

### 4. Install dependencies

```cmd
python -m pip install -r requirements.txt
```

## Configuration

For fresh LLM predictions, create a `.env` file in the repository root:

```dotenv
OPENAI_API_KEY=your_api_key_here
```

The repository ignores `.env`. The saved predictions and processed data are enough to reproduce the downstream analysis without an API key.

## Running the Notebooks

Launch Jupyter from the notebook directory:

```cmd
cd notebooks
jupyter notebook
```

To reproduce the analysis using the saved data and predictions, run `02_baselines.ipynb` and `04_calibration.ipynb` in order. To regenerate the experiments, run notebooks 01–04 in order with access to NBA game logs and a working OpenAI API key.

## Experiment Workflow

1. **Data collection** retrieves player game logs and builds rolling features and scoring thresholds.
2. **Baselines** creates the chronological splits and fits logistic regression on the training split.
3. **LLM experiments** generate direct and structured probabilities for the calibration and test splits. Existing predictions are reused when the player-game key and input fingerprint match. To rerun all API forecasts, move the four direct and structured calibration/test cache CSVs out of `results/` first.
4. **Calibration** fits the two post-hoc mappings on the calibration split, scores all methods on the test split, and generates reliability diagrams and paired bootstrap intervals.

Existing LLM responses are labeled `migrated_positional`. Their fingerprints were computed from saved inputs during migration. New responses record fingerprints of the API requests used to generate them.

## Results

| Method | Brier score ↓ | ECE ↓ | Accuracy ↑ | ROC AUC ↑ |
| --- | ---: | ---: | ---: | ---: |
| Historical frequency | 0.2480 | 0.0470 | 52.97% | 0.5635 |
| Constant probability | 0.2496 | **0.0055** | 52.05% | 0.5000 |
| Logistic regression | 0.2482 | 0.0230 | 51.60% | 0.5628 |
| Direct prompting | 0.2513 | 0.0583 | 54.34% | 0.5518 |
| Structured prompting | **0.2435** | 0.0305 | **58.45%** | **0.5850** |
| Direct + Platt scaling | 0.2510 | 0.0235 | 45.66% | 0.4482 |
| Structured + Platt scaling | 0.2520 | 0.0231 | 41.55% | 0.4150 |

Structured prompting improved Brier score over direct prompting on the 219 test games. The paired 95% player-clustered bootstrap interval for the difference was `[-0.01512, -0.00054]`. The intervals against historical frequency and logistic regression included zero.

Platt scaling reduced five-bin expected calibration error (ECE) for both prompts. It also compressed forecasts near 0.5 and reversed their rankings, lowering ROC AUC for both.

[Original reliability diagram](results/reliability_original_models.png) · [Platt scaling comparison](results/reliability_platt_comparison.png) · [Bootstrap intervals](results/bootstrap_brier_results.csv)

## Data

Game logs come from the NBA stats endpoint through the [`nba_api` client](https://github.com/swar/nba_api). The collection uses a cohort drawn from the 2025 NBA All-Star roster. The main dataset contains 1,308 player-game rows from 24 players. After requiring 10 prior appearances, 1,068 rows remain.

| Split | Player-games | Date range |
| --- | ---: | --- |
| Training | 633 | Nov. 9, 2025 – Feb. 6, 2026 |
| Calibration | 216 | Feb. 7 – Mar. 13, 2026 |
| Test | 219 | Mar. 14 – Apr. 12, 2026 |

`data/processed/single_player.csv` contains the exploratory fixed 25-point task. The main results use the multi-player data and the date-based split files.

## Current Limitations

- The study covers one language model, one season, and a cohort drawn from one All-Star roster.
- The forecasts use historical scoring and minutes. They omit matchup, injury, and roster information.
- The bootstrap accounts for repeated appearances by the same player. Dependence across players who share games or dates remains unmodeled.
- Fresh API generations can differ from the saved responses.

## Future Improvements

- Evaluate additional models, seasons, and player cohorts.
- Compare prompt variants across repeated generations.
- Test monotone calibration across multiple chronological windows.

## Disclaimer

This is an independent academic project. Scoring thresholds are generated from historical statistics for research purposes. The project does not provide betting advice.
