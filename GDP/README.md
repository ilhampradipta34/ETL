# Countries by GDP ETL

This project extracts IMF GDP estimates from the third table on the archived Wikipedia page, keeps linked country and territory rows with an IMF estimate, converts USD millions to USD billions, and rounds values to two decimal places.

## Install dependencies

```bash
python -m pip install pandas numpy requests beautifulsoup4
```

## Run

```bash
python etl_project_gdp.py
```

The script writes `Countries_by_GDP.csv` and `Countries_by_GDP.json`, replaces the `Countries_by_GDP` table in `World_Economies.db`, prints rows with GDP above USD 100 billion, and appends progress messages to `etl_project_log.txt`.
