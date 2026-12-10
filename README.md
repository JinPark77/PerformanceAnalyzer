# Unreal Automated Benchmark & Spatial Regression Analyzer

An automated performance benchmarking and spatial regression analysis tool for Unreal Engine, built with C++ and Python.

## Overview

Performance profiling and A/B testing in complex 3D environments often involve repetitive manual workflows, inconsistent test conditions, and time-consuming data analysis.

This project aims to streamline the profiling workflow by automating benchmark execution, standardizing test conditions, and identifying performance regressions across both temporal and spatial dimensions.

The system combines Unreal Engine's profiling capabilities with a Python-based data analysis pipeline, providing actionable performance insights through interactive reports and in-editor visualization.

## Key Features

### Automated Benchmark Execution

- Configurable benchmark scenarios using Console Variables (CVars) and Data Layers
- Deterministic camera paths with constant-speed spline traversal
- Configurable warm-up duration and repeated benchmark runs
- Automated Play In Editor (PIE) session management
- Performance metric collection using Unreal Engine's CSV Profiler
- Session-based data storage for reproducible analysis

### Performance Analysis

- Automated CSV data ingestion and processing
- Statistical analysis of frame time and GPU performance
- Performance aggregation across repeated benchmark runs
- Baseline-to-candidate performance comparison
- Configurable performance spike detection

### Spatial Regression Analysis

- Distance-based segmentation of benchmark paths
- Location-specific performance analysis
- Identification of spatial performance bottlenecks
- Segment-level regression comparison against a baseline scenario

### Performance Visualization

- Interactive HTML reports
- Scenario-level and segment-level performance comparisons
- Performance metric visualization along benchmark paths
- Color-coded spatial performance visualization within the Unreal Editor

## System Architecture

```text
Unreal Engine (C++)
    |
    |-- Benchmark Configuration
    |-- Automated Session Controller
    |-- Camera Traversal
    |-- Performance Data Capture
    |
    v
CSV Performance Data
    |
    v
Analysis Pipeline (Python)
    |
    |-- Data Loading & Processing
    |-- Statistical Analysis
    |-- Spatial Segmentation
    |-- Regression Analysis
    |
    v
Analysis Results
    |
    |-- Interactive HTML Report
    |-- Unreal Editor Visualization
```

## Technical Stack

| Category | Technologies |
|---|---|
| Engine | Unreal Engine 5 |
| Languages | C++, Python |
| Editor Tools | Unreal Editor Subsystem, Editor Utility Widget |
| Profiling | Unreal CSV Profiler |
| Data Analysis | Pandas, NumPy |
| Data Formats | CSV, JSON |
| Version Control | Git, GitHub |

## Design Objectives

- **Automation** — Minimize repetitive manual profiling workflows
- **Reproducibility** — Maintain consistent benchmark conditions across scenarios
- **Modularity** — Separate benchmark execution, data analysis, and visualization
- **Extensibility** — Support additional performance metrics and benchmark configurations
- **Actionability** — Translate raw profiling data into meaningful, location-specific performance insights

## Potential Applications

Although developed within Unreal Engine, the underlying benchmarking and analysis workflow is applicable to a broader range of real-time 3D applications:

- Real-time rendering and visualization
- Simulation environments
- Automotive visualization
- Virtual production
- Large-scale 3D environment optimization

## Related Project

[Unreal Automated Benchmark](https://github.com/JinPark77/AutomatedProfiler)

The companion Unreal Engine tool responsible for
automated benchmark execution and performance data collection.
