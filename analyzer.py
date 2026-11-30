import data_loader
from models import BenchmarkRun, RunAnalysis
import pandas as pd

def calc_single_metric_stats(run: BenchmarkRun, metric: str)-> dict[str, float]:
    metric_data = run.frames[metric]

    mean_value = metric_data.mean()
    median_value = metric_data.median()
    min_value = metric_data.min()
    max_value = metric_data.max()
    p95_value = metric_data.quantile(0.95)
    p99_value = metric_data.quantile(0.99)
    std_value = metric_data.std(ddof=0) 

    result = {
        "mean": mean_value,
        "median": median_value,
        "min": min_value,
        "max": max_value,
        "p95": p95_value,
        "p99": p99_value,
        "standard dev" : std_value
    }

    return result

def calc_metrics_stats(
        run: BenchmarkRun, metrics: list[str]
)-> dict[str, dict[str, float]]:
    result = {}

    for metric in metrics:
        result[metric] = calc_single_metric_stats(run, metric)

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
   
    return RunAnalysis(
         run.metadata,
         calc_metrics_stats(run, metrics),
         analyze_frame_budget(run.frames, frame_budget_ms),
         identify_bottleneck(run.frames, bottleneck_metrics, frame_budget_ms)
         )