from pathlib import Path
import pandas as pd
import models
import re
import csv
from models import BenchmarkRun
import data_loader as dl
import analyzer
import numpy as np


if __name__ == "__main__":

    file_path = Path("C:/Users/parkj/Documents/Unreal Projects/AutomatedProfiler/Saved/Profiling/CSV/2026-11-24_13-47-17/BaseLine_R1_2026-11-24_13-47-18.csv")
    session_dir = Path("C:/Users/parkj/Documents/Unreal Projects/AutomatedProfiler/Saved/Profiling/CSV/2026-11-24_13-47-17")
    
    with open(file_path, "r", encoding="utf-8") as file:
       run = dl.load_benchmark_run(file_path, ["FrameTime", "GPUTime"])

    metrics = ["FrameTime", "GPUTime"]
    print(analyzer.analyze_run(run, metrics, metrics, 16.67))