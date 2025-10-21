# Quick Start Guide

Get your trading bot up and running in 5 minutes!

## 1. Installation (2 minutes)

```bash
# Clone the repository
git clone https://github.com/yourusername/Trade-bot.git
cd Trade-bot

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 2. Configuration (2 minutes)

```bash
# Copy example config
cp config.yaml.example config.yaml

# Edit config.yaml
nano config.yaml  # or use your favorite editor
```

**Minimal configuration for testing:**

```yaml
exchange: binance
testnet: true
dry_run: true
api_key: ""  # Leave empty for paper trading
api_secret: ""  # Leave empty for paper trading

symbols:
  - BTC/USDT

initial_capital: 10000
scan_interval: 300
```

## 3. Run Your First Backtest (1 minute)

```bash
python run_backtest.py --symbol BTC/USDT --timeframe 1h --capital 10000
```

Expected output:
```
================================================================================
BACKTEST RESULTS
================================================================================

BACKTEST PERIOD:
  Symbol: BTC/USDT
  Start Date: 2024-XX-XX
  End Date: 2024-XX-XX

PERFORMANCE SUMMARY:
  Initial Capital:        $10,000.00
  Final Capital:          $11,234.56
  Total P&L:              $1,234.56
  Return on Investment:   12.35%
  Profit Factor:          2.15

TRADE STATISTICS:
  Total Trades:           45
  Winning Trades:         28
  Losing Trades:          17
  Win Rate:               62.22%
```

## 4. Start Paper Trading

```bash
python run_bot.py --dry-run
```

The bot will:
- ✅ Connect to exchange (testnet mode)
- ✅ Start monitoring BTC/USDT
- ✅ Analyze market every 5 minutes
- ✅ Show trading decisions with explanations
- ✅ Simulate trades (no real money)

## What to Expect

### First Scan Output

```
================================================================================
STARTING AUTONOMOUS TRADING BOT
================================================================================
MODE: DRY RUN (PAPER TRADING)

Monitoring symbols: BTC/USDT
Timeframes: 15m, 1h, 4h
Scan interval: 300 seconds

--- Scan cycle started at 2024-01-15 10:00:00 ---
Analyzing BTC/USDT...
BTC/USDT: NEUTRAL (Confidence: 45.0%) @ $43,250.00 - No strong signals

=== PERFORMANCE SUMMARY ===
Current Capital: $10,000.00
Total P&L: $0.00 (+0.00%)
Open Positions: 0
Total Trades: 0
===========================

Waiting 300 seconds until next scan...
```

### When a Trade Signal Appears

```
BTC/USDT: BUY (Confidence: 78.5%) @ $43,250.00 - RSI oversold at 28.50 | MACD bullish crossover

EXECUTING TRADE: BUY BTC/USDT
  Entry: $43,250.00
  Stop Loss: $42,580.00
  Take Profit: $45,600.00
  Position Size: 0.023 ($995.00)
  Risk: $19.90 (2.00%)

✅ Trade executed successfully! Trade ID: BT_1
```

## Next Steps

### After Running Paper Trading for 1-2 Weeks

1. **Review Performance**
```bash
# Check logs directory
cat logs/final_report.txt
```

2. **Analyze Trades**
```bash
# Review trade decisions
cat logs/decisions_BTC_USDT.log
```

3. **Optimize Parameters**
   - Adjust `min_confluence_score` in config.yaml
   - Modify risk_per_trade based on results
   - Add/remove symbols

### Going Live (⚠️ Use Extreme Caution)

Only after:
- ✅ Successful backtests (ROI > 10%, Profit Factor > 1.5)
- ✅ 2+ weeks of paper trading
- ✅ Understanding all trades
- ✅ Setting up proper monitoring

```bash
# 1. Update config.yaml
dry_run: false
testnet: false

# 2. Add real API keys
api_key: YOUR_REAL_API_KEY
api_secret: YOUR_REAL_API_SECRET

# 3. Start with small capital
initial_capital: 500  # Start small!

# 4. Run with confirmation
python run_bot.py --live
```

## Common First-Time Issues

### Issue: "No module named 'trading_bot'"
**Solution:** Make sure you're in the project directory
```bash
cd Trade-bot
python run_bot.py
```

### Issue: "Config file not found"
**Solution:** Create config.yaml from the example
```bash
cp config.yaml.example config.yaml
```

### Issue: "Insufficient data"
**Solution:** The bot uses synthetic data for backtesting by default. This is normal for demo purposes.

### Issue: "No trades being executed"
**Solution:**
- Market conditions may not meet criteria
- Lower `min_confluence_score` in config.yaml to 50
- Wait for better market opportunities

## Monitoring Your Bot

### View Live Logs
```bash
tail -f logs/trading_bot.log
```

### Check Performance Anytime
```bash
cat logs/final_report.txt
```

### Stop the Bot
- Press `Ctrl+C` to stop gracefully
- Bot will log final performance report

## Key Configuration Parameters

### For Conservative Trading
```yaml
risk_per_trade: 0.01  # 1% risk
min_confluence_score: 70  # Higher confidence required
max_position_size: 0.05  # Max 5% per position
```

### For Aggressive Trading
```yaml
risk_per_trade: 0.03  # 3% risk
min_confluence_score: 55  # Lower threshold
max_position_size: 0.15  # Max 15% per position
```

### For Frequent Trading
```yaml
scan_interval: 60  # Check every minute
timeframes: ['5m', '15m', '1h']  # Shorter timeframes
```

### For Long-Term Trading
```yaml
scan_interval: 3600  # Check every hour
timeframes: ['4h', '1d', '1w']  # Longer timeframes
```

## Getting Help

### Check Documentation
```bash
# View full README
cat README.md
```

### Enable Debug Logging
```yaml
# In config.yaml
log_level: DEBUG
```

### Test Individual Components
```python
# Test data collection
from trading_bot.core.data_collector import DataCollector

collector = DataCollector('binance', testnet=True)
data = collector.fetch_ohlcv('BTC/USDT', '1h', limit=100)
print(data.tail())
```

## Success Metrics

After 1 week of paper trading, check:
- ✅ Win Rate > 50%
- ✅ Profit Factor > 1.5
- ✅ Max Drawdown < 15%
- ✅ No critical errors in logs
- ✅ All trades have clear explanations

If these are met, consider increasing capital or moving to live trading with minimal funds.

## Support

- 📖 Full docs: See README.md
- 🐛 Issues: https://github.com/yourusername/Trade-bot/issues
- 💬 Discussions: GitHub Discussions

---

**Remember:**
- Start small
- Test thoroughly
- Never risk more than you can afford to lose
- Trading is risky!

Happy trading! 🚀
