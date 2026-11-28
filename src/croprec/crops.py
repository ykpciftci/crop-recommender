from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import rdata


from croprec import config


@dataclass(frozen=True)
class Range:
    min: float
    opt_low: float
    opt_high: float
    max: float

    def __post_init__(self) -> None:
        if not self.min <= self.opt_low:
            raise ValueError(f"min ({self.min}) > opt_low ({self.opt_low})")
        if not self.opt_low <= self.opt_high:
            raise ValueError(f"opt_low ({self.opt_low}) > opt_high ({self.opt_high})")
        if not self.opt_high <= self.max:
            raise ValueError(f"opt_high ({self.opt_high}) > max ({self.max})")


@dataclass(frozen=True)
class Crop:
    name: str
    scientific_name: str
    season_min_days: int
    season_max_days: int
    temperature: Range
    rainfall: Range
    ph: Range

    def __post_init__(self) -> None:
        if not self.season_min_days <= self.season_max_days:
            raise ValueError(
                f"season_min days {self.season_min_days} can not be greater than season_max_days {self.season_max_days}"
            )


def proper_order(df, a, b, c, d):
    ok_df = (df[a] <= df[b]) & (df[b] <= df[c]) & (df[c] <= df[d])
    return ok_df


def clean_crops_df(df: pd.DataFrame) -> pd.DataFrame:

    df_selection = df[
        [
            "NAME",
            "SCIENTNAME",
            "GMIN",
            "GMAX",
            "TMIN",
            "TOPMN",
            "TOPMX",
            "TMAX",
            "RMIN",
            "ROPMN",
            "ROPMX",
            "RMAX",
            "PHMIN",
            "PHOPMN",
            "PHOPMX",
            "PHMAX",
        ]
    ]
    df_selection = df_selection.dropna()

    rain_ok = proper_order(df=df_selection, a="RMIN", b="ROPMN", c="ROPMX", d="RMAX")
    temp_ok = proper_order(df=df_selection, a="TMIN", b="TOPMN", c="TOPMX", d="TMAX")
    ph_ok = proper_order(df=df_selection, a="PHMIN", b="PHOPMN", c="PHOPMX", d="PHMAX")
    df_fixed_order = df_selection[rain_ok & temp_ok & ph_ok]
    return df_fixed_order


def crops_from_df(df: pd.DataFrame) -> list[Crop]:
    crops = []
    for row in df.itertuples(index=False):
        item = Crop(
            name=row.NAME,
            scientific_name=row.SCIENTNAME,
            season_min_days=int(row.GMIN),
            season_max_days=int(row.GMAX),
            temperature=Range(
                min=float(row.TMIN),
                opt_low=float(row.TOPMN),
                opt_high=float(row.TOPMX),
                max=float(row.TMAX),
            ),
            rainfall=Range(
                min=float(row.RMIN),
                opt_low=float(row.ROPMN),
                opt_high=float(row.ROPMX),
                max=float(row.RMAX),
            ),
            ph=Range(
                min=float(row.PHMIN),
                opt_low=float(row.PHOPMN),
                opt_high=float(row.PHOPMX),
                max=float(row.PHMAX),
            ),
        )
        crops.append(item)
    return crops


def load_crops(path: Path = config.ECOCROP_PATH) -> list[Crop]:
    df = rdata.read_rds(path)
    return crops_from_df(clean_crops_df(df))
