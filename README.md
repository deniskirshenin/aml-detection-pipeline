
# AML Detection Pipeline

An analytical pipeline for exploring Ethereum ERC-20 transfer activity, profiling wallet behavior, and investigating token contracts that may require further review.

The project combines blockchain data ingestion, contract enrichment, SQL transformations, data quality tests, and an interactive Streamlit dashboard.

It explores two complementary dimensions of blockchain analysis:

- **Wallet behavior** — transfer activity, address relationships, transaction frequency, and activity concentration.
- **Token and contract identity** — token metadata, official-token reference matching, contract source-code availability, and deployment information.

The goal is to provide an analytical foundation for investigating potentially suspicious patterns, not to automatically classify addresses or tokens as fraudulent.

## Project Overview

Blockchain transaction analysis requires more than tracking where funds move.

It is also important to understand which asset is being transferred. An ERC-20 token can use a familiar name or symbol without being the official asset, creating opportunities for token impersonation.

This project combines wallet activity analysis with token contract enrichment to provide additional context for investigating Ethereum transfers.

## Dataset

The current analytical dataset contains:

- **1,000,000 ERC-20 transfer events**
- **341,429 unique transaction hashes**
- **481,456 unique wallet addresses**
- **4,430 unique token contracts**
- Ethereum Mainnet

A single blockchain transaction may generate multiple ERC-20 transfer events. Therefore, transfer event counts and unique transaction counts are treated as separate metrics.

The current dataset represents a limited time window and is intended for analytical exploration rather than long-term behavioral monitoring.

## Architecture

The project follows a layered ELT architecture:

```text
                  Alchemy API
                       |
                       v
              ERC-20 Transfer Data
                       |
                       v
                DuckDB Storage
                       |
          +------------+------------+
          |            |            |
          v            v            v
      Token         Contract     Contract
     Metadata       Source        Creator
          |            |            |
          +------------+------------+
                       |
                       v
                      RAW
                       |
                       v
                   STAGING
                       |
                       v
                 INTERMEDIATE
                       |
                       v
                    MARTS
                       |
              +--------+--------+
              |                 |
              v                 v
           dbt Docs          Streamlit
                              Dashboard
```

### Data Layers

| Layer | Purpose |
|---|---|
| Raw | Store data retrieved from external APIs |
| Staging | Clean, standardize, and cast source data |
| Intermediate | Combine datasets and derive analytical features |
| Marts | Provide analytical models for wallet and token investigation |

### Analytical Data Models

The dbt project contains the following core models:

| Model | Description |
|---|---|
| `fct_transfers` | ERC-20 transfer events |
| `dim_addresses` | Wallet address dimension |
| `dim_tokens` | Token contract dimension and metadata |
| `mart_address_risk` | Wallet activity profiles and behavioral indicators |
| `mart_token_risk` | Token contract profiles and authenticity-related attributes |

Intermediate models prepare transfer-level, address-level, temporal, and contract-enrichment features.

The dimensional model separates transfer events from address and token attributes.

## Data Sources

### Alchemy API

Used to retrieve Ethereum blockchain data and token metadata.

Current ingestion scope:

- Ethereum Mainnet
- ERC-20 transfer events
- Approximately 1 million transfer records
- Unique token contract addresses for enrichment

Collected fields include:

- Transaction hash
- Block number and timestamp
- Sender and recipient addresses
- Token contract address
- Token symbol and value
- Raw token value
- Token decimals

### Etherscan API

Used to enrich token contracts with information about their source code and deployment.

Enrichment includes:

| Endpoint | Information |
|---|---|
| `getsourcecode` | Source code availability, ABI, compiler and proxy metadata |
| `getcontractcreation` | Contract creator and creation transaction hash |

### Token Metadata

Alchemy's `alchemy_getTokenMetadata` endpoint provides:

- Token name
- Token symbol
- Decimals
- Logo URL

### Official Token Reference

Token contracts are compared against an official-token reference to distinguish matched contracts from contracts that were not found in the reference.

The current dataset contains:

- 3 contracts matched to official token references
- 4,427 unmatched contracts

An unmatched status does not establish that a contract is fraudulent.

## Analytical Scope

### 1. Wallet Behavior Analysis

Wallet profiles are built from incoming and outgoing ERC-20 transfer events.

Current analytical features include:

- Total transfer events involving an address
- Unique counterparties
- First and last observed activity
- Active days
- Maximum and average daily activity
- Average and minimum time between transfer events
- High-activity indicator
- Concentrated-activity indicator

The current behavioral indicators are heuristic:

- **High activity** — addresses with at least 100 transfer events.
- **Concentrated activity** — addresses with at least 20 transfer events and no more than 3 unique counterparties.

