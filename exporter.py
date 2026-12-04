import json
from pathlib import Path

from models import SessionAnalysis
import serializer

def export_analysis(analysis: SessionAnalysis, output_dir: Path)-> None:
    serialized_data = serializer.to_serializable(analysis)

    output_dir.parent.mkdir(parents=True, exist_ok=True,)

    with output_dir.open("w", encoding="utf-8") as file:
        json.dump(serialized_data, file, indent=4, allow_nan=False)