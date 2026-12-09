import data_loader
from models import BenchmarkRun, RunAnalysis, ScenarioAnalysis, SegmentAnalysis
import pandas as pd
import statistics

def calc_single_metric_stats(df: pd.DataFrame, metric: str)-> dict[str, float]:
    metric_data = df[metric]

    mean_value = metric_data.mean()
    median_value = metric_data.median()
    min_value = metric_data.min()
    max_value = metric_data.max()
    p95_value = metric_data.quantile(0.95)
    p99_value = metric_data.quantile(0.99)
    std_value = metric_data.std(ddof=0) 

    result = {
        "mean": float(mean_value),
        "median": float(median_value),
        "min": float(min_value),
        "max": float(max_value),
        "p95": float(p95_value),
        "p99": float(p99_value),
        "standard_dev": float(std_value)
    }

    return result

def calc_metrics_stats(
        df: pd.DataFrame, metrics: list[str]
)-> dict[str, dict[str, float]]:
    result = {}

    for metric in metrics:
        result[metric] = calc_single_metric_stats(df, metric)

    return result

def analyze_frame_budget(df: pd.DataFrame, framebudget_ms: float)-> dict[str, float]:
    overbudget_mask = df["FrameTime"] > framebudget_ms
    total_valid_frames = df["FrameTime"].notna().sum()
    over_budget_count = overbudget_mask.sum()
    over_budget_pct = (over_budget_count / total_valid_frames) * 100

    if over_budget_count < 1:
        mean_over_budget_ms = 0
        max_over_budget_ms = 0
    else:
        excess_times = df.loc[overbudget_mask, "FrameTime"] - framebudget_ms
        mean_over_budget_ms = excess_times.mean()
        max_over_budget_ms = excess_times.max()

    return {
        "frame_budget_ms": framebudget_ms,
        "total_valid_frames": total_valid_frames,
        "over_budget_count": over_budget_count,
        "over_budget_pct": over_budget_pct,
        "mean_over_budget": mean_over_budget_ms,
        "max_over_budget": max_over_budget_ms, 
    }

def identify_dominant_metric(df: pd.DataFrame, metrics: list[str])-> pd.Series:
    dominant_metric = df[metrics].idxmax(axis=1)
    return dominant_metric

def identify_bottleneck(df: pd.DataFrame, metrics: list[str], frame_budget: float)-> dict[str, dict[str, int | float]]:
    bottleneck = {}

    over_budget_mask = df["FrameTime"] > frame_budget
    over_budget_count = over_budget_mask.sum()
    over_budget_df = df[over_budget_mask]

    dominant_metrics = identify_dominant_metric(over_budget_df, metrics)
    filled_dominant_metrics = dominant_metrics.value_counts().reindex(metrics, fill_value=0,)

    for metric in metrics:
        if over_budget_count == 0:
            count = 0
            percentage = 0
        else:
            count = filled_dominant_metrics[metric]
            percentage = (count / over_budget_count) * 100

        bottleneck[metric] = {
            "count" : int(count),
            "percentage" : float(percentage)
        }

    return bottleneck
    
   
def analyze_run(run: BenchmarkRun, metrics, bottleneck_metrics, frame_budget_ms)-> RunAnalysis:
       df = run.frames

       return RunAnalysis(
         run.metadata,
         calc_metrics_stats(df, metrics),
         analyze_frame_budget(df, frame_budget_ms),
         identify_bottleneck(df, bottleneck_metrics, frame_budget_ms)
         )

def group_runs_by_scenario(analysis : list[RunAnalysis])-> dict[str, list[RunAnalysis]]:
    result = {}

    for run in analysis:
        scenario_name = run.metadata.scenario_name

        if scenario_name not in result:
            result[scenario_name] = []


        result[scenario_name].append(run)

    return result

def extract_stat_value(runs: list[RunAnalysis] | list[SegmentAnalysis], metric: str, stat: str)-> list[float]:
    result = []
    for run in runs:
        result.append(run.metric_stats[metric][stat])

    return result

def aggregate_single_metric(runs: list[RunAnalysis] | list[SegmentAnalysis], metric: str)-> dict[str, float]:
    
    return {
        "mean": statistics.mean(extract_stat_value(runs, metric, "mean")),
        "median": statistics.mean(extract_stat_value(runs, metric, "median")),
        "min": min(extract_stat_value(runs, metric, "min")),
        "max": max(extract_stat_value(runs, metric, "max")),
        "p95": statistics.mean(extract_stat_value(runs, metric, "p95")),
        "p99": statistics.mean(extract_stat_value(runs, metric, "p99")),
        "standard_dev": statistics.mean(extract_stat_value(runs, metric, "standard_dev")),
    }

