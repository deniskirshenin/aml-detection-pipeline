# AML Detection Pipeline

An analytical pipeline for exploring suspicious activity in Ethereum ERC-20 transfers, identifying potentially risky token contracts, and investigating patterns that may indicate crypto-related fraud.

The project combines blockchain data ingestion, contract enrichment, SQL transformations, and analytical reporting to explore how transaction behavior and token identity can provide additional context for AML investigations.

## Project Overview

Traditional transaction analysis focuses on **where funds move, how much is transferred, and which addresses are involved**.

However, blockchain activity raises another important question:

**What asset is actually being transferred?**

An ERC-20 token can use a familiar name or symbol, such as `USDT`, without being the official asset. This creates opportunities for token impersonation and other forms of crypto-related fraud.

This project explores two complementary analytical dimensions:

- **Transaction analysis** — investigating transfer activity, address relationships, and transaction patterns.
- **Token and contract analysis** — examining contract identity, metadata, source-code verification, and deployment information.

The goal is to build a data pipeline that helps surface potentially suspicious activity and provides context for further investigation.

## Architecture

The pipeline follows a layered data architecture:

```text
                Alchemy API
                     |
                     v
             Raw ERC-20 Transfers
                     |
                     v
               DuckDB Storage
                     |
          +----------+----------+
          |          |          |
          v          v          v
      Contract    Contract    Token
       Source      Creator   Metadata
          |          |          |
          +----------+----------+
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
             +-------+-------+
             |               |
             v               v
          FastAPI         Streamlit
```

### Data Layers

| Layer | Purpose |
|---|---|
| Raw | Store data retrieved from external APIs in its original structure |
| Staging | Clean, standardize, and validate source data |
| Intermediate | Combine datasets and derive analytical features |
| Marts | Prepare analytical datasets for reporting and investigation |

The analytical data model will be developed in dbt, with DuckDB serving as the local analytical database.

## Data Sources

### Alchemy — Ethereum API

Used to retrieve ERC-20 transfer data and token metadata.

Current ingestion scope:
- Ethereum Mainnet
- ERC-20 transfers
- Up to approximately 1 million transfer records
- Unique token contract addresses for enrichment

Data fields include:
- Transaction hash
- Block number and timestamp
- Sender and recipient addresses
- Token contract address
- Token symbol and value
- Raw token value
- Token decimals

### Etherscan API

Used to enrich token contracts with additional information.

Planned and implemented enrichment endpoints include:

| Endpoint | Information |
|---|---|
| `getsourcecode` | Contract source code, ABI, compiler information, proxy details, verification status |
| `getcontractcreation` | Contract creator and creation transaction hash |

### Additional Contract Metadata

Alchemy's `alchemy_getTokenMetadata` endpoint provides:
- Token name
- Token symbol
- Decimals
- Logo URL

External risk labels may also be incorporated to compare the project's analytical findings against known flagged addresses.

## Analytical Scope

The project explores several potential risk indicators.

### 1. Token Authenticity

- Compare token contract addresses against official token contracts.
- Identify tokens using names or symbols associated with well-known assets.
- Examine metadata inconsistencies and suspicious naming patterns.
- Distinguish official tokens from unrelated contracts using similar names.

### 2. Smart Contract Analysis

- Check whether contract source code is verified.
- Identify proxy contracts and implementation addresses.
- Examine contract creators and deployment patterns.
- Explore relationships between contracts deployed by the same address.

### 3. Transaction Analysis

- Investigate transfer frequency and volume.
- Analyze relationships between sender and recipient addresses.
- Identify unusual transfer patterns.
- Explore activity across different token contracts.

These indicators are intended to support further investigation, not to automatically classify an address or contract as malicious.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | API ingestion and data processing |
| SQL | Data transformations and analytical queries |
| DuckDB | Local analytical database |
| dbt | Data modeling, testing, and documentation |
| Alchemy API | Ethereum blockchain data |
| Etherscan API | Smart contract information |
| FastAPI | Analytical API (planned) |
| Streamlit | Interactive dashboard (planned) |
| Git | Version control |

## Project Status

The project is being developed incrementally.

- [x] Ethereum ERC-20 transfer ingestion
- [x] Raw transfer storage in DuckDB
- [x] Contract source-code enrichment
- [x] Contract creator enrichment
- [x] Token metadata enrichment
- [ ] Staging models and data quality tests
- [ ] Intermediate analytical models
- [ ] Analytical marts
- [ ] External risk-label integration
- [ ] FastAPI endpoints
- [ ] Streamlit dashboard

## Limitations

This is an experimental portfolio project, not a production AML compliance system.

- An unverified smart contract is not necessarily malicious.
- A matching token name or symbol does not establish token authenticity.
- A contract creator deploying multiple contracts is not automatically suspicious.
- External risk labels may be incomplete, outdated, or based on different classification criteria.
- Heuristic indicators require additional context and should not be treated as definitive evidence of fraud or money laundering.

## Running Locally

### Requirements

- Python 3.10+
- An Alchemy API key
- An Etherscan API key

### Setup

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/aml-detection-pipeline.git
cd aml-detection-pipeline
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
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

Run the ingestion scripts from the project root.

**Important:** Never commit API keys, `.env` files, or local database files containing collected data.

## Disclaimer

This project is developed for educational, analytical, and portfolio purposes. It does not provide financial, investment, or compliance advice and does not make definitive determinations of criminal activity.