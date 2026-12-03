# %%
from IPython import get_ipython

from pathlib import Path

from models import AnalysisConfig
from pipeline import analyze_session


def main() -> None:
    session_dir = Path("C:/Users/parkj/Documents/Unreal Projects/AutomatedProfiler/Saved/Profiling/CSV/2026-12-02_13-57-50")

    config = AnalysisConfig(
        baseline_name="BaseLine",
        metrics=["FrameTime", "GPUTime"],
        bottleneck_metrics=["FrameTime", "GPUTime"],
        stat_keys=["mean", "median", "p95", "p99", "max"],
        frame_budget_ms=16.67,
        segment_size=50.0,
        spike_multiplier=2.0,
        threshold_pct=5.0,
    )

    result = analyze_session(session_dir, config)

    print("Analysis completed.")
    print(f"Runs: {len(result.run_analyses)}")
    print(f"Scenarios: {len(result.scenario_analyses)}")
    print(f"Scenario Comparisons: {len(result.scenario_comparisons)}")
    print(f"Spatial Runs: {len(result.run_spatial_analyses)}")
    print(f"Spatial Scenarios: {len(result.scenario_spatial_analyses)}")
    print(f"Spatial Comparisons: {len(result.spatial_comparisons)}")


if __name__ == "__main__":
    main()
# %%