# TradeSense AI 📈
### Five-Factor Intelligent Stock Trading Decision System

TradeSense AI is an intelligent stock market analysis and trading decision platform that evaluates five market factors to generate explainable **BUY, SELL, or STAY OUT** signals. It combines technical indicators, market sentiment conditions, risk management and historical backtesting to support data-driven trading decisions.

Developed for **Dumroo Hackathon 2026 – Problem 1: Finance**.

---

##  Project Overview

TradeSense AI analyzes historical stock market data using a weighted five-factor decision engine. Instead of relying on a single indicator, it combines multiple market signals to evaluate trading opportunities and explain the reasoning behind every decision.

The system also provides historical backtesting to evaluate strategy performance, including returns, win rate and maximum drawdown.

##  Key Features

- **Five-Factor Analysis:** Evaluates EMA trends, RSI momentum, MACD, trading volume and overall market conditions.
- **Intelligent Decision Engine:** Generates BUY, SELL and STAY OUT signals using weighted factor scores.
- **Explainable Decisions:** Provides factor-wise reasoning behind every trading recommendation.
- **Historical Market Data:** Analyzes historical stock prices for strategy evaluation.
- **Risk Management:** Includes stop-loss, profit targets, position sizing and loss limits.
- **Backtesting:** Simulates historical trading strategies with transaction costs.
- **Performance Analytics:** Evaluates total returns, win rate, maximum drawdown and trading performance.
- **Interactive Dashboard:** Presents stock analysis, trading signals and performance insights.

## 🧠 Five-Factor Trading Model

| Factor | Purpose |
|---|---|
| EMA 20 & EMA 50 | Identifies market trends |
| RSI | Measures buying and selling momentum |
| MACD | Confirms momentum direction |
| Volume Analysis | Evaluates trading activity |
| Market Mood | Considers broader market conditions |

Each factor contributes to an overall weighted score, which is used by the decision engine to generate trading signals.

##  Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python, JavaScript |
| Backend | Django, Django REST Framework |
| Frontend | HTML, CSS, JavaScript |
| Database | MySQL |
| Data Processing | Pandas, NumPy |
| Market Data | Yahoo Finance / yfinance |
| Visualization | Plotly |
| API Testing | Postman |
| Version Control | Git, GitHub |

##  System Architecture

1. **Market Data Collection:** Retrieves historical stock market information.
2. **Data Processing:** Cleans and prepares data for analysis.
3. **Factor Calculation:** Computes the five selected trading factors.
4. **Decision Engine:** Combines factor scores to generate trading signals.
5. **Risk Management:** Determines position sizing, stop-loss and profit targets.
6. **Backtesting Engine:** Simulates trades on historical data and evaluates performance.
7. **Dashboard:** Displays analysis, recommendations and performance metrics.

##  Performance Evaluation

The backtesting module evaluates the strategy using:

- Total and periodic returns
- Win rate
- Maximum drawdown
- Profit factor
- Number of executed trades
- Transaction costs
- Comparison against a buy-and-hold benchmark

The strategy is evaluated using historical data with separate development, validation and unseen testing periods to reduce overfitting and prevent look-ahead bias.

##  Installation and Setup

### Prerequisites
- Python 3.10+
- MySQL
- Git
- VS Code

### 1. Clone the repository

```bash
git clone https://github.com/yuvashree5806-hub/TradeSense-AI.git
cd TradeSense-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

```bash
# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file and configure your database credentials and Django settings according to your local environment.

### 5. Run database migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Start the development server

```bash
python manage.py runserver
```

Open:

`http://127.0.0.1:8000/`

Follow the frontend setup instructions if it is served separately.

##  Risk Management

TradeSense AI incorporates risk-control mechanisms to limit potential losses and manage trading exposure. Position sizing, stop-loss levels, profit targets and maximum loss limits are considered when evaluating trading opportunities.

## Disclaimer

TradeSense AI is an educational and research-oriented project developed for historical market analysis and simulated trading. It does not execute real-money trades and does not guarantee future market performance. Historical results do not guarantee future returns.

---

*Turning market data into explainable trading decisions.*
