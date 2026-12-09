from models import ReportData, SessionAnalysis, BenchmarkRun


def prepare_continuous_data(
    runs: list[BenchmarkRun],
    metrics: list[str],
) -> dict:
    result = {}

    for run in runs:
        scenario_name = run.metadata.scenario_name
        repeat_number = run.metadata.repeat_number
        df = run.frames

        if scenario_name not in result:
            result[scenario_name] = {}

        metric_data = {}

        for metric in metrics:
            metric_data[metric] = df[metric].tolist()

        result[scenario_name][repeat_number] = {
            "distance": df["AutoProfiler/SplineDist"].tolist(),
            "metrics": metric_data,
        }

    return result

from models import BenchmarkRun, RunSpatialAnalysis


def prepare_spike_data(
    runs: list[BenchmarkRun],
    spatial_analysis: list[RunSpatialAnalysis],
) -> dict:
    result = {}

    run_lookup = {
        (run.metadata.scenario_name, run.metadata.repeat_number): run
        for run in runs
    }

    for analysis in spatial_analysis:
        scenario_name = analysis.metadata.scenario_name
        repeat_number = analysis.metadata.repeat_number

        run = run_lookup[(scenario_name, repeat_number)]

        if scenario_name not in result:
            result[scenario_name] = {}

        spike_indices = []

        for segment in analysis.segments.values():
            spike_indices.extend(
                segment.spike_stats["spike_frame_indices"]
            )

        spike_indices.sort()

        spike_frames = run.frames.loc[spike_indices]

        result[scenario_name][repeat_number] = {
            "spike_threshold": analysis.spike_threshold,
            "frame_indices": spike_indices,
            "distance": spike_frames["AutoProfiler/SplineDist"].tolist(),
            "frame_time": spike_frames["FrameTime"].tolist(),
        }

    return result

from models import ScenarioSpatialComparison


def prepare_segment_comparison_data(
    comparisons: list[ScenarioSpatialComparison],
) -> list[dict]:
    result = []

    for comparison in comparisons:
        segment_size = comparison.segment_size

        for segment_id, segment in comparison.segments.items():

            start_distance = segment_id * segment_size
            end_distance = start_distance + segment_size

            for metric, stats in segment.metric_comparisons.items():

                for stat_key, values in stats.items():

                    row = {
                        "baseline_name": comparison.baseline_name,
                        "candidate_name": comparison.candidate_name,
                        "segment_id": segment_id,
                        "start_distance": start_distance,
                        "end_distance": end_distance,
                        "metric": metric,
                        "statistic": stat_key,
                        "baseline_run_count": segment.baseline_run_count,
                        "candidate_run_count": segment.candidate_run_count,
                        "baseline_sample_count": segment.baseline_sample_count,
                        "candidate_sample_count": segment.candidate_sample_count,
                        **values,
                    }

                    result.append(row)

    return result

def prepare_report_data(
    session_id: str,
    runs: list[BenchmarkRun],
    analysis: SessionAnalysis,
) -> ReportData:

    continuous_data = prepare_continuous_data(
        runs,
        analysis.config.metrics,
    )

    spike_data = prepare_spike_data(
        runs,
        analysis.run_spatial_analysis,
    )

    segment_comparison_data = prepare_segment_comparison_data(
        analysis.spatial_comparisons,
    )

    return ReportData(
        session_id=session_id,
        analysis=analysis,
        continuous_data=continuous_data,
        spike_data=spike_data,
        segment_comparison_data=segment_comparison_data,
    )