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

@dataclass
class SegmentAnalysis:
    segment_id: int
    sample_count: int
    geometry: dict
    metric_stats: dict
    frame_budget_stats: dict
    bottleneck_stats: dict
    spike_stats: dict

@dataclass
class RunSpatialAnalysis:
    metadata: RunMetadata
    segment_size: float
    spike_threshold: float
    segments: dict[int, SegmentAnalysis]

@dataclass
class AggregatedSegmentAnalysis:
    segment_id: int
    run_count: int
    total_sample_count: int
    agg_metric_stats: dict
    agg_frame_budget_stats: dict
    agg_bottleneck_stats: dict
    agg_variability_stats: dict
    agg_spike_stats: dict


@dataclass
class ScenarioSpatialAnalysis:
    scenario_name: str
    run_count: int
    segment_size: float
    segments: dict[int, AggregatedSegmentAnalysis]

@dataclass
class SegmentComparison:
    segment_id: int
    baseline_run_count: int
    candidate_run_count: int
    baseline_sample_count: int
    candidate_sample_count: int
    metric_comparisons: dict
    frame_budget_comparisons: dict


@dataclass
class ScenarioSpatialComparison:
    baseline_name: str
    candidate_name: str
    segment_size: float
    segments: dict[int, SegmentComparison]

@dataclass
class AnalysisConfig:
    baseline_name: str
    metrics: list[str]
    bottleneck_metrics: list[str]
    stat_keys: list[str]
    frame_budget_ms: float
    segment_size: float
    spike_multiplier: float
    threshold_pct: float

@dataclass
class SessionAnalysis:
    config: AnalysisConfig
    run_analysis: list[RunAnalysis]
    scenario_analysis: list[ScenarioAnalysis]
    scenario_comparisons: list[ScenarioComparison]
    run_spatial_analysis: list[RunSpatialAnalysis]
    scenario_spatial_analysis: list[ScenarioSpatialAnalysis]
    spatial_comparisons: list[ScenarioSpatialComparison]

@dataclass
class ReportData:
    session_id: str
    analysis: SessionAnalysis
    continuous_data: dict
    spike_data: dict
    segment_comparison_data: list[dict]