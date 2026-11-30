from dataclasses import dataclass
import pandas as pd
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True)
class RunMetadata:
    scenario_name : str
    repeat_number : int
    timestamp : datetime
    file_path : Path

@dataclass
class BenchmarkRun:
    metadata : RunMetadata
    frames : pd.DataFrame
