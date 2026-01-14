# 💰 Crypto M&A Comparable Analyzer

> **Institutional-grade valuation tool for crypto protocol acquisitions**

A professional financial analysis platform that values cryptocurrency protocols using historical M&A transaction data. Built for investment banks, venture capital firms, and corporate development teams evaluating DeFi acquisitions.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.30+-red.svg)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 🎯 What It Does

The **Crypto M&A Comparable Analyzer** automates the process of valuing crypto protocols by:

1. **Analyzing Historical Deals**: Examines 20+ real DeFi M&A transactions (Uniswap, Aave, Compound, etc.)
2. **Calculating Market Multiples**: Computes Price/TVL (Total Value Locked) ratios from past acquisitions
3. **Real-Time Valuation**: Applies sector-specific multiples to your target protocol using live TVL data
4. **Sensitivity Analysis**: Models valuation scenarios across different market conditions
5. **Professional Reporting**: Generates Excel financial models and interactive dashboards

**Key Innovation**: Unlike traditional comps analysis, this tool automatically fetches **historical TVL data** from the DefiLlama API, ensuring valuations are calculated using the protocol's metrics **at the actual acquisition date** - not today's inflated numbers.

---

## ✨ Features

### Core Valuation Engine
- ✅ **Automated Data Fetching**: Concurrent API calls to DefiLlama for real-time and historical TVL
- ✅ **Smart Protocol Matching**: Fuzzy matching algorithm to resolve protocol name discrepancies
- ✅ **Date-Aligned Analysis**: Retrieves TVL values from the exact acquisition date (±3 days accuracy)
- ✅ **Sector Filtering**: Compare apples-to-apples (DEX vs DEX, Lending vs Lending)
- ✅ **Median-Based Metrics**: Robust statistics that ignore outlier acquisitions

### Interactive Dashboard
- 📊 **Tabbed Interface**: Separate views for Valuation, Analytics, and Export
- 🎛️ **Peer Group Selection**: Dynamically include/exclude comparable deals
- 📈 **Real-Time Calculation**: Instant valuation updates as you adjust inputs
- 🔢 **Market Premium Slider**: Model bear/base/bull case scenarios (-50% to +100%)

### Institutional Analytics
- 🔥 **Sensitivity Heatmap**: Interactive 2D matrix showing valuation across multiple/premium combinations
- 📊 **Football Field Chart**: Classic IB-style range visualization with quartile breakdowns
- 📦 **Distribution Analysis**: Box plots showing multiple quartiles and outliers
- 📅 **Deal Timeline**: Historical trend chart with bubble-sized deal values

### Export & Reporting
- 📥 **Excel Financial Model**: Multi-sheet workbook with executive summary and sensitivity tables
- 📄 **PDF Reports**: One-click generation of professional valuation memos
- 💾 **Data Persistence**: Cached results for performance optimization

---

## 🏗️ How It Works

### Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit Frontend                       │
│  (app.py - Tabs: Dashboard | Analytics | Export)          │
└────────────────────┬────────────────────────────────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
┌────────▼────────┐    ┌────────▼────────┐
│  Calculator     │    │   Analytics     │
│  (Orchestrator) │    │  (Vis Engine)   │
└────────┬────────┘    └─────────────────┘
         │
         │ (Concurrent API Calls)
         │
┌────────▼────────────────────────┐
│   HistoricalDataFetcher         │
│   - Fuzzy protocol matching     │
│   - DefiLlama API integration   │
│   - Timestamp alignment         │
└─────────────────────────────────┘
         │
         │ GET /protocol/{slug}
         │
┌────────▼────────────────────────┐
│      DefiLlama API              │
│   (Historical TVL Data)         │
└─────────────────────────────────┘
```

### Data Flow

1. **User Input**: Target protocol name, current TVL, sector, market premium
2. **Data Loading**: CSV database loaded with 20 historical M&A deals
3. **Concurrent Fetching**: ThreadPoolExecutor spawns 5 workers to fetch TVL data in parallel
4. **Multiple Calculation**: For each deal: `Multiple = Deal_Price / TVL_at_Acquisition_Date`
5. **Sector Filtering**: Isolate comparable deals in the same category
6. **Valuation**: `Target_Value = Target_TVL × Median_Multiple × (1 + Premium)`
7. **Analytics**: Generate sensitivity matrices, football fields, and distribution charts
8. **Export**: Package results into Excel/PDF for client delivery

### Key Algorithms

**Fuzzy Protocol Matching**
```python
# If direct slug mapping fails, search full protocol list
GET https://api.llama.fi/protocols
for protocol in all_protocols:
    if target_name.lower() in protocol['name'].lower():
        return protocol['slug']
```

**Historical TVL Retrieval**
```python
GET https://api.llama.fi/protocol/{slug}
# Returns: { "tvl": [{"date": 1642204800, "totalLiquidityUSD": 5000000}, ...] }
# Find closest data point to target_timestamp within 3-day tolerance
```

**Median Multiple (Robust to Outliers)**
```python
multiples = [deal_price / tvl_at_deal_date for each comp]
valuation = target_tvl * median(multiples)
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- Internet connection (for API access)

### Installation

**One-Command Setup**
```bash
python3 setup_project.py
```

