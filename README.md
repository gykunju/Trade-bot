# Autonomous Trading Bot

A fully autonomous, explainable AI-powered trading bot built in Python. This bot analyzes market conditions using multiple technical indicators, generates trading signals with detailed explanations, and manages risk automatically.

## Features

### Core Capabilities
- **Autonomous Trading**: Fully automated market analysis and trade execution
- **Explainable AI**: Every trading decision comes with detailed reasoning and evidence
- **Multi-Timeframe Analysis**: Analyzes multiple timeframes for confluence
- **Risk Management**: Professional risk management with position sizing and stop-loss automation
- **Real-time Monitoring**: Continuous market monitoring and position management
- **Backtesting**: Comprehensive backtesting system to validate strategies before live deployment
- **Performance Tracking**: Detailed performance metrics and reporting

### Technical Analysis
- **Trend Indicators**: EMA, SMA, MACD
- **Momentum Indicators**: RSI, Stochastic Oscillator
- **Volatility Indicators**: Bollinger Bands, ATR
- **Volume Analysis**: OBV, VWAP, Volume Surge Detection
- **Support/Resistance**: Automated level detection
- **Divergence Detection**: RSI divergence patterns

### Trading Strategies
1. **RSI Divergence Trading**: Identify potential reversals
2. **EMA Crossover**: Follow trends with moving average crossovers
3. **Bollinger Bands Mean Reversion**: Trade oversold/overbought conditions
4. **Support/Resistance Breakouts**: Trade confirmed breakouts
5. **Multi-Indicator Confluence**: Combine signals for higher probability trades

## Project Structure

```
Trade-bot/
├── trading_bot/
│   ├── core/
│   │   ├── data_collector.py          # Market data retrieval
│   │   ├── indicator_engine.py        # Technical indicator calculations
│   │   ├── strategy_analyzer.py       # Trading signal generation
│   │   ├── trade_decision_explainer.py # Explanation generation
│   │   ├── risk_manager.py            # Risk management
│   │   ├── trade_executor.py          # Order execution
│   │   └── performance_logger.py      # Performance tracking
│   ├── autonomous_trader.py           # Main bot orchestrator
│   └── backtester.py                  # Backtesting engine
├── config.yaml.example                # Configuration template
├── requirements.txt                   # Python dependencies
├── run_bot.py                        # Main entry point
├── run_backtest.py                   # Backtesting script
└── README.md                         # This file
```

## Installation

### Prerequisites
- Python 3.9 or higher
- pip package manager
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/yourusername/Trade-bot.git
cd Trade-bot
```

### Step 2: Create Virtual Environment (Recommended)

```bash
python -m venv venv

# On Linux/Mac:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure API Keys

1. Copy the example configuration file:
```bash
cp config.yaml.example config.yaml
```

2. Edit `config.yaml` and add your exchange API credentials:
```yaml
exchange: binance
api_key: YOUR_API_KEY_HERE
api_secret: YOUR_API_SECRET_HERE
```

**⚠️ IMPORTANT SECURITY NOTES:**
- Never commit your `config.yaml` with real API keys to version control
- Use API keys with limited permissions (no withdrawal rights)
- Always test with testnet/paper trading first
- Enable IP whitelist restrictions on your exchange API keys

## Configuration

### Basic Configuration

Edit `config.yaml` to customize the bot's behavior:

```yaml
# Trading Mode
dry_run: true  # Start with paper trading!

# Symbols to Trade
symbols:
  - BTC/USDT
  - ETH/USDT

# Capital Management
initial_capital: 10000
risk_per_trade: 0.02  # 2% risk per trade
max_position_size: 0.1  # Max 10% per position

# Strategy Settings
strategy:
  min_confluence_score: 60  # Minimum confidence to take trades
```

### Exchange Setup

#### Binance
1. Create API keys at https://www.binance.com/en/my/settings/api-management
2. Enable "Enable Reading" and "Enable Spot & Margin Trading"
3. DO NOT enable withdrawal permissions
4. Whitelist your IP address
5. For testnet: https://testnet.binance.vision/

#### Alpaca (Stocks/Crypto)
1. Sign up at https://alpaca.markets/
2. Get your API keys from the dashboard
3. Set `exchange: alpaca` in config.yaml

## Usage

### Running Backtests (Recommended First Step)

Before live trading, backtest your strategy:

```bash
python run_backtest.py --symbol BTC/USDT --timeframe 1h --capital 10000
```

