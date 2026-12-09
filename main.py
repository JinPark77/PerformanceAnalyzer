# %%
from IPython import get_ipython

from pathlib import Path
import argparse
import json

from models import AnalysisConfig
from pipeline import analyze_session
import exporter
import data_loader
import report_data
import report_generator


def main() -> None:
   args = parse_arguments()

   session_dir = args.session_dir
   config = load_analysis_config(args.config)

   # Load raw data
   runs = data_loader.load_session(session_dir, [*config.metrics, *config.bottleneck_metrics])

   # analyze session data
   result = analyze_session(runs, config)
   # Export analysis
   analysis_output_path = session_dir / "analysis" / "session_analysis.json"
   exporter.export_analysis(result, analysis_output_path)

   # Prepare report data
   prepared_data = report_data.prepare_report_data(
        session_dir.name,
        runs,
        result,
    )

   # Generate HTML report
   report_path = session_dir / "reports" / "report.html"
   report_generator.generate_html_report(prepared_data, report_path)

   print(f"HTML report generated: {report_path}")

def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser()

    parser.add_argument("--session-dir", type=Path, required=True, help="Path to benchmark session directory")
    parser.add_argument("--config", type=Path, required=True, help="Path to analysis config json file")

    return parser.parse_args()

def load_analysis_config(config_path: Path)-> AnalysisConfig:
   with config_path.open("r", encoding="utf-8") as file:
      config_json = json.load(file)
       
   return AnalysisConfig(**config_json)

       
if __name__ == "__main__":
    main()
# %%