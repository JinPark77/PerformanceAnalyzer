# %%
from IPython import get_ipython

from pathlib import Path
import argparse
import json

from models import AnalysisConfig
from pipeline import analyze_session
import exporter


def main() -> None:
   args = parse_arguments()

   session_dir = args.session_dir
   config = load_analysis_config(args.config)

   result = analyze_session(session_dir, config)

   print("Analysis completed.")
   print(f"Runs: {len(result.run_analyses)}")
   print(f"Scenarios: {len(result.scenario_analyses)}")
   print(f"Scenario Comparisons: {len(result.scenario_comparisons)}")
   print(f"Spatial Runs: {len(result.run_spatial_analyses)}")
   print(f"Spatial Scenarios: {len(result.scenario_spatial_analyses)}")
   print(f"Spatial Comparisons: {len(result.spatial_comparisons)}")

   output_path = session_dir / "analysis" / "session_analysis.json"

   exporter.export_analysis(result, output_path)
   print(f"Analysis exported: {output_path}")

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