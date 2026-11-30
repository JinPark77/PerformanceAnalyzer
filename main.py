from pathlib import Path
import pandas as pd
import models
import re
import csv
from models import BenchmarkRun
import data_loader as dl
import numpy as np




if __name__ == "__main__":

    file_path = Path("C:/Users/parkj/Documents/Unreal Projects/AutomatedProfiler/Saved/Profiling/CSV/2026-11-24_13-47-17/BaseLine_R1_2026-11-24_13-47-18.csv")
    with open(file_path, "r", encoding="utf-8") as file:
       run = dl.load_benchmark_run(file_path, ["FrameTime", "GPUTime"])

    print(run.metadata)
    print(run.frames.shape)
    print(run.frames["FrameTime"].mean())