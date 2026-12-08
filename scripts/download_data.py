"""Download official NYC TLC Yellow Taxi Parquet files and Zone Lookup CSV."""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"

DATASET_FILES: list[tuple[str, str]] = [
    (
        "taxi_zone_lookup.csv",
        "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv",
    ),
    (
        "yellow_tripdata_2024-01.parquet",
        "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet",
    ),
    (
        "yellow_tripdata_2024-02.parquet",
        "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-02.parquet",
    ),
    (
        "yellow_tripdata_2024-03.parquet",
        "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-03.parquet",
    ),
    (
        "yellow_tripdata_2025-01.parquet",
        "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet",
    ),
    (
        "yellow_tripdata_2025-02.parquet",
        "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-02.parquet",
    ),
    (
        "yellow_tripdata_2025-03.parquet",
        "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2025-03.parquet",
    ),
]


def format_mb(num_bytes: int) -> str:
    """Format byte counts cleanly in megabytes."""
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def download_file(url: str, dest: Path, force: bool = False) -> None:
    """Stream a file to disk via a temporary .part path to prevent partial files."""
    if dest.exists() and dest.stat().st_size > 0 and not force:
        print(f"[SKIP] {dest.name} ({format_mb(dest.stat().st_size)})")
        return

    dest.parent.mkdir(parents=True, exist_ok=True)
    part_path = dest.with_suffix(dest.suffix + ".part")
    start = time.perf_counter()

    with requests.get(url, stream=True, timeout=60) as resp:
        resp.raise_for_status()
        total_bytes = 0
        with part_path.open("wb") as fh:
            for chunk in resp.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    fh.write(chunk)
                    total_bytes += len(chunk)

    part_path.replace(dest)
    elapsed = time.perf_counter() - start
    print(f"[OK]   {dest.name} ({format_mb(total_bytes)}) in {elapsed:.1f}s")


def main() -> None:
    """Download all configured NYC TLC files into data/raw/."""
    parser = argparse.ArgumentParser(description="Download NYC TLC Q1 2024 & Q1 2025 datasets.")
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download files even if they already exist locally.",
    )
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    overall_start = time.perf_counter()

    for filename, url in DATASET_FILES:
        download_file(url, RAW_DIR / filename, force=args.force)

    total_size = sum((RAW_DIR / name).stat().st_size for name, _ in DATASET_FILES)
    total_elapsed = time.perf_counter() - overall_start
    print(f"\nCompleted {len(DATASET_FILES)} files ({format_mb(total_size)}) in {total_elapsed:.1f}s")


if __name__ == "__main__":
    main()
