# Web Scraping and Data Engineering Pipelines

A full working Python project that builds robust data pipelines using APIs, BeautifulSoup, Selenium, Pandas, and NumPy for large scale extraction, normalization, and validation.

## Features
- Extract from an API, static HTML (BeautifulSoup), and dynamic HTML (Selenium)
- Normalize and clean into a consistent schema
- Validate data quality with clear checks and a JSON report
- Persist raw and processed datasets
- Config driven pipeline behavior

## Tech Stack
- Python 3.10+
- requests, beautifulsoup4, selenium, pandas, numpy

## Project Structure
- config/ - pipeline and logging settings
- data/raw/ - raw extractor outputs
- data/processed/ - normalized outputs
- data/sample_site/ - local HTML pages for scraping demos
- src/web_pipeline/ - pipeline code
- tests/ - placeholder for tests

## Setup
```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
pip install -e .
```

## Run the Pipeline
```bash
python -m web_pipeline.cli --config config/pipeline.yaml
```

Outputs are written to `data/raw/` and `data/processed/`.

## Selenium Notes
The Selenium extractor uses `webdriver-manager` by default to download a driver. If you prefer a local driver, set:

```bash
set WEBDRIVER_PATH=C:\path\to\chromedriver.exe
```

You can also disable the Selenium source in `config/pipeline.yaml`.

## Configuration
Edit `config/pipeline.yaml` to control sources, limits, output formats, and validation rules.

## Example Outputs
- `data/raw/api_<timestamp>.json`
- `data/raw/bs4_<timestamp>.json`
- `data/raw/selenium_<timestamp>.json`
- `data/processed/normalized_<timestamp>.csv`
- `data/processed/validation_<timestamp>.json`
