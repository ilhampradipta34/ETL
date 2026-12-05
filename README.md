# Python ETL Practice Project

This project is a hands-on exercise in building an **ETL (Extract, Transform, Load)** pipeline with Python and pandas. It combines people data (names, heights, and weights) from multiple file formats, converts the measurements to metric units, and saves the results as a CSV file.

## What the pipeline does

1. **Extract** — reads CSV, JSON Lines, and XML files from the project folder. It skips `transformed_data.csv` so the output is not read back as an input file.
2. **Transform** — converts heights from inches to meters and weights from pounds to kilograms, rounding both values to two decimal places.
3. **Load** — writes the combined results to `transformed_data.csv`.
4. **Logging** — records the start and end of each ETL stage, with timestamps, in `log_file.txt`.

## Project structure

```text
.
├── etl_code.py             # ETL pipeline script
├── source1.csv             # Sample CSV input
├── source1.json            # Sample JSON Lines input
├── source1.xml             # Sample XML input
├── source2.*               # Additional source data
├── source3.*               # Additional source data
├── transformed_data.csv    # Transformed output
└── log_file.txt            # ETL process log
```

## Setup

Make sure Python 3 is installed, then install the dependency:

```bash
python -m pip install pandas
```

The other modules used by the script (`glob`, `datetime`, and `xml.etree.ElementTree`) are part of Python's standard library.

## Run the pipeline

Run the command from the project folder so the script can find the source files:

```bash
python etl_code.py
```

The script prints the transformed data in the terminal, updates `transformed_data.csv`, and appends entries to `log_file.txt`.

## Input data formats

- CSV files must contain the columns `name`, `height`, and `weight`.
- JSON is read as **JSON Lines** (one JSON object per line) with the same fields.
- XML files are expected to contain `<person>` elements, each with `<name>`, `<height>`, and `<weight>` elements.
- Source `height` values are in inches and `weight` values are in pounds.

## Technologies

- Python
- pandas
- CSV, JSON Lines, and XML

This project is a basic exercise in extracting data from different file formats, transforming units, and loading the results into an output file.