**Backtest Options:**
```bash
python run_backtest.py \
  --symbol BTC/USDT \
  --timeframe 1h \
  --capital 10000 \
  --commission 0.001 \
  --slippage 0.0005 \
  --start-date 2023-01-01 \
  --end-date 2024-01-01 \
  --output backtest_results.txt
```

**Interpreting Results:**
- **ROI > 15%**: Excellent performance
- **Profit Factor > 2.0**: Very profitable
- **Win Rate > 55%**: Good signal accuracy
- **Max Drawdown < 20%**: Acceptable risk
- **Sharpe Ratio > 1.5**: Good risk-adjusted returns

### Running the Bot (Paper Trading)

Start with dry-run mode to test without risking real money:

```bash
python run_bot.py --dry-run
```

The bot will:
1. Connect to the exchange
2. Start monitoring configured markets
3. Analyze market conditions every scan interval
4. Generate trading signals with explanations
5. Simulate trades (no real execution)
6. Track performance metrics

### Running the Bot (Live Trading)

**⚠️ WARNING: Only use live mode after extensive backtesting and paper trading!**

1. First, ensure you've:
   - Successfully backtested the strategy
   - Run paper trading for at least 1-2 weeks
   - Reviewed and understood all trades
   - Set appropriate risk limits

2. Update `config.yaml`:
```yaml
dry_run: false
testnet: false  # Use real exchange
```

3. Run with live mode:
```bash
python run_bot.py --live
```

You'll be prompted to confirm live trading.

## Understanding Bot Decisions

The bot provides detailed explanations for every trading decision. Example output:

```
================================================================================
TRADING DECISION ANALYSIS - BTC/USDT
Timestamp: 2024-01-15 14:30:00
================================================================================

SIGNAL SUMMARY:
  Signal: BUY
  Confidence Score: 78.50/100
  Market Direction: BULLISH

  Interpretation: HIGH - Good agreement across indicators

Current Price: $43,250.00

RECOMMENDATION:
  ✅ BUY - Consider entering long position with reduced size

TECHNICAL EVIDENCE:
  Momentum (RSI):
    • RSI oversold at 28.50 (< 30)
    • RSI bouncing from oversold (from 26.30 to 28.50)

  Trend (MACD):
    • MACD bullish crossover (MACD: 0.0012 > Signal: 0.0008)
    • MACD histogram turned positive (0.0004)

  Moving Averages:
    • Golden cross: EMA9 (43200) crossed above EMA21 (43100)

  Volume Analysis:
    • Above-average bullish volume (1.45x)

SUGGESTED TRADE PARAMETERS:
  Entry Price:         $43,250.00
  Stop Loss:           $42,580.00 (-1.55%)
  Take Profit 1:       $44,258.00 (+2.33%)
  Take Profit 2:       $45,600.00 (+5.43%)
  Risk/Reward Ratio:   1:2.5

RISK ASSESSMENT:
  Risk Level: MODERATE
  Assessment: Good confidence but consider reducing position size

MARKET CONDITIONS SUMMARY:
  • Market is recovering from oversold conditions
  • Bullish trend confirmed by multiple indicators
  • Momentum favors upward price movement
```

## Performance Monitoring

The bot tracks comprehensive performance metrics:

### Real-time Metrics
- Current capital and P&L
- Open positions
- Win rate and profit factor
- Current drawdown

### Historical Analysis
- Trade-by-trade log
- Equity curve
- Drawdown chart
- Monthly/weekly performance

### Accessing Reports

Performance reports are saved in the `logs/` directory:
- `trading_bot.log` - Main bot log
- `decisions_BTC_USDT.log` - Detailed trade decisions
- `trades_YYYYMMDD.json` - Trade records
- `final_report.txt` - Final performance summary

Generate a performance report:
```python
from trading_bot.core.performance_logger import PerformanceLogger

logger = PerformanceLogger()
report = logger.generate_report('performance_report.txt')
print(report)
```

## Risk Management

The bot implements professional risk management:

### Position Sizing
- Risk-based position sizing (default: 2% per trade)
- Maximum position limits
- Portfolio risk limits

### Stop Loss Management
- Automatic stop-loss placement
- ATR-based stop distances
- Trailing stop-loss (optional)

### Risk Controls
- Maximum drawdown protection (stops trading at threshold)
- Minimum risk/reward ratio enforcement
- Trade validation before execution

