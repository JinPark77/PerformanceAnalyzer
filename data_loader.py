import re
from pathlib import Path
from datetime import datetime
import csv
from models import RunMetadata, BenchmarkRun
import pandas as pd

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
    file_name = file_path.name
    with open(file_path, "r", encoding="utf-8") as file:
        reader = csv.reader(file)
        rows = list(reader)
     
    if len(rows) < 4:
         raise ValueError("insufficient rows")

    return rows
    
    first_row = rows[0]
    second_row = rows[1]
    second_to_last_row = rows[-2]
    last_row = rows[-1]
    unique_row_length = {len(row) for row in rows}
    unique_row = sorted(unique_row_length)

    initial_header = rows[0]
    final_header = rows[-2]
    added_columns = sorted(set(final_header) - set(initial_header))
    removed_columns = sorted(set(initial_header)-set(final_header))

    same_order = initial_header == final_header[:len(initial_header)]

def extract_from_rows(rows: list[list[str]])-> list[list[str]]:
    return rows[1:-2]

def create_frame_dataframe(frame_rows: list[list[str]], final_header: list[str])-> pd.DataFrame:
    df = pd.DataFrame(frame_rows, columns=final_header)
    df["FrameTime"] = pd.to_numeric(df["FrameTime"], errors="coerce")
    return df

def clean_frame_dataframe(df: pd.DataFrame)-> pd.DataFrame:
    cleaned_df = df.copy()
    for column in cleaned_df.columns:
        if column == "EVENTS":
            continue
        cleaned_df[column] = pd.to_numeric(cleaned_df[column],errors="coerce")
    return cleaned_df

def validate_required_metrics(df: pd.DataFrame, required_metrics: list[str])-> None:
    missing_metrics = []
    for metric in required_metrics:
        if metric not in df.columns:
            missing_metrics.append(metric)
    if missing_metrics:
        raise ValueError(f"no column exist : {missing_metrics}")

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
    df = create_frame_dataframe(frame_rows, rows[-2])
    cleaned_df = clean_frame_dataframe(df)
    validate_required_metrics(cleaned_df, required_metrics)
    validate_metrics_value(cleaned_df,required_metrics)

    return BenchmarkRun(metadata=metadata, frames= cleaned_df)

def load_session(session_dir: Path, required_metrics: list[str])-> list[BenchmarkRun]:
    runs = []
    csvs = discover_csv_files(session_dir)
    for csv in csvs:
        runs.append(load_benchmark_run(csv, required_metrics))

    return runs