def aggregate_metrics(runs: list[RunAnalysis] | list[SegmentAnalysis], metrics: list[str])-> dict[str, dict[str, float]]:
    result = {}
    for metric in metrics:
        result[metric] = aggregate_single_metric(runs, metric)

    return result

def aggregate_frame_counts(runs: list[RunAnalysis] | list[SegmentAnalysis])-> dict[str, int | float]:
    total_valid_frames = 0
    over_budget_count = 0

    for run in runs:
        total_valid_frames += run.frame_budget_stats["total_valid_frames"]
        over_budget_count += run.frame_budget_stats["over_budget_count"]

    return {
        "total_valid_frames": total_valid_frames,
        "total_over_budget_count": over_budget_count,
        "total_over_budget_pct":  (over_budget_count / total_valid_frames)*100 ,
    }

def aggregate_excess_time(runs: list[RunAnalysis] | list[SegmentAnalysis])-> dict[str, float]:
    total_excess_time = 0
    current_max = 0
    for run in runs:
        if run.frame_budget_stats["over_budget_count"] == 0:
            continue

        total_excess_time += (
            run.frame_budget_stats["over_budget_count"]
            * run.frame_budget_stats["mean_over_budget"]
            )
        current_max = max(current_max, run.frame_budget_stats["max_over_budget"])

    total_overbudget_count = aggregate_frame_counts(runs)["total_over_budget_count"]
    if total_overbudget_count == 0:
        mean_over_budget_ms = 0
    else:
        mean_over_budget_ms = (total_excess_time / total_overbudget_count)

    return {
        "mean_over_budget_ms": mean_over_budget_ms,
        "max_over_budget_ms":  current_max,
    }

def aggregate_frame_budget(runs: list[RunAnalysis] | list[SegmentAnalysis])-> dict[str, float]:
    agg_frame_counts = aggregate_frame_counts(runs)
    agg_excess_time = aggregate_excess_time(runs)

    return {
        "frame_budget_ms": runs[0].frame_budget_stats["frame_budget_ms"],
        **agg_frame_counts,
        ** agg_excess_time
        }

def aggregate_single_bottleneck_distribution(runs: list[RunAnalysis] | list[SegmentAnalysis], metric: str)-> dict[str, float]:
    total_bottleneck_count = 0
    total_overbudget_count = aggregate_frame_counts(runs)["total_over_budget_count"]


    for run in runs:
        total_bottleneck_count += run.bottleneck_stats[metric]["count"]

    if total_overbudget_count == 0:
        total_percentage = 0
    else:
        total_percentage = (total_bottleneck_count / total_overbudget_count) * 100

    return {
        "count" : total_bottleneck_count,
        "percentage" : total_percentage 
    }

def aggregate_bottleneck_distribution(runs: list[RunAnalysis] | list[SegmentAnalysis], metrics: list[str])-> dict[str, dict[str, int | float]]:
    result = {}

    for metric in metrics:
        result[metric] = aggregate_single_bottleneck_distribution(runs, metric)

    return result

def analyze_single_metric_variability(runs: list[RunAnalysis] | list[SegmentAnalysis], metric: str) -> dict[str, float]:
    raw_means = extract_stat_value(runs,metric, "mean")
    mean_val = statistics.mean(raw_means)
    min_val = min(raw_means)
    max_val = max(raw_means)
    range_val = max_val - min_val
    std = statistics.pstdev(raw_means)
    if mean_val == 0.0 :
        cv_pct = 0.0
    else:
        cv_pct = (std / mean_val) * 100

    return { 
        "mean": mean_val,
        "min": min_val,
        "max": max_val,
        "range": range_val,
        "std" : std,
        "cv_pct" : cv_pct,
    }

def analyze_metric_variability(runs: list[RunAnalysis] | list[SegmentAnalysis], metrics: list[str])-> dict[str, dict[str, float]]:
    result = {}
    for metric in metrics:
        result[metric] = analyze_single_metric_variability(runs, metric)

    return result

def analyze_scenario(runs: list[RunAnalysis], metrics: list[str], bottleneck_metrics: list[str])-> ScenarioAnalysis:

    return ScenarioAnalysis(
        scenario_name= runs[0].metadata.scenario_name,
        run_count= len(runs),
        agg_metric_stats= aggregate_metrics(runs, metrics),
        agg_frame_budget_stats= aggregate_frame_budget(runs),
        agg_bottleneck_stats= aggregate_bottleneck_distribution(runs, bottleneck_metrics),
        agg_variability_stats= analyze_metric_variability(runs, metrics)
    )

