from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd

from scripts.config import DATASET_FOLDER, GOLD_FILES, ROOT_DIR, ZIP_PATH


def extract_dataset(zip_path: Path | None = None, force: bool = False) -> Path:
    candidate = zip_path or ZIP_PATH
    if DATASET_FOLDER.exists() and not force:
        return DATASET_FOLDER

    if not candidate.exists():
        alt = ROOT_DIR / "data" / "raw" / "highland_mvp_data.zip"
        if alt.exists():
            candidate = alt
        else:
            raise FileNotFoundError(
                f"Dataset zip not found at {candidate}. Place highland_mvp_data.zip in repo root."
            )

    DATASET_FOLDER.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(candidate, "r") as zf:
        zf.extractall(DATASET_FOLDER.parent)

    if not DATASET_FOLDER.exists():
        raise FileNotFoundError("Extraction completed but highland_mvp_data folder was not found.")

    return DATASET_FOLDER


def load_gold_table(key: str) -> pd.DataFrame:
    if key not in GOLD_FILES:
        raise KeyError(f"Unknown gold table key: {key}")

    dataset_folder = extract_dataset()
    table_path = dataset_folder / GOLD_FILES[key]
    if not table_path.exists():
        raise FileNotFoundError(f"Missing gold table: {table_path}")

    return pd.read_csv(table_path)


def load_table(file_name: str) -> pd.DataFrame:
    dataset_folder = extract_dataset()
    path = dataset_folder / file_name
    if not path.exists():
        raise FileNotFoundError(f"Missing table: {path}")
    return pd.read_csv(path)


def save_json(path: Path, payload: dict[str, Any] | list[Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fp:
        json.dump(payload, fp, indent=2, default=str)


def copy_to_frontend(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)
