# English Premier League Prediction System

A Python project for collecting, preparing, analysing, and ultimately predicting English Premier League (EPL) match outcomes. The repository combines historical league data with match information retrieved from the Premier League data API.

> **Project status:** Work in progress. Data ingestion and preprocessing are under development, while reliable live-match collection and the complete prediction workflow are still being developed.

## Disclaimer: Gambling and Responsible Use

This project is developed for educational, analytical, and research purposes. Its primary aim is to explore football data, statistical methods, and machine-learning techniques; it is **not intended to endorse, encourage, or promote gambling or betting**, and it should not be interpreted as advice or a recommendation to place bets.

Sports predictions are inherently uncertain. Historical results, statistical indicators, and model outputs cannot guarantee future outcomes or eliminate the risk of financial loss. Users are responsible for how they interpret and use any information produced by this project.

If gambling is causing distress, financial difficulties, or a loss of control, please seek support from a qualified mental-health professional and/or an addiction specialist. You may also contact an appropriate local gambling-support service. Seeking help early is encouraged.

## Project Objectives

The project aims to build a reproducible workflow that can:

- Collect historical EPL match results and relevant statistics.
- Retrieve match-level information from the Premier League data API.
- Clean, standardise, and combine data from different sources.
- Engineer features describing teams and their prior performance.
- Maintain an up-to-date dataset as the current season progresses.
- Capture live match states at regular intervals for subsequent analysis.
- Develop and evaluate machine-learning models for predicting match outcomes.

## Data

### Historical Match Data

The `data/` directory contains season-level CSV files covering multiple EPL seasons, including the current 2026–27 season.

The historical data provides the foundation for the training and evaluation datasets.

Relevant match-level fields include:

- Match date, home team, and away team.
- Full-time and half-time goals and results.
- Referee.
- Shots, shots on target, fouls, corners, and yellow/red cards.
- Additional source columns retained where applicable.

### Premier League API Data

The project retrieves match information from the Premier League data API, including:

- Matchweek fixtures and match IDs.
- Home and away team information.
- Kick-off date and time.
- Match momentum and live match details.
- Match statistics.

API responses are converted to JSON and stored separately from processed CSV datasets.

### Data Directories

| Path | Purpose |
|---|---|
| `data/*.csv` | Season-level historical match data. |
| `data/primary/` | Current primary datasets and API-derived JSON files. |
| `data/backup/` | Timestamped backups of primary data files. |
| `data/live/` | Intended location for per-match live-tracking files. |

## Repository Structure

```text
.
├── data/
│   ├── backup/                 # Timestamped backups
│   ├── primary/                # Processed datasets and API JSON
│   └── *.csv                   # Historical season data
├── scripts/
│   ├── convert_data_to_json.py         # API data acquisition
│   ├── convert_data_to_json_new.py     # Experimental extension to convert_data_to_json.py
│   ├── live_update.py                  # Live match updates and snapshots
│   ├── return_data.py                  # API response extraction
│   └── return_data_new_test.py         # Experimental extraction
├── utils/
│   ├── client_api.py           # HTTP API client
│   ├── data_utils.py           # API URL and match-result utilities
│   ├── elo.py                  # Elo feature calculation
│   ├── load_data.py            # CSV and JSON loading
│   ├── preprocessing.py        # Data cleaning and formatting
│   ├── reporting.py            # Dataset quality summaries
│   ├── save_files.py           # JSON saving and backups
│   └── split_data.py           # Chronological data splitting
├── create_primary_data.py      # Builds the primary match dataset
├── pipeline_new.py             # Pipeline orchestration (ignore for now)
└── test.py                     # Development and testing
```

## Current Functionality

### 1. Data Acquisition

The scripts in `scripts/convert_data_to_json.py` use a shared API client and helper functions to retrieve:

- Matchweek fixture information.
- Match IDs.
- Kick-off times.
- Momentum responses.
- Match statistics.

Retrieved information is stored as JSON for subsequent processing.

The API client in `utils/client_api.py` uses a requests session, connection/read timeouts, and bounded retries for connection errors, timeouts, and selected server errors.

### 2. Data Extraction and Preparation

`scripts/return_data.py` contains functions for extracting match information and statistics, including:

