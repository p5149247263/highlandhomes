from __future__ import annotations

import argparse
from pathlib import Path

from scripts.config import ZIP_PATH
from scripts.data_io import extract_dataset


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract Highland MVP dataset zip into data/raw")
    parser.add_argument("--zip", type=Path, default=ZIP_PATH, help="Path to highland_mvp_data.zip")
    parser.add_argument("--force", action="store_true", help="Force re-extraction")
    args = parser.parse_args()

    extracted = extract_dataset(zip_path=args.zip, force=args.force)
    print(f"Extracted dataset at: {extracted}")


if __name__ == "__main__":
    main()
