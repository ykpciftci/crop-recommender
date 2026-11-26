import sys
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

from croprec import config


def main():
    if config.ECOCROP_PATH.is_file():
        print("data file already exists")
    else:
        config.RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        try:
            with (
                urlopen(config.ECOCROP_URL, timeout=10) as response,
                config.ECOCROP_PATH.open("wb") as out_file,
            ):
                data = response.read()
                if not data.startswith(b"\x1f\x8b"):
                    raise ValueError("response is not an RDS/gzip file")
                out_file.write(data)

        except HTTPError as e:
            config.ECOCROP_PATH.unlink(missing_ok=True)
            print(f"HTTP error {e.code}: {e.reason}", file=sys.stderr)
            sys.exit(1)
        except URLError as e:
            config.ECOCROP_PATH.unlink(missing_ok=True)
            print(f"Network Error: {e.reason}", file=sys.stderr)
            sys.exit(1)
        except ValueError as e:
            config.ECOCROP_PATH.unlink(missing_ok=True)
            print(e, file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
