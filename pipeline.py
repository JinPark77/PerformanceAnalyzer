from pathlib import Path

import data_loader
import analyzer
import spatial_analyzer
import comparator

from models import AnalysisConfig, SessionAnalysis


def analyze_session(session_dir: Path, config: AnalysisConfig,) -> SessionAnalysis:

    # Load raw benchmark data
    runs = data_loader.load_session(session_dir, config.metrics)

    #Analyze individual run
    run_analyses = [
        analyzer.analyze_run(
            run,
            config.metrics,
            config.bottleneck_metrics,
            config.frame_budget_ms,
        )
        for run in runs
    ]

    # Aggregate runs by scenario
    grouped_runs = analyzer.group_runs_by_scenario(run_analyses)

    scenario_analyses = [
        analyzer.analyze_scenario(
            scenario_runs,
            config.metrics,
            config.bottleneck_metrics,
        )
        for scenario_runs in grouped_runs.values()
    ]

    # Compare scenarios against baseline
    scenario_comparisons = comparator.compare_all_scenarios(
        scenario_analyses,
        config.baseline_name,
        config.metrics,
        config.stat_keys,
        config.threshold_pct,
    )

    # Analyze individual runs spatially
    run_spatial_analyses = [
        spatial_analyzer.analyze_run_spatial(
            run,
            config.metrics,
            config.bottleneck_metrics,
            config.frame_budget_ms,
            config.segment_size,
            config.spike_multiplier,
        )
        for run in runs
    ]

    # Aggregate spatial runs by scenario
    grouped_spatial_runs = (
        spatial_analyzer.group_spatial_runs_by_scenario(
            run_spatial_analyses
        )
    )

    scenario_spatial_analyses = [
        spatial_analyzer.analyze_scenario_spatial(
            scenario_runs,
            config.metrics,
            config.bottleneck_metrics,
        )
        for scenario_runs in grouped_spatial_runs.values()
    ]

    # Compare spatial scenarios against baseline
    spatial_comparisons = comparator.compare_all_spatial_scenarios(
        scenario_spatial_analyses,
        config.baseline_name,
        config.metrics,
        config.stat_keys,
        config.threshold_pct,
    )

    # create session analysis results
    return SessionAnalysis(
        config=config,
        run_analyses=run_analyses,
        scenario_analyses=scenario_analyses,
        scenario_comparisons=scenario_comparisons,
        run_spatial_analyses=run_spatial_analyses,
        scenario_spatial_analyses=scenario_spatial_analyses,
        spatial_comparisons=spatial_comparisons,
    )