These indicators are intended to prioritize further investigation. They are not proof of suspicious or illegal behavior.

### 2. Token and Contract Analysis

Token profiles combine metadata, contract enrichment, and transfer activity.

Current attributes include:

- Token name and symbol
- Contract address
- Official-token reference matching status
- Source-code availability
- Contract creator
- Transfer event count
- Unique senders and receivers
- First and last observed transfer timestamps

Source-code availability indicates whether contract source code was verified on Etherscan. It does not establish that the contract is secure or trustworthy.

An unmatched contract may be legitimate, newly deployed, or simply absent from the reference dataset.

### 3. Transfer Investigation

The Transfer Explorer provides event-level access to ERC-20 transfers.

Available filters include:

- Transaction hash
- Wallet address
- Sender or receiver direction
- Token name, symbol, or contract address
- Date range
- Minimum and maximum token value

Individual transfer events can be selected to inspect transaction details, addresses, token contracts, block information, and timestamps.

Transfer values are denominated in native token units, not USD. Values across different tokens are therefore not directly comparable.

## Dashboard

The Streamlit dashboard contains four analytical pages:

| Page | Purpose |
|---|---|
| Overview | Dataset summary, token reference matching, and wallet activity indicators |
| Token Analysis | Token search, contract profiles, metadata, and recent transfer events |
| Address Analysis | Wallet profiles, activity indicators, counterparties, and transfer history |
| Transfer Explorer | Filtering and inspection of individual ERC-20 transfer events |

The dashboard uses DuckDB as its local analytical data source.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | API ingestion and data processing |
| SQL | Data transformations and analytical queries |
| DuckDB | Local analytical database |
| dbt | Data modeling, testing, and documentation |
| Alchemy API | Ethereum blockchain data |
| Etherscan API | Smart contract enrichment |
| Streamlit | Interactive analytical dashboard |
| FastAPI | API prototype |
| Git | Version control |

## Project Status

### Implemented

- [x] Ethereum ERC-20 transfer ingestion
- [x] Raw transfer storage in DuckDB
- [x] Token metadata enrichment
- [x] Contract source-code enrichment
- [x] Contract creator enrichment
- [x] dbt staging models
- [x] dbt intermediate models
- [x] dbt analytical marts
- [x] dbt data quality tests
- [x] dbt documentation
- [x] Wallet activity profiling
- [x] Token contract profiling
- [x] Streamlit dashboard with four analytical pages

### Not Implemented

- [ ] External risk-label integration
- [ ] Fully functional FastAPI integration with the dashboard
- [ ] Reliable token impersonation detection against a broader official-token reference
- [ ] Long-term temporal behavioral analysis
- [ ] USD-denominated transfer valuation

## Limitations

This is an experimental portfolio project, not a production AML compliance system.

- The dataset covers a limited time window and does not support reliable long-term behavioral conclusions.
- High activity and concentrated activity are heuristic indicators, not proof of illicit behavior.
- An unmatched token contract is not necessarily malicious.
- Source-code verification does not establish contract security.
- Contract creator activity alone does not establish suspicious behavior.
- Transfer values are stored in token-native units and are not normalized to USD.
- External risk labels have not been integrated.
- Token impersonation detection requires a more comprehensive official-token reference and additional validation.

## Running Locally

### Requirements

- Python 3.11+
- An Alchemy API key
- An Etherscan API key

### Setup

Clone the repository:

```bash
git clone https://github.com/deniskirshenin/aml-detection-pipeline.git
cd aml-detection-pipeline
```

Create and activate a virtual environment:

```bash
python -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
ALCHEMY_API_KEY=your_alchemy_api_key
ETHERSCAN_API_KEY=your_etherscan_api_key
```

### Data Ingestion and Enrichment

Run the scripts from the repository root in the following order:

```bash
python scripts/ingest_api.py
python scripts/enrich_contract_metadata.py
python scripts/enrich_contracts_source_code.py
python scripts/enrich_contract_creator.py
```

These scripts collect ERC-20 transfer events and enrich the corresponding token contracts using Alchemy and Etherscan APIs.

**Note:** The ingestion and enrichment scripts recreate their respective raw tables. Running them again will replace the previously collected data.

### Data Transformation

Build the dbt models from the `aml_dbt` directory:

```bash
cd aml_dbt
dbt build --profiles-dir .
```

### Launch the Dashboard

Return to the repository root:

```bash
cd ..
streamlit run app.py
```

The dashboard uses the locally populated DuckDB database.

**Important:** Never commit API keys, `.env` files, virtual environments, or local database files containing collected data.

## Disclaimer

This project is developed for educational, analytical, and portfolio purposes. It does not provide financial, investment, or compliance advice and does not make definitive determinations of criminal activity.