### Best Practices
1. **Never risk more than 2% per trade**
2. **Keep maximum drawdown under 20%**
3. **Maintain risk/reward ratio above 2:1**
4. **Diversify across multiple symbols**
5. **Monitor bot performance daily**

## Troubleshooting

### Common Issues

#### "API Key Invalid"
- Verify API key and secret in config.yaml
- Check API key permissions on exchange
- Ensure testnet mode matches testnet keys

#### "Insufficient Data"
- Market may be closed or illiquid
- Try a different timeframe
- Check exchange connectivity

#### "Position Size Too Small"
- Increase initial capital
- Reduce number of symbols
- Adjust risk_per_trade parameter

#### "Max Drawdown Reached"
- Bot automatically stops trading
- Review losing trades
- Optimize strategy parameters
- Reset with: `risk_manager.reset_capital(new_amount)`

### Logs and Debugging

Enable debug logging in `config.yaml`:
```yaml
log_level: DEBUG
```

Check logs in `logs/trading_bot.log`

## Advanced Features

### Custom Strategies

Create custom strategies by extending `StrategyAnalyzer`:

```python
from trading_bot.core.strategy_analyzer import StrategyAnalyzer

class MyStrategy(StrategyAnalyzer):
    def custom_analysis(self, df):
        # Your custom logic here
        pass
```

### Machine Learning Integration

The bot supports ML-based predictions (optional):

```python
# Train a simple ML model on historical features
from sklearn.ensemble import RandomForestClassifier

# Extract features from indicators
features = df[['RSI', 'MACD', 'Volume_ratio']].values
labels = (df['close'].shift(-1) > df['close']).astype(int).values

model = RandomForestClassifier()
model.fit(features[:-1], labels[:-1])
```

### Webhook Notifications

Add Discord/Slack notifications:

```python
import requests

def send_notification(message):
    webhook_url = "YOUR_WEBHOOK_URL"
    requests.post(webhook_url, json={"content": message})
```

## Performance Optimization

### Tips for Better Results
1. **Backtest extensively** on multiple time periods
2. **Use multiple timeframes** for confluence
3. **Filter low-probability trades** by increasing min_confluence_score
4. **Optimize for your market** (crypto vs stocks behave differently)
5. **Monitor and adjust** based on changing market conditions

### Parameter Tuning
- Increase `min_confluence_score` for fewer but higher quality trades
- Adjust `risk_per_trade` based on strategy win rate
- Use longer timeframes for less noise
- Optimize indicator periods for your trading style

## Safety and Best Practices

### Before Going Live
- [ ] Backtest strategy on at least 6 months of data
- [ ] Paper trade for minimum 2 weeks
- [ ] Review all trades and understand bot logic
- [ ] Set conservative risk limits
- [ ] Test emergency shutdown procedures
- [ ] Set up monitoring and alerts

### While Running
- [ ] Monitor bot daily
- [ ] Review trade decisions
- [ ] Check for API errors
- [ ] Verify position sizes
- [ ] Track performance metrics
- [ ] Keep software updated

### Security
- [ ] Use API keys with minimal permissions
- [ ] Enable IP whitelisting
- [ ] Never commit API keys to git
- [ ] Use 2FA on exchange accounts
- [ ] Regularly rotate API keys
- [ ] Monitor for unauthorized access

## Contributing

Contributions are welcome! Areas for improvement:
- Additional technical indicators
- New trading strategies
- Machine learning models
- Better visualization
- Exchange integrations
- Performance optimizations

## Disclaimer

**This trading bot is for educational purposes only.**

- Trading cryptocurrencies and financial instruments carries substantial risk
- Past performance does not guarantee future results
- You can lose all your invested capital
- Only trade with money you can afford to lose
- This is not financial advice
- Always do your own research
- Test thoroughly before live trading
- The authors are not responsible for any financial losses

## License

MIT License - See LICENSE file for details

## Support

For issues and questions:
- GitHub Issues: [Create an issue](https://github.com/yourusername/Trade-bot/issues)
- Documentation: See this README
- Examples: Check `examples/` directory

## Acknowledgments

Built with:
- CCXT - Cryptocurrency exchange integration
- pandas - Data manipulation
- NumPy - Numerical computing
- scikit-learn - Machine learning (optional)

---

**Happy Trading! 📈**

Remember: Start with paper trading, backtest thoroughly, and never risk more than you can afford to lose.
