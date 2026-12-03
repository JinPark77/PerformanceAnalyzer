import pandas as pd
import numpy as np
import analyzer
import models

def validate_spline_distance(df: pd.DataFrame)-> None:
    distance = df["AutoProfiler/SplineDist"]
    if (distance.diff() < 0).any() or distance.isna().any():
        raise ValueError("Invalid distance value")

def assign_segments(df: pd.DataFrame, segment_size: float)-> pd.DataFrame:
    df_indexed= df.copy()
    df_indexed["segment_id"] = (df_indexed["AutoProfiler/SplineDist"] // segment_size).astype(int)
    print(df_indexed.groupby("segment_id"))

    return df_indexed

def extract_segment_geometry(df: pd.DataFrame)-> dict:
    start_distance = df["AutoProfiler/SplineDist"].iloc[0]
    end_distance = df["AutoProfiler/SplineDist"].iloc[-1]
    positions = df[["View/PosX", "View/PosY", "View/PosZ"]].to_numpy().tolist()
    start_position = positions[0]
    end_position = positions[-1]

    return {
        "start_distance": start_distance,
        "end_distance": end_distance,
        "start_position": start_position,
        "end_position": end_position,
        "path_points" : positions
    }

def extract_all_segment_geometries(df: pd.DataFrame)-> dict:
    result = {}
    for segment_id, segment_df in df.groupby("segment_id"):
        result[segment_id] = extract_segment_geometry(segment_df)

    return result

def analyze_segment_performance(
    segment_df: pd.DataFrame,
    metrics: list[str],
    bottleneck_metrics: list[str],
    frame_budget_ms: float,
) -> dict:
    segment_metric_stats = analyzer.calc_metrics_stats(segment_df, metrics)
    segment_frame_budget_stats = analyzer.analyze_frame_budget(segment_df, frame_budget_ms)
    segment_bottleneck = analyzer.identify_bottleneck(segment_df, bottleneck_metrics, frame_budget_ms)

    return {
        "metric_stats": segment_metric_stats,
        "frame_budget_stats": segment_frame_budget_stats,
        "bottleneck_stats": segment_bottleneck,
    }

def analyze_all_segment_performance(
    df: pd.DataFrame,
    metrics: list[str],
    bottleneck_metrics: list[str],
    frame_budget_ms: float,
)-> dict:
    result = {}

    for segment_id, segment_df in df.groupby("segment_id"):
        result[segment_id] = analyze_segment_performance(segment_df, metrics, bottleneck_metrics, frame_budget_ms)

    return result

def calculate_spike_threshold(df: pd.DataFrame, spike_multiplier: float)-> float:
    return df["FrameTime"].median() * spike_multiplier

def detect_segment_spikes(segment_df: pd.DataFrame, spike_threshold: float)-> dict:
    mask = segment_df["FrameTime"] > spike_threshold
    spike_count = mask.sum()

    valid_frame_count = segment_df["FrameTime"].count()
    spike_pct = (spike_count / valid_frame_count * 100 if valid_frame_count > 0 else 0.0)
    spike_frame_indices = segment_df[mask].index.to_list()

    return {
        "spike_threshold": spike_threshold,
        "spike_count": spike_count,
        "spike_pct": spike_pct,
        "spike_frame_indices": spike_frame_indices,
    }

def analyze_all_segment_spikes(df: pd.DataFrame, spike_threshold: float)-> dict[int, dict]:
    result = {}
    for segment_id, segment_df in df.groupby("segment_id"):
        result[segment_id] = detect_segment_spikes(segment_df, spike_threshold)

    return result

def analyze_run_spatial(
        run: models.BenchmarkRun,
        metrics: list[str],
        bottleneck_metrics: list[str],
        frame_budget_ms: float,
        segment_size: float,
        spike_multiplier: float,)-> models.RunSpatialAnalysis:
    df = run.frames
    validate_spline_distance(df)
    segmented_df = assign_segments(df, segment_size)
    geometries = extract_all_segment_geometries(segmented_df)
    performance = analyze_all_segment_performance(segmented_df, metrics, bottleneck_metrics, frame_budget_ms)

    spike_threshold = calculate_spike_threshold(segmented_df, spike_multiplier)
    spikes = analyze_all_segment_spikes(segmented_df, spike_threshold)

    segments = {}
    for segment_id in geometries:
        segments[segment_id] = models.SegmentAnalysis(
            segment_id=segment_id,
            sample_count=performance[segment_id]["frame_budget_stats"]["total_valid_frames"],
            geometry=geometries[segment_id],
            metric_stats=performance[segment_id]["metric_stats"],
            frame_budget_stats=performance[segment_id]["frame_budget_stats"],
            bottleneck_stats=performance[segment_id]["bottleneck_stats"],
            spike_stats=spikes[segment_id],
        )


    return models.RunSpatialAnalysis(
        metadata= run.metadata,
        segment_size= segment_size,
        spike_threshold= spike_threshold,
        segments= segments
    )

def group_spatial_runs_by_scenario(runs: list[models.RunSpatialAnalysis])-> dict[str, list[models.RunSpatialAnalysis]]:
    result = {}

    for run in runs:
        scenario_name = run.metadata.scenario_name

        if scenario_name not in result:
            result[scenario_name] = []

        result[scenario_name].append(run)
    
    return  result

def group_segments_by_id(runs: list[models.RunSpatialAnalysis]) -> dict[int, list[models.SegmentAnalysis]]:
    result = {}

    for run in runs:
        for segment_id, segment in run.segments.items():
            if segment_id not in result:
                result[segment_id] = []

            result[segment_id].append(segment) 

    return result

def aggregate_segment_spikes(segments: list[models.SegmentAnalysis])-> dict[str, int | float]:
    total_sample_count = 0
    total_spike_count = 0
    runs_with_spikes = 0

    for segment in segments:
        spike_count = segment.spike_stats["spike_count"]

        total_sample_count += segment.sample_count
        total_spike_count += spike_count

        if spike_count > 0:
            runs_with_spikes += 1

    total_spike_pct = (total_spike_count / total_sample_count) * 100 if total_sample_count > 0 else 0.0

    return {
        "total_sample_count": total_sample_count,
        "total_spike_count": total_spike_count,
        "total_spike_pct": total_spike_pct,
        "runs_with_spikes": runs_with_spikes,
    }

def aggregate_segment(
    segment_id: int,
    segments: list[models.SegmentAnalysis],
    metrics: list[str],
    bottleneck_metrics: list[str],
) -> models.AggregatedSegmentAnalysis:
    spike_stats = aggregate_segment_spikes(segments)

    return models.AggregatedSegmentAnalysis(
        segment_id=segment_id,
        run_count=len(segments),
        total_sample_count=spike_stats["total_sample_count"],
        agg_metric_stats=analyzer.aggregate_metrics(
            segments, metrics
        ),
        agg_frame_budget_stats=analyzer.aggregate_frame_budget(
            segments
        ),
        agg_bottleneck_stats=analyzer.aggregate_bottleneck_distribution(
            segments, bottleneck_metrics
        ),
        agg_variability_stats=analyzer.analyze_metric_variability(
            segments, metrics
        ),
        agg_spike_stats=spike_stats,
    )

def analyze_scenario_spatial(
    runs: list[models.RunSpatialAnalysis],
    metrics: list[str],
    bottleneck_metrics: list[str],
) -> models.ScenarioSpatialAnalysis:
    grouped_segments = group_segments_by_id(runs)
    aggregated_segments = {}

    for segment_id, segments in grouped_segments.items():
        aggregated_segments[segment_id] = aggregate_segment(
            segment_id,
            segments,
            metrics,
            bottleneck_metrics,
        )

    return models.ScenarioSpatialAnalysis(
        scenario_name=runs[0].metadata.scenario_name,
        run_count=len(runs),
        segment_size=runs[0].segment_size,
        segments=aggregated_segments,
    )