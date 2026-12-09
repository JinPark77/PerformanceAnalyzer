from pathlib import Path

import data_loader
import analyzer
import spatial_analyzer
import comparator

from models import AnalysisConfig, SessionAnalysis, BenchmarkRun


def analyze_session(runs: list[BenchmarkRun], config: AnalysisConfig,) -> SessionAnalysis:

    #Analyze individual run
    run_analysis = [
        analyzer.analyze_run(
            run,
            config.metrics,
            config.bottleneck_metrics,
            config.frame_budget_ms,
        )
        for run in runs
    ]

    # Aggregate runs by scenario
    grouped_runs = analyzer.group_runs_by_scenario(run_analysis)

    scenario_analysis = [
        analyzer.analyze_scenario(
            scenario_runs,
            config.metrics,
            config.bottleneck_metrics,
        )
        for scenario_runs in grouped_runs.values()
    ]

    # Compare scenarios against baseline
    scenario_comparisons = comparator.compare_all_scenarios(
        scenario_analysis,
        config.baseline_name,
        config.metrics,
        config.stat_keys,
        config.threshold_pct,
    )

    # Analyze individual runs spatially
    run_spatial_analysis = [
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
            run_spatial_analysis
        )
    )

    scenario_spatial_analysis = [
        spatial_analyzer.analyze_scenario_spatial(
            scenario_runs,
            config.metrics,
            config.bottleneck_metrics,
        )
        for scenario_runs in grouped_spatial_runs.values()
    ]

    # Compare spatial scenarios against baseline
    spatial_comparisons = comparator.compare_all_spatial_scenarios(
        scenario_spatial_analysis,
        config.baseline_name,
        config.metrics,
        config.stat_keys,
        config.threshold_pct,
    )

    # create session analysis results
    return SessionAnalysis(
        config=config,
        run_analysis=run_analysis,
        scenario_analysis=scenario_analysis,
        scenario_comparisons=scenario_comparisons,
        run_spatial_analysis=run_spatial_analysis,
        scenario_spatial_analysis=scenario_spatial_analysis,
        spatial_comparisons=spatial_comparisons,
    )