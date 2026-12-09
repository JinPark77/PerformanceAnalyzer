import csv
import re
from datetime import datetime
from pathlib import Path

import pandas as pd

from models import BenchmarkRun, RunMetadata

FILENAME_PATTERN = re.compile(
    r"(?P<scenario_name>.+)"
    r"_R(?P<repeat_number>\d+)"
    r"_(?P<date>\d{4}-\d{2}-\d{2})"
    r"_(?P<time>\d{2}-\d{2}-\d{2})"
    r"\.csv"
)

def discover_csv_files(session_dir: Path)-> list[Path]:
    
    if not session_dir.exists():
        raise FileNotFoundError("Directory Not Found")
    if not session_dir.is_dir():
        raise NotADirectoryError("Not a Directory")
    
    if session_dir.exists() and session_dir.is_dir():
        results = [
            file 
            for file in session_dir.glob("*.csv")
            if file.is_file()
            ]

    if not results:
        raise FileNotFoundError("No csv file found")
    
    return results

def parse_filename(file_path: Path) -> RunMetadata:
    match = FILENAME_PATTERN.fullmatch(file_path.name)

    if match is None:
        raise ValueError(
            f"Invalid filename: {file_path.name}"
        )
    date = match.group("date")
    time = match.group("time")

    timestamp = datetime.strptime(f"{date}_{time}", "%Y-%m-%d_%H-%M-%S",)

    return RunMetadata(
        scenario_name=match.group("scenario_name"),
        repeat_number=int(match.group("repeat_number")),
        timestamp=timestamp,
        file_path=file_path,
        )

def read_csv_rows(file_path: Path) -> list[list[str]]:
    with open(file_path, "r", encoding="utf-8") as file:
        reader = csv.reader(file)
        rows = list(reader)
     
    if len(rows) < 4:
         raise ValueError("insufficient rows")

    return rows
    
def extract_from_rows(rows: list[list[str]])-> list[list[str]]:
    return rows[1:-2]

def create_frame_dataframe(
    frame_rows: list[list[str]], final_header: list[str],
    required_columns: list[str], file_path: Path,
) -> pd.DataFrame:
    positions = {}
    for column in required_columns:
        matches = [index for index, name in enumerate(final_header) if name == column]
        if not matches:
            raise ValueError(f"{file_path.name}: missing column {column!r}")
        if len(matches) > 1:
            raise ValueError(f"{file_path.name}: duplicate column {column!r}")
        positions[column] = matches[0]

    return pd.DataFrame({
        column: pd.to_numeric(
            [row[index] if index < len(row) else None for row in frame_rows],
            errors="coerce",
        )
        for column, index in positions.items()
    })

def validate_metrics_value(df: pd.DataFrame, required_metrics: list[str])-> None:
    invalid_metrics = []
    for metric in required_metrics:
        if df[metric].isna().all(): 
            invalid_metrics.append(metric)
    if invalid_metrics:
          raise ValueError(
            f"Metrics with no valid data: {invalid_metrics}"
        )

def load_benchmark_run(file_path: Path, required_metrics: list[str]) -> BenchmarkRun:
    metadata = parse_filename(file_path)
    rows = read_csv_rows(file_path)
    frame_rows = extract_from_rows(rows)
    required_columns = list(dict.fromkeys([
        "FrameTime",
        "AutoProfiler/SplineDist",
        "View/PosX",
        "View/PosY",
        "View/PosZ",
        *required_metrics,
    ]))
    cleaned_df = create_frame_dataframe(frame_rows, rows[-2], required_columns, file_path)
    validate_metrics_value(cleaned_df, required_columns)

    return BenchmarkRun(metadata=metadata, frames= cleaned_df)

def load_session(session_dir: Path, required_metrics: list[str])-> list[BenchmarkRun]:
    runs = []
    csvs = discover_csv_files(session_dir)
    for c in csvs:
        runs.append(load_benchmark_run(c, required_metrics))

    return runs