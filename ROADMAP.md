# Roadmap

**Input:** a latitude and longitude, plus optional soil test values.
**Output:** crops ranked by suitability, each with its limiting factor, for example "rainfall too low in the growing season".

## Data

| What | Source | Status (checked 2026-11-01) |
|---|---|---|
| Crop requirements (temperature, rainfall, pH ranges) | FAO EcoCrop, via the `ecocrop.rds` file in [Recocrop](https://github.com/cropmodels/Recocrop) |
| Climate of the land | [Open-Meteo historical API](https://open-meteo.com/en/docs/historical-weather-api) |
| Soil of the land | [SoilGrids API](https://rest.isric.org/soilgrids/v2.0/docs) |
| Where crops really grow (labels for ML) | [MapSPAM](https://www.mapspam.info/) |

## Steps

- [ ] **1. Crop data:** load EcoCrop into typed Python objects, with tests.
- [ ] **2. Suitability score:** score one crop against one set of conditions. No external calls.
- [ ] **3. Climate client:** turn Open-Meteo daily data into the numbers the score needs.
- [ ] **4. Ranking:** score every crop for a location. Compare results for places you know (Muğla, Konya, Rize).
- [ ] **5. Soil:** accept soil values from the user. Add SoilGrids as an optional fallback that fails gracefully.
- [ ] **6. API:** FastAPI `POST /recommendations` with Pydantic schemas, error handling and caching.
- [ ] **7. Docker and CI:** Dockerfile, GitHub Actions running the tests, public deployment.
- [ ] **8. ML ranker:** train on real crop locations, then measure it against the step 4 baseline. Split by region, because random splits leak between neighbouring locations.
- [ ] **9. LLM explanations:** turn the scores into plain advice for a farmer, using only the computed numbers.

Steps 1 to 7 make a complete project you can show. Step 8 depends on MapSPAM being usable.

