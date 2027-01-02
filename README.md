# Crop Recommender

![Tests](https://github.com/ykpciftci/crop-recommender/actions/workflows/tests.yml/badge.svg)

In this project we aim to create a crop recommendation system: give it a location (latitude and longitude, optionally soil values) and it ranks crops by suitability, explaining the limiting factor for each, e.g. "rainfall too high".

**Status:** work in progress, step 6 of 9 done. See [ROADMAP.md](ROADMAP.md). Soil pH comes from the user for now.

## What works now

- Downloads crop data from FAO EcoCrop.
- Cleans data and turns it into typed Python objects.
- Every crop is validated on load (min ≤ optimal ≤ max), so broken data can't get in.
- Scores how well a crop fits given temperature, rainfall and pH, and names the limiting factors.
- Fetches climate data from Open-Meteo's historical archive: given a latitude and longitude, it returns the mean temperature for each month and average yearly rainfall for 2015–2024.
- Error handling includes network failures, error statuses and malformed data, with clear error messages.
- Tests never call Open-Meteo: monkeypatch replaces the network call with fake responses.
- Ranks all crops for a location from the command line, each in its best growing season, with scores and limiting factors.
- If rain is too low, the program assumes irrigation and shows how many mm are needed.
- API is working at POST /recommendations with error handling and cache.
- Tested with pytest, run on every push by GitHub Actions.

## Data

- Crop requirements (temperature, rainfall, pH ranges) are obtained from FAO EcoCrop via the `ecocrop.rds` file in [Recocrop](https://github.com/cropmodels/Recocrop).
- 14 of 1710 crops are dropped: 13 where min / optimal / max are out of order, and 1 with missing temperature values. 1696 remain. During exploration I also checked that values are physically plausible (e.g. pH within 0–14); no problems were found.
- Recocrop data is licensed under GPL-3, and the FAO data may have its own terms. That's why the data is downloaded by script and not committed. Check the terms before deploying publicly.
- Climate data is obtained from [Open-Meteo Historical Archive](https://open-meteo.com/en/docs/historical-weather-api), data is licensed under CC BY 4.0.
- Known limitations:
    * Winter cold isn't checked yet.
    * Irrigation has no upper limit.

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

- To run recommendations for a specific place:
```bash
python scripts/recommend.py --lat 41.0 --lon 40.5 --ph 5.0
```
The output of the above command would look like this:
```text
1. Beleme *, score: 1.00
limiting factors: none
2. Carbeen *, score: 1.00
limiting factors: none
3. Celery top pine *, score: 1.00
limiting factors: none
4. Centro *, score: 1.00
limiting factors: none  
...
```
- Note: tropical crops rank high for Rize; see the known limitations above.
- You need to input latitude, longitude and pH level, and you can also optionally ask for any number of results by declaring --top number. Top number value is defaulted at 10.
- For this command to work you will need internet connection as weather data come from Open-Meteo service, you also need the EcoCrop data downloaded as instructed above.

- To start API server:
```bash
uvicorn croprec.api:app --reload
```
- Try APi server in your browser at http://127.0.0.1:8000/docs
    - POST /recommendations
- Schema for sample JSON request body can be found at API endpoints docs page. Use "Try it out" button.
- Example request body:
```json
{"latitude": 37.9, "longitude": 32.5, "ph": 8.0, "top": 1}
```
- Response:
```json
[
  {
    "name": "Acacia synchronicia *",
    "scientific_name": "Acacia synchronicia Maslin",
    "score": 1.0,
    "rank": 1,
    "limiting_factors": [],
    "extra_water_mm": 0.0
  }
]
```

