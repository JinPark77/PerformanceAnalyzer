from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


import pandas as pd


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

@dataclass
class RunAnalysis:
    metadata: RunMetadata
    metric_stats: dict[str, dict[str, float]]
    frame_budget_stats: dict[str, int | float]
    bottleneck_stats: dict[str, dict[str, int | float]]