from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from functools import lru_cache

from croprec import config
from croprec.climate import (
    fetch_climate_data,
    summarize_climate,
    ClimateAPIError,
    Climate,
)
from croprec.crops import load_crops
from croprec.score import rank_crops

app = FastAPI()


class QueryInput(BaseModel):
    latitude: float = Field(ge=-90.0, le=90.0)
    longitude: float = Field(ge=-180.0, le=180.0)
    ph: float = Field(ge=0, le=14)
    top: int = Field(gt=0, default=10)


class OutputCrop(BaseModel):
    name: str
    scientific_name: str
    score: float
    rank: int
    limiting_factors: list[str]
    extra_water_mm: float


@lru_cache(maxsize=64)
def open_meteo_helper(latitude: float, longitude: float) -> Climate:
    data = fetch_climate_data(latitude=latitude, longitude=longitude)
    return summarize_climate(data=data)


@app.post("/recommendations")
def recommend(query_input: QueryInput) -> list[OutputCrop]:
    crops = load_crops(path=config.ECOCROP_PATH)
    try:
        climate = open_meteo_helper(
            latitude=round(query_input.latitude, 2),
            longitude=round(query_input.longitude, 2),
        )
    except (ClimateAPIError, ValueError) as err:
        raise HTTPException(status_code=502, detail=str(err)) from err

    listed_crops = rank_crops(crops=crops, climate=climate, ph=query_input.ph)
    output_list = []
    for rank, cropscore in enumerate(listed_crops[: query_input.top], start=1):
        item = OutputCrop(
            name=cropscore.crop.name,
            scientific_name=cropscore.crop.scientific_name,
            score=cropscore.score,
            rank=rank,
            limiting_factors=list(cropscore.limiting_factors),
            extra_water_mm=cropscore.extra_water,
        )
        output_list.append(item)
    return output_list
