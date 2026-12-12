# TrueDeal — Genuine Discount Detection

TrueDeal is an experimental Python project that explores whether advertised laptop discounts are supported by meaningful price evidence.

The project uses product listing data obtained through the Roketfy Trendyol Search API and investigates price history, product specifications, seller comparisons, and potential price anomalies.

> **Project status: Incomplete — development paused.**
>
> This repository is retained as a record of the project's development and technical experiments. It is not a finished application and should not be considered production-ready.

## Project goals

The original goal was to go beyond the discount percentage displayed on a product listing and examine the available evidence before making a judgement.

The project explores:
- Advertised price reductions and the limitations of comparing current and original prices.
- Repeated price observations for individual listings and sellers.
- Laptop specification extraction and reference-based verification.
- Price comparisons between listings with comparable specifications.
- Exploratory detection of unusual price observations.

## Implemented areas

### Data collection and processing
- Retrieves product listings through the Roketfy Trendyol Search API.
- Supports configurable search terms, page numbers, page sizes, and sorting.
- Saves raw API responses as timestamped JSON files.
- Converts API responses into structured product data.

### Price analysis and history
- Calculates advertised discount amounts and percentages when the required price fields are available.
- Creates price snapshots and stores repeated observations.
- Groups observations by source, listing, and merchant.
- Checks duplicate snapshot keys and rejects conflicting prices.
- Calculates historical price changes and summary statistics.

### Product specification analysis
The project includes extraction and verification workflows for:
- Processor model
- RAM capacity
- SSD capacity
- Screen size
- Selected product model codes and product families

Extracted product-title information is not automatically treated as verified hardware information. Reference-based verification statuses are used to communicate evidence quality.

### Seller comparison
- Groups potentially comparable laptop listings.
- Compares prices across sellers.
- Uses specification-verification results to distinguish verified comparisons from partial comparisons.

### Exploratory anomaly detection
Includes experimental implementations of:
- Interquartile Range (IQR)
- Z-score

These methods are exploratory and have not been validated sufficiently for reliable real-world discount decisions.

## Repository layout

```text
TrueDeal/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
│   └── API_PAGINATION_INVESTIGATION.md
├── src/
│   ├── data_collector.py
│   ├── data_pipeline.py
│   ├── process_api_response.py
│   ├── price_analysis.py
│   ├── price_history.py
│   ├── price_snapshot.py
│   ├── product_spec_analysis.py
│   ├── anomaly_detection.py
│   └── ...
└── tests/
    └── ...
```

The layout above highlights the main areas; it is not an exhaustive file listing.

## Technology

- Python
- Pandas
- NumPy
- Matplotlib
- Requests
- python-dotenv
- Pytest

## Setup

Python 3.10 or later is recommended.

Clone the repository:

```bash
git clone https://github.com/berre6/TrueDeal.git
cd TrueDeal
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Install the dependencies:

```bash
pip install pandas numpy matplotlib requests python-dotenv pytest
```

For API-based data collection, create a local `.env` file in the project root:

```env
ROKETFY_API_TOKEN=your_api_token
```

Do not commit API tokens or other secrets to the repository.

## Running analysis scripts

The repository contains separate scripts for different analysis stages. For example:

```bash
python -m src.run_discount_analysis
python -m src.run_price_history
python -m src.run_historical_price_analysis
python -m src.run_seller_price_comparison
```

These scripts expect their corresponding input files to be available under `data/processed/`. Data collection and processing functionality is also available through `src.data_pipeline`.

Run the test suite with:

```bash
python -m pytest
```

## Known limitations and unfinished work

- **Historical evidence is limited by collection frequency.** A single collection cannot establish a meaningful historical price trend; repeated observations over time are required.
- **API pagination behavior was not fully resolved.** An investigation documented a response in which a request with `pageSize=3` returned 36 products. The observation and follow-up questions are recorded in [the pagination investigation](docs/API_PAGINATION_INVESTIGATION.md).
- **Specification extraction and verification are not comprehensive.** Coverage varies by manufacturer, model, and available reference information.
- **The analysis modules are not fully integrated.** Some scripts and diagnostics remain independent experimental workflows rather than one complete end-to-end application.
- **Anomaly detection is exploratory.** The implemented statistical methods have not been validated against a representative real-world dataset.
- **There is no production-ready user interface, automated collection schedule, or deployment setup.**
- **An advertised price reduction is not proof of a genuine discount.** The available data may be incomplete, and conclusions require sufficient independent evidence.

## Project status

Development has been paused before the project reached its original goal of a reliable, integrated genuine-discount detection system.

TrueDeal remains as a learning and experimentation repository covering API integration, data processing, data quality, price history, specification verification, and evidence-based analysis. Its outputs should be interpreted as experimental, not definitive.

---

**Developer:** Berre Yılmaz  
**GitHub:** [berre6](https://github.com/berre6)  
**Repository:** [berre6/TrueDeal](https://github.com/berre6/TrueDeal)
