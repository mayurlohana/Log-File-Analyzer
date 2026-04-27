# Log File Analyzer

## Description
A flexible, OOP-based Python program that parses `.log` files, extracts timestamp and log level data, and generates useful summaries and visualizations. It handles malformed lines gracefully and supports both Command-Line (CLI) and Graphical User Interface (GUI) interactions.

## Features
- **Regex-based Parsing:** Extracts timestamps and levels (`INFO`, `WARNING`, `ERROR`, `DEBUG`) and automatically ignores or notes malformed entries.
- **Detailed Summary:** Generates summaries including log level counts, time range of logs, and frequent errors.
- **Visualization:** Integrates `matplotlib` to render a bar chart of log frequencies.
- **Data Export:** Capability to dump parsed logs into structured `.json` formats.
- **Search & Filter:** CLI/GUI features allowing filtering by level and exact keyword matching.
- **GUI Operations:** Simple `tkinter` built layout for visual selection and interactive filtering.

## Getting Started

### Prerequisites
Make sure you have Python 3.8+ installed. Install the requirements via:
```bash
pip install -r requirements.txt
```
*(Requires `matplotlib` for charting)*

### Usage

**1. CLI Mode (Command Line)**
Analyze a specific file and dump the summary layout in terminal:
```bash
python main.py sample_logs/server.log
```

Export structured JSON file:
```bash
python main.py sample_logs/server.log --export output.json
```

Launch log-level bar chart visualization:
```bash
python main.py sample_logs/server.log --plot
```

**2. GUI Mode (Graphical User Interface)**
Just launch the analyzer with no arguments or use `--gui`:
```bash
python main.py
```
From the GUI, use the **Load Log File** to select your `.log` file, and interact with the Dropdowns and Search fields. Click **Show Stats Chart** for the graph.
