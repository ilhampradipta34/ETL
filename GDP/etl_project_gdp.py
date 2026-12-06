"""ETL pipeline for IMF country GDP data."""

from datetime import datetime
import json
import logging
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
import requests
from bs4 import BeautifulSoup


BASE_DIR = Path(__file__).resolve().parent
url = (
    "https://web.archive.org/web/20230902185326/"
    "https://en.wikipedia.org/wiki/List_of_countries_by_GDP_%28nominal%29"
)
table_attribs = ["Country", "GDP_USD_millions"]
db_name = str(BASE_DIR / "World_Economies.db")
table_name = "Countries_by_GDP"
csv_path = str(BASE_DIR / "Countries_by_GDP.csv")
json_path = BASE_DIR / "Countries_by_GDP.json"
log_path = BASE_DIR / "etl_project_log.txt"


def extract(url, table_attribs):
    """Extract IMF country GDP estimates from the third page table."""
    log_progress("Extract phase started")
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    data = BeautifulSoup(response.text, "html.parser")
    df = pd.DataFrame(columns=table_attribs)
    tables = data.find_all("tbody")
    if len(tables) <= 2:
        raise ValueError(f"Expected at least 3 table bodies, found {len(tables)}")

    rows = tables[2].find_all("tr")
    for row in rows:
        columns = row.find_all("td")
        if len(columns) >= 3:
            country_link = columns[0].find("a")
            gdp_text = columns[2].get_text(" ", strip=True)
            if country_link is not None and "—" not in gdp_text:
                country = country_link.get_text(" ", strip=True)
                # Remove reference markers that may follow a country name.
                country = country.split("[")[0].strip()
                gdp = columns[2].get_text(strip=True)
                row_df = pd.DataFrame(
                    {"Country": [country], "GDP_USD_millions": [gdp]}
                )
                df = pd.concat([df, row_df], ignore_index=True)

    log_progress(f"Extract phase ended; extracted {len(df)} rows")
    return df


def transform(df):
    """Convert IMF GDP values from USD millions to USD billions."""
    log_progress("Transform phase started")
    gdp_list = df["GDP_USD_millions"].tolist()
    gdp_list = [float("".join(str(value).split(","))) for value in gdp_list]
    gdp_list = [np.round(value / 1000, 2) for value in gdp_list]
    df = df.copy()
    df["GDP_USD_millions"] = gdp_list
    df = df.rename(columns={"GDP_USD_millions": "GDP_USD_billions"})
    log_progress("Transform phase ended")
    return df


def load_to_csv(df, csv_path):
    """Save the transformed dataframe as a CSV file."""
    log_progress("CSV load phase started")
    df.to_csv(csv_path, index=False)
    log_progress(f"CSV load phase ended; saved {csv_path}")


def load_to_db(df, sql_connection, table_name):
    """Replace the target SQL table with the transformed dataframe."""
    log_progress("Database load phase started")
    df.to_sql(table_name, sql_connection, if_exists="replace", index=False)
    log_progress(f"Database load phase ended; saved table {table_name}")


def run_query(query_statement, sql_connection):
    """Run and print a SQL query result."""
    log_progress("Database query started")
    query_output = pd.read_sql(query_statement, sql_connection)
    print(query_output.to_string(index=False))
    log_progress(f"Database query ended; returned {len(query_output)} rows")
    return query_output


def log_progress(message):
    """Append a timestamped progress entry to the project log."""
    timestamp_format = "%Y-%h-%d-%H:%M:%S"
    timestamp = datetime.now().strftime(timestamp_format)
    with log_path.open("a", encoding="utf-8") as log_file:
        log_file.write(timestamp + " : " + message + "\n")


def main():
    logging.basicConfig(level=logging.INFO)
    log_progress("ETL job started")
    try:
        extracted_data = extract(url, table_attribs)
        transformed_data = transform(extracted_data)
        load_to_csv(transformed_data, csv_path)

        # Retain the JSON deliverable from the initial project requirements.
        transformed_data.to_json(json_path, orient="records", indent=2)
        log_progress(f"JSON output saved to {json_path}")

        with sqlite3.connect(db_name) as connection:
            load_to_db(transformed_data, connection, table_name)
            query_statement = (
                f'SELECT "Country", "GDP_USD_billions" FROM "{table_name}" '
                'WHERE "GDP_USD_billions" > 100 ORDER BY "GDP_USD_billions" DESC'
            )
            run_query(query_statement, connection)
        log_progress("ETL job completed successfully")
    except Exception as error:
        log_progress(f"ETL job failed: {error}")
        raise


if __name__ == "__main__":
    main()
