# Crop Recommender

![Tests](https://github.com/ykpciftci/crop-recommender/actions/workflows/tests.yml/badge.svg)

In this project we aim to create a crop recommendation system: give it a location (latitude and longitude, optionally soil values) and it ranks crops by suitability, explaining the limiting factor for each, e.g. "rainfall too low".

**Status:** work in progress, step 3 of 9 done. See [ROADMAP.md](ROADMAP.md).

## What works now

- Downloads crop data from FAO EcoCrop.
- Cleans data and turns it into typed Python objects.
- Every crop is validated on load (min ≤ optimal ≤ max), so broken data can't get in.
- Scores how well a crop fits given temperature, rainfall and pH, and names the limiting factors.
- Fetches climate data from Open-Meteo's historical archive: given a latitude and longitude, it returns the mean temperature and average yearly rainfall for 2015–2024.
- Error handling includes network failures, error statuses and malformed data, with clear error messages.
- Tests never call Open-Meteo: monkeypatch replaces the network call with fake responses.
- Tested with pytest, run on every push by GitHub Actions.

## Data

- Crop requirements (temperature, rainfall, pH ranges) are obtained from FAO EcoCrop via the `ecocrop.rds` file in [Recocrop](https://github.com/cropmodels/Recocrop).
- 14 of 1710 crops are dropped: 13 where min / optimal / max are out of order, and 1 with missing temperature values. 1696 remain. During exploration I also checked that values are physically plausible (e.g. pH within 0–14); no problems were found.
- Recocrop data is licensed under GPL-3, and the FAO data may have its own terms. That's why the data is downloaded by script and not committed. Check the terms before deploying publicly.
- Climate data is obtained from [Open-Meteo Historical Archive](https://open-meteo.com/en/docs/historical-weather-api), data is licensed under CC BY 4.0.
- Known limitation: one yearly mean mixes the seasons, so a crop's growing season isn't considered yet.

## Setup and Usage

- You need Python 3.14
```bash
git clone https://github.com/ykpciftci/crop-recommender.git
cd crop-recommender
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```
- Download the data:
```bash
python scripts/download_data.py
```
- Run the tests:
```bash
pytest -q
```
- Note that if you have not downloaded data yet tests still run; the integration test is skipped.

