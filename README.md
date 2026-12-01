AML Detection Pipeline

A small analytics-engineering project for wallet-level AML (anti-money-laundering) screening on Ethereum transfer data. Raw transfers are pulled from the Alchemy API, modelled in dbt on top of DuckDB, scored with transparent rule-based heuristics, and explored in a Streamlit dashboard.

The goal is not a black-box classifier: every flag can be traced back to a specific rule and the data that triggered it.

<!-- TODO: add a dashboard screenshot here, e.g. ![Dashboard](docs/dashboard.png) -->
Architecture
scripts/
Alchemy API
raw_data.duckdb
stagingstg_transfers
intermediateint_address_transfers_unstackedint_address_summary
martsfct_transfersdim_addressesdim_addresses_enriched
Streamlit dashboardapp.py
Layer	Models	Purpose
Staging	stg_transfers	Cleaning, casting, type safety
Intermediate	int_address_transfers_unstacked, int_address_summary	Every transfer is split into symmetric IN / OUT rows (graph-friendly); per-address aggregates
Marts	fct_transfers, dim_addresses, dim_addresses_enriched	Transfer facts, wallet profiles, and wallets enriched with AML flags and risk score

dim_addresses is a wallet profile table (volumes, unique counterparties, transaction frequency, net flow) rather than a classic Kimball dimension, since it holds behavioural aggregates.

Risk scoring

Each wallet gets an aml_risk_score and an aml_risk_level (High, Medium, Low, None) in dim_addresses_enriched. The score is a sum of weighted rule flags, so any result can be explained.

Rule	Column	What it detects	Threshold	Weight
High velocity burst	is_high_velocity_burst	Many transfers in a short time window	TODO: window and count	TODO
Potential structuring (smurfing)	is_potential_structuring	Many small transfers that look split to avoid attention	TODO: amount band and count	TODO
High-frequency volume concentration	TODO: column name	TODO: description	TODO	TODO

Level mapping: TODO: score ranges for High / Medium / Low / None.

These are heuristic signals, not a verdict on any wallet. A flag means "worth a closer look", not "illicit".

Known limitations
Mixed assets are summed without conversion. ETH and token amounts are aggregated in their native units and not converted to USD, so volume-based metrics and thresholds are approximate. Planned fix: join daily prices and normalise by token decimals, or aggregate per asset.
Heuristic rules only; no labelled ground truth, so precision and recall are not measured.
Ethereum only; TODO: state the exact address/time range of the loaded data.
Local, single-user setup (embedded DuckDB, no orchestration).
Quickstart

Requires Python 3.10+.

bash
git clone https://github.com/deniskirshenin/aml-detection-pipeline.git
cd aml-detection-pipeline

python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt  # TODO: add requirements.txt (streamlit, duckdb, pandas, dbt-core, dbt-duckdb, ...)

1. Configure (only needed for ingestion):

bash
cp .env.example .env             # TODO: add .env.example
# set ALCHEMY_API_KEY=...        # TODO: confirm the variable name used in scripts/

2. Load raw data:

bash
python scripts/<ingestion_script>.py   # TODO: script name and arguments

3. Build the models and run tests:

bash
cd aml_dbt
dbt build --profiles-dir .

4. Launch the dashboard (run from aml_dbt/, because the database path is relative):

bash
streamlit run ../app.py

The database location can be overridden with the DUCKDB_DATABASE environment variable.

Tech stack

Python, SQL, dbt (dbt-duckdb), DuckDB, Streamlit, Alchemy API.

Roadmap
[ ] Normalise amounts to USD (price seed/source + token decimals)
[ ] Additional dbt tests (address format, non-negative amounts, duplicate transfers, source freshness)
[ ] Orchestration (Makefile, then scheduled runs)
[ ] Watchlist and alerting service (e.g. Telegram bot) on top of the scoring models
[ ] CI (dbt build on a small sample dataset)
Project structure
.
├── app.py                 # Streamlit dashboard
├── scripts/               # Data ingestion
└── aml_dbt/
    ├── data/              # Local DuckDB file (not committed)
    ├── models/
    │   ├── staging/
    │   ├── intermediate/
    │   └── marts/
    ├── profiles.yml
    └── dbt_project.yml