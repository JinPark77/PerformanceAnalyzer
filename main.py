from pathlib import Path
import pandas as pd
import models
import re
import csv
from models import BenchmarkRun
import data_loader as dl
import analyzer
import numpy as np
from pprint import pprint


if __name__ == "__main__":

   file_path = Path("C:/Users/parkj/Documents/Unreal Projects/AutomatedProfiler/Saved/Profiling/CSV/2026-11-24_13-47-17/BaseLine_R1_2026-11-24_13-47-18.csv")
   session_dir = Path("C:/Users/parkj/Documents/Unreal Projects/AutomatedProfiler/Saved/Profiling/CSV/2026-11-24_13-47-17")
    
   metrics = ["FrameTime", "GPUTime"]
   runs = dl.load_session(session_dir, metrics)

   an_list = []
   for run in runs:
      an_list.append(analyzer.analyze_run(run, metrics, metrics, 16.67))

   grouped_runs = analyzer.group_runs_by_scenario(an_list)
   #pprint(an_list)

   for scenarios_runs in grouped_runs.values():
      pprint(analyzer.analyze_scenario(scenarios_runs, metrics, metrics))