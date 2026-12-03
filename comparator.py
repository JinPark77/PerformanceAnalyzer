from models import ScenarioAnalysis, ScenarioComparison, AggregatedSegmentAnalysis, SegmentComparison, ScenarioSpatialAnalysis, ScenarioSpatialComparison

def find_baseline(
        scenarios: list[ScenarioAnalysis] | list[ScenarioSpatialAnalysis],
        baseline_name: str
)-> ScenarioAnalysis:
    match = next(
        (scenario for scenario in scenarios
         if scenario.scenario_name == baseline_name),
         None
         )
    if match is None:
        raise ValueError(f"Baseline is not found : {baseline_name}")
    return match

def compare_values(baseline: float, candidate: float)-> dict[str, float | None]:
    delta_pct = ((candidate - baseline) / baseline) * 100 if baseline != 0 else None

    return {
        "baseline": baseline,
        "candidate": candidate,
        "delta": candidate - baseline,
        "delta_pct": delta_pct,
    }

def compare_single_metric(
        baseline: ScenarioAnalysis | AggregatedSegmentAnalysis,
        candidate: ScenarioAnalysis | AggregatedSegmentAnalysis,
        metric: str,
        stat_keys: list[str]
)-> dict[str, dict[str, float | None]]:
    result = {}

    for stat_key in stat_keys:
        baseline_value = baseline.agg_metric_stats[metric][stat_key]
        candidate_value = candidate.agg_metric_stats[metric][stat_key]
        result[stat_key] = compare_values(baseline_value, candidate_value)

    return result
    
def compare_all_metrics(
        baseline: ScenarioAnalysis | AggregatedSegmentAnalysis,
        candidate: ScenarioAnalysis | AggregatedSegmentAnalysis,
        metrics: list[str],
        stat_keys: list[str]
)-> dict[str, dict[str, dict[str, float | None]]]:
    result = {}
    for metric in metrics:
        result[metric] = compare_single_metric(baseline, candidate, metric, stat_keys)

    return result

def compare_frame_budget(
       baseline: ScenarioAnalysis | AggregatedSegmentAnalysis,
        candidate: ScenarioAnalysis | AggregatedSegmentAnalysis,
        )-> dict[str, dict[str, float|None]]:
    baseline_stats = baseline.agg_frame_budget_stats
    candidate_stats = candidate.agg_frame_budget_stats

    stat_keys = ["total_over_budget_pct",
                 "mean_over_budget_ms",
                 "max_over_budget_ms",]

    result = {}
    
    for stat_key in stat_keys:
        result[stat_key] = compare_values(baseline_stats[stat_key], candidate_stats[stat_key])

    return result

def classify_change(delta_pct: float| None, threadshold_pct: float)-> str:
    if delta_pct is None:
        return "undefined"
    
    if delta_pct > threadshold_pct:
        return "regressed"
    elif delta_pct < -threadshold_pct:
        return "improved"
    else:
        return "unchanged"

def classify_metric_comparison(
    comparison: dict[str, dict[str, dict[str, float | None]]],
    threshold_pct: float,
) -> dict[str, dict[str, dict[str, float | str | None]]]:
    result = {}
    for metric, stats in comparison.items():
        result[metric] = {}

        for stat_key, stat_values in stats.items():
            classification = classify_change(stat_values["delta_pct"], threshold_pct)
            classified_stats = {
                 **stat_values,
                 "classification": classification
                }
            result[metric][stat_key] = classified_stats

    return result

def classify_frame_budget_comparison(
    comparison: dict[str, dict[str, float | None]],
    threshold_pct: float,
) -> dict[str, dict[str, float | str | None]]:
    result = {}

    for stat_key, stats in comparison.items():
        classification = classify_change(stats["delta_pct"], threshold_pct)

        result[stat_key] = {
            **stats,
            "classification": classification
        }

    return result


def compare_scenario(
        baseline: ScenarioAnalysis,
        candidate: ScenarioAnalysis,
        metrics: list[str],
        stat_keys: list[str],
        threshold_pct: float)-> ScenarioComparison:
    metric_comparison = compare_all_metrics(baseline, candidate, metrics,stat_keys)
    frame_budget_comparison = compare_frame_budget(baseline, candidate)
    classified_metric = classify_metric_comparison(metric_comparison, threshold_pct)
    classified_frame_budget = classify_frame_budget_comparison(frame_budget_comparison, threshold_pct)

    return ScenarioComparison(
        baseline.scenario_name,
        candidate.scenario_name,
        classified_metric,
        classified_frame_budget,
    )
      
def compare_all_scenarios(
    scenarios: list[ScenarioAnalysis],
    baseline_name: str,
    metrics: list[str],
    stat_keys: list[str],
    threshold_pct: float,
) -> list[ScenarioComparison]:
    baseline = find_baseline(scenarios, baseline_name)

    result = []
    for candidate in scenarios:
        if candidate.scenario_name == baseline_name:
            continue
        comparison = compare_scenario(baseline, candidate, metrics, stat_keys, threshold_pct)
        result.append(comparison)

    return result
    
def compare_segment(
    baseline: AggregatedSegmentAnalysis,
    candidate: AggregatedSegmentAnalysis,
    metrics: list[str],
    stat_keys: list[str],
    threshold_pct: float,
) -> SegmentComparison:
    metric_comparison = compare_all_metrics(baseline, candidate, metrics, stat_keys,)
    frame_budget_comparison = compare_frame_budget(baseline,candidate,)
    classified_metric = classify_metric_comparison(metric_comparison, threshold_pct,)
    classified_frame_budget = classify_frame_budget_comparison(frame_budget_comparison, threshold_pct,)

    return SegmentComparison(
        segment_id=baseline.segment_id,
        baseline_run_count=baseline.run_count,
        candidate_run_count=candidate.run_count,
        baseline_sample_count=baseline.total_sample_count,
        candidate_sample_count=candidate.total_sample_count,
        metric_comparisons=classified_metric,
        frame_budget_comparisons=classified_frame_budget,
    )

def compare_scenario_spatial(
    baseline: ScenarioSpatialAnalysis,
    candidate: ScenarioSpatialAnalysis,
    metrics: list[str],
    stat_keys: list[str],
    threshold_pct: float,
) -> ScenarioSpatialComparison:
    common_ids = (baseline.segments.keys() & candidate.segments.keys())

    result = {}

    for segment_id in sorted(common_ids):
        result[segment_id] = compare_segment(
            baseline.segments[segment_id],
            candidate.segments[segment_id],
            metrics,
            stat_keys,
            threshold_pct,
        )

    return ScenarioSpatialComparison(
        baseline_name=baseline.scenario_name,
        candidate_name=candidate.scenario_name,
        segment_size=baseline.segment_size,
        segments=result,
    )

def compare_all_spatial_scenarios(
    scenarios: list[ScenarioSpatialAnalysis],
    baseline_name: str,
    metrics: list[str],
    stat_keys: list[str],
    threshold_pct: float,
) -> list[ScenarioSpatialComparison]:
    baseline = find_baseline(scenarios, baseline_name)
    result = []

    for candidate in scenarios:
        if candidate.scenario_name == baseline_name:
            continue

        comparison = compare_scenario_spatial(
            baseline,
            candidate,
            metrics,
            stat_keys,
            threshold_pct,
        )

        result.append(comparison)

    return result