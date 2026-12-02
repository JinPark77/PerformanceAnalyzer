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

@dataclass
class ScenarioAnalysis:
    scenario_name : str
    run_count : int
    agg_metric_stats: dict[str, dict[str, float]]
    agg_frame_budget_stats: dict[str, int | float]
    agg_bottleneck_stats: dict[str, dict[str, int | float]]
    agg_variability_stats: dict[str, dict[str, float]]

@dataclass
class ScenarioComparison:
    baseline_name: str
    candidate_name: str
    metric_comparisions: dict[str, dict[str, dict[str, float | str | None]]]
    frame_budget_comparisions: dict[str, dict[str, float | str | None]]