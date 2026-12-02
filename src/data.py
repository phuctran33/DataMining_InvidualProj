"""Download the public Kaggle CSV, preserve it, and validate the assignment gates."""

import argparse
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import BadZipFile, ZipFile

import pandas as pd

from .paths import RAW_DIR, ensure_directories

DATASET_URL = "https://www.kaggle.com/datasets/rush4ratio/video-game-sales-with-ratings"
DOWNLOAD_URL = "https://www.kaggle.com/api/v1/datasets/download/rush4ratio/video-game-sales-with-ratings"
CSV_NAME = "Video_Games_Sales_as_at_22_Dec_2016.csv"
NUMERIC_COLUMNS = [
    "Year_of_Release", "NA_Sales", "EU_Sales", "JP_Sales", "Other_Sales",
    "Global_Sales", "Critic_Score", "Critic_Count", "User_Score", "User_Count",
]
CATEGORICAL_COLUMNS = ["Name", "Platform", "Genre", "Publisher", "Developer", "Rating"]


def ensure_video_game_data(archive_path: Path | None = None) -> Path:
    """Use a local CSV first; otherwise download or read a supplied Kaggle ZIP.

    Only the expected CSV is read from the ZIP, never arbitrary archive paths.
    Existing raw data is never modified. If Kaggle requires login, download the
    file manually from DATASET_URL and place it under data/raw/.
    """
    ensure_directories()
    destination = RAW_DIR / CSV_NAME
    if destination.is_file():
        return destination
    if archive_path is not None:
        payload = archive_path.read_bytes()
    else:
        request = Request(DOWNLOAD_URL, headers={"User-Agent": "data-mining-course-project/0.1"})
        try:
            with urlopen(request, timeout=120) as response:
                payload = response.read()
        except OSError as exc:
            raise RuntimeError(
                f"Cannot download Kaggle data. Download manually from {DATASET_URL} "
                f"and put {CSV_NAME} in {RAW_DIR}."
            ) from exc
    try:
        with ZipFile(io.BytesIO(payload)) as archive:
            matches = [name for name in archive.namelist() if Path(name).name == CSV_NAME]
            if len(matches) != 1:
                raise ValueError(f"Expected one {CSV_NAME}; found {matches}")
            csv_bytes = archive.read(matches[0])
    except BadZipFile as exc:
        raise RuntimeError(f"Kaggle did not return a ZIP. Download manually: {DATASET_URL}") from exc
    destination.write_bytes(csv_bytes)
    return destination


def load_video_games(path: Path | None = None) -> pd.DataFrame:
    """Đọc CSV và thử chuyển các thuộc tính số theo schema.

    Cùng quy tắc pd.to_numeric(errors='coerce') áp dụng cho mọi cột số.
    Hàm không dò hoặc thay riêng một token cụ thể. Giá trị không parse được
    trở thành NaN; notebook EDA kiểm toán các token trước khi chấp nhận bản này.
    """
    frame = pd.read_csv(path if path is not None else ensure_video_game_data())
    missing_columns = set(NUMERIC_COLUMNS + CATEGORICAL_COLUMNS) - set(frame.columns)
    if missing_columns:
        raise ValueError(f"Unexpected CSV schema; missing: {sorted(missing_columns)}")
    for column in NUMERIC_COLUMNS:
        frame[column] = pd.to_numeric(frame[column], errors="coerce")
    return frame


def validate_tabular_requirements(frame: pd.DataFrame) -> dict:
    """Check all four dataset conditions explicitly; fail on an unsuitable file."""
    numeric = frame.select_dtypes(include="number").columns
    categorical = frame.select_dtypes(exclude="number").columns
    checks = {
        "at_least_10000_rows": len(frame) >= 10_000,
        "at_least_10_columns": len(frame.columns) >= 10,
        "numeric_and_categorical": len(numeric) > 0 and len(categorical) > 0,
        "at_least_one_column_missing_5pct": bool(frame.isna().mean().ge(0.05).any()),
    }
    report = {"rows": len(frame), "columns": len(frame.columns), "checks": checks}
    if not all(checks.values()):
        raise ValueError(f"Dataset does not meet assignment requirements: {report}")
    return report


def write_manifest(path: Path, frame: pd.DataFrame) -> Path:
    manifest = {
        "source": DATASET_URL,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "file": path.name,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        **validate_tabular_requirements(frame),
        "missing_fraction_analysis_copy": frame.isna().mean().to_dict(),
        "note": "Numeric parsing uses to_numeric(errors='coerce'); inspect the EDA conversion audit. Raw CSV unchanged.",
    }
    destination = RAW_DIR / "video_games_manifest.json"
    destination.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="Optional ZIP already downloaded from Kaggle")
    args = parser.parse_args()
    path = ensure_video_game_data(args.archive)
    frame = load_video_games(path)
    print(json.dumps(validate_tabular_requirements(frame), indent=2))
    print(f"CSV: {path}")
    print(f"Manifest: {write_manifest(path, frame)}")


if __name__ == "__main__":
    main()