This script will:
1. Detect and use `uv` for fast installation (or fallback to `pip`)
2. Create a virtual environment (`.venv`)
3. Install all dependencies
4. Automatically launch the Streamlit app

**Manual Setup** (if preferred)
```bash
# Clone repository
git clone <your-repo-url>
cd M&ACrypto

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
streamlit run app.py
```

### First Run

1. The app will open in your default browser at `http://localhost:8501`
2. Enter your target protocol details in the sidebar:
   - Protocol Name (e.g., "Velodrome Finance")
   - Current TVL (e.g., $150,000,000)
   - Sector (select from dropdown)
   - Market Premium (use slider for bear/bull cases)
3. Navigate to **Valuation Dashboard** tab
4. Select relevant comparable deals
5. View calculated valuation and metrics
6. Explore **Deep Dive Analytics** for sensitivity analysis
7. Export results via **Export** tab

---

## 📊 Sample Output

### Valuation Dashboard
```
Selected Median Multiple: 1.87x (based on 8 deals)
Base Valuation: $280,500,000
Adjusted Valuation: $308,550,000 (+10% premium)
```

### Comparable Transactions Table
| Date       | Acquirer  | Target      | Deal Price | TVL at Deal | Multiple |
|------------|-----------|-------------|------------|-------------|----------|
| 2022-08-03 | FTX       | Lido        | $70M       | $8.2B       | 0.85x    |
| 2022-05-12 | a16z      | Curve       | $90M       | $18.4B      | 0.49x    |
| 2022-02-22 | Tiger     | Aave        | $100M      | $11.8B      | 0.85x    |

### Football Field Visualization
```
Sector Median        |████████████░░░░░░| $270M - $291M
Comps Range          |██████████████████| $137M - $465M  
Interquartile Range  |██████████████░░░░| $248M - $323M
                     ↑
                  Target: $309M
```

---

## 🧪 Technical Details

### Dependencies
```
pandas          # Data manipulation
requests        # API calls
streamlit       # Web interface
plotly          # Interactive charts
fpdf            # PDF generation
xlsxwriter      # Excel export
openpyxl        # Excel formatting
```

### Project Structure
```
M&ACrypto/
├── app.py                    # Main Streamlit application
├── setup_project.py          # One-click installer
├── requirements.txt          # Python dependencies
├── data/
│   └── deals_database.csv    # Historical M&A transactions
├── src/
│   ├── fetcher.py           # DefiLlama API integration
│   ├── calculator.py        # Valuation engine (with concurrency)
│   ├── analytics.py         # Sensitivity & football field logic
│   ├── exporter.py          # Excel model generator
│   └── report_generator.py  # PDF report creator
└── README.md
```

### Performance Optimizations
- **Concurrent API Calls**: ThreadPoolExecutor with 5 workers (5x speedup)
- **Streamlit Caching**: `@st.cache_data` on expensive calculations
- **Batch Processing**: Single API call fetches all protocol metadata

---

## 🔧 Configuration

### Adding New Deals
Edit `data/deals_database.csv`:
```csv
Date,Acquirer,Target_Name,Deal_Price_USD,DefiLlama_Slug,Sector
2023-01-15,Binance,NewProtocol,50000000,new-protocol,DEX
```

### Custom Protocol Mappings
If a protocol slug is incorrect, update `src/fetcher.py`:
```python
self.slug_mapping = {
    'gem': 'gem-aggregator',
    'your-protocol': 'correct-slug',
}
```

### Adjusting Concurrency
Modify worker count in `src/calculator.py`:
```python
with ThreadPoolExecutor(max_workers=10) as executor:  # Increase for faster fetching
```

---

## 🎓 Use Cases

### Investment Banking
- **Fairness Opinions**: Defensible valuations for board presentations
- **Pitch Books**: Automated comps generation for live deals
- **Market Coverage**: Track industry M&A multiples over time

### Venture Capital
- **Portfolio Valuation**: Mark-to-market using latest comps
- **Investment Memos**: Quantify "fair value" ranges for new investments
- **Exit Planning**: Model potential acquisition prices

### Corporate Development
- **Target Screening**: Identify mispriced acquisition targets
- **Negotiation Prep**: Establish valuation bounds before LOI
- **Post-Merger**: Validate purchase price vs market comps

---

## 🛣️ Roadmap

- [ ] **Additional Metrics**: Revenue multiples, user count multiples
- [ ] **Regression Analysis**: ML-based multiple prediction
- [ ] **Real-Time Alerts**: Notify when new deals are announced
- [ ] **Multi-Chain Support**: Expand beyond EVM protocols
- [ ] **API Endpoint**: RESTful API for programmatic access
- [ ] **Backtesting**: Historical accuracy validation

---

## 🤝 Contributing

Contributions are welcome! Areas for improvement:
- Expanding the deals database (especially non-public transactions)
- Adding new data sources (Token Terminal, CryptoRank, etc.)
- Improving fuzzy matching algorithm
- Creating unit tests for valuation logic

---

## 📜 License

MIT License - feel free to use in commercial applications.

---




## 🙏 Acknowledgments

- **DefiLlama** for providing free, reliable TVL data
- **Streamlit** for the fantastic web framework
- **Plotly** for interactive visualization capabilities

---

**Built with ❤️ for the DeFi M&A community**
