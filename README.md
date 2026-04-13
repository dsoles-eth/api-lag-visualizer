# API Lag Visualizer

![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![PyPI Version](https://img.shields.io/pypi/v/api-lag-visualizer.svg)
![GitHub Stars](https://img.shields.io/github/stars/developer/api-lag-visualizer?style=social)

**API Lag Visualizer** is a powerful CLI tool designed for backend developers and DevOps engineers to audit local API call latencies. It automatically identifies bottlenecks, analyzes response time trends, and generates comprehensive reports to optimize development environment performance.

## Features

- **📊 Latency Tracking**: Automatically measures and records response times for all active API endpoints during local execution.
- **🚨 Bottleneck Detection**: Intelligently identifies endpoints exceeding configurable latency thresholds to pinpoint performance issues.
- **⚖️ Comparative Analysis**: Compares latency metrics across different environments or code builds to track improvements over time.
- **📝 Rich Reporting**: Generates professional HTML and Markdown reports highlighting slow paths, visual trends, and actionable insights.
- **🔍 Contextual Analysis**: Parses network logs and request bodies to provide context on the root causes of latency spikes.
- **🔔 Instant Alerts**: Triggers immediate CLI notifications when critical latency anomalies are detected.
- **📦 Flexible Export**: Exports metrics to JSON or CSV formats for seamless integration with existing monitoring dashboards and CI/CD pipelines.

## Installation

Install the package directly from PyPI using `pip`. Ensure you have Python 3.8 or higher installed.

```bash
pip install api-lag-visualizer
```

For development or specific dependency installation:

```bash
pip install git+https://github.com/developer/api-lag-visualizer.git
```

## Quick Start

Run the visualizer in your local development environment to start tracking API calls.

```bash
# Initialize a tracking session for a specific base URL
api-lag-visualizer track --url https://api.example.com --duration 300

# Generate an instant HTML report after execution
api-lag-visualizer report --format html --output report.html

# Export data for external analysis
api-lag-visualizer export --format json --file metrics.json
```

## Usage

The tool provides a suite