- Home and away teams.
- Match officials.
- Half-time and full-time scores.
- Match statistics mapped to home/away feature names.

`create_primary_data.py` combines historical CSV data with API-derived match information, standardises team and referee names, derives match-result labels, and creates updated datasets.

### 3. Feature Engineering and Evaluation Utilities

The `utils/` package provides:

- Data-cleaning and reporting functions.
- Chronological sorting and splitting.
- Match-result utilities.
- Elo feature calculation.

These are building blocks for the planned model-development and evaluation stages. The complete end-to-end prediction workflow is not yet finished.

### 4. Live Tracking — In Progress

The `live_tracking` branch contains an initial implementation for collecting live match information.

The current direction is to maintain a separate JSON file for each match, containing match metadata and snapshots of the match as it progresses.

Each snapshot is intended to capture:

- Match period and minute.
- Current home and away score.
- Selected statistics for both teams.

The API period identifiers currently handled by the extraction code are:

- `1`: First half.
- `2`: Second half.
- `14`: Match finished.

For finished matches, the API may no longer provide `matchTime`; the extraction logic uses `matchLengthMin` as the final elapsed minute.

Live tracking is not yet considered production-ready. The updater, persistence of successive snapshots, scheduling across simultaneous fixtures, and transition from live data to the historical dataset still require implementation and testing.

## Planned Work

The project is actively being developed. The main next steps are:

### 1. Complete and Validate Live Match Updates

- Finalise per-match metadata and snapshot storage.
- Ensure each polling cycle adds or updates the appropriate snapshot without losing earlier snapshots.
- Handle first-half, half-time, second-half, and full-time transitions.
- Verify behaviour against real API responses during live fixtures.

### 2. Automate Fixture Monitoring

- Identify upcoming and currently live fixtures from the schedule.
- Start polling at an appropriate time around kick-off.
- Track multiple simultaneous matches.
- Stop polling when a match is complete and its final data has been collected.

### 3. Integrate Live and Historical Data

- Transfer completed match results and statistics into the season dataset.
- Keep raw API responses, live snapshots, processed data, and backups clearly separated.
- Prevent duplicate matches and preserve match-ID-based alignment.

### 4. Strengthen Reliability and Testing

- Add repeatable tests using saved API response examples.
- Test interrupted runs and restarts.
- Improve logging and error reporting.
- Review API rate limits, retry behaviour, and data consistency.

### 5. Complete the Machine-Learning Workflow

- Define prediction targets and pre-match features.
- Ensure features use only information available before kick-off.
- Establish chronological training and testing procedures.
- Train and compare candidate classifiers, with CatBoost as the primary candidate and XGBoost as a secondary benchmark.
- Evaluate performance using suitable classification metrics, including macro-F1, and document limitations.

### 6. Improve Project Organisation and Documentation

- Consolidate experimental and production code paths.
- Add dependency and environment documentation.
- Expand automated tests and provide reproducible execution instructions.

These plans are subject to change as the live-data pipeline is tested and the modelling approach develops.

## Getting Started

The repository is a development codebase and does not yet provide a single, fully supported command that runs the entire workflow end to end.

A typical local setup is:

1. Clone the repository and create a Python virtual environment.
2. Install the Python packages required by the scripts.
3. Ensure the expected `data/`, `data/primary/`, and `data/backup/` directories exist.
4. Review the API endpoint configuration in the data acquisition scripts before making requests.
5. Run individual acquisition, preprocessing, or utility scripts as appropriate.

### Windows

```powershell
git clone https://github.com/kolianedgar/football-epl-prediction-system.git
cd football-epl-prediction-system

python -m venv .venv
.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
```

### macOS and Linux

```bash
git clone https://github.com/kolianedgar/football-epl-prediction-system.git
cd football-epl-prediction-system

python -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
```

A dependency manifest and complete setup instructions are planned. Until those are added, inspect the imports in the relevant scripts and install the required packages in your environment.

## Contributing and Feedback

This is an evolving development project. Suggestions, issue reports, and constructive feedback are welcome.

As the architecture and data pipeline are still changing, please describe the relevant branch, script, input data, and observed behaviour when reporting an issue.

## Licence

See [LICENSE](LICENSE) for the applicable licence terms.
