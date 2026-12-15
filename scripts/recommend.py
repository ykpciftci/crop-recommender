from argparse import ArgumentParser
import sys
from croprec import config
from croprec.climate import fetch_climate_data, summarize_climate, ClimateAPIError
from croprec.crops import load_crops
from croprec.score import rank_crops, Conditions


def main():

    parser = ArgumentParser()
    parser.add_argument(
        "--lat", type=float, required=True, help="Latitude of the region"
    )
    parser.add_argument(
        "--lon", type=float, required=True, help="Longitude of the region"
    )
    parser.add_argument(
        "--ph", type=float, required=True, help="pH value of soil in the region"
    )
    parser.add_argument(
        "--top", type=int, help="Number of crops to be printed", default=10
    )

    args = parser.parse_args()
    try:
        crops = load_crops(path=config.ECOCROP_PATH)
    except FileNotFoundError:
        print(
            "Data file not found. Run scripts/download_data.py first.", file=sys.stderr
        )
        sys.exit(1)
    try:
        data = fetch_climate_data(latitude=args.lat, longitude=args.lon)
        climate = summarize_climate(data=data)
    except (ClimateAPIError, ValueError) as err:
        print(f"Error: {err}", file=sys.stderr)
        sys.exit(1)

    conditions = Conditions(
        temperature=climate.temperature, rainfall=climate.rainfall, ph=args.ph
    )
    listed_crops = rank_crops(crops=crops, conditions=conditions)
    for rank, item in enumerate(listed_crops[: args.top], start=1):
        print(f"{rank}. {item.crop.name}, score: {item.score:.2f}")
        print(f"limiting factors: {", ".join(item.limiting_factors) or "none"}")


if __name__ == "__main__":
    main()
