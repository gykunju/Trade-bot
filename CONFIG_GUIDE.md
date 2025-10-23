# Configuration Guide for config.yaml

This guide explains every setting in your `config.yaml` file.

## Step-by-Step Configuration

### 1. Create Your Config File

```bash
cp config.yaml.example config.yaml
```

### 2. Essential Settings (Required)

#### Exchange Configuration
```yaml
exchange: binance           # Which exchange to use
testnet: true              # IMPORTANT: Start with true for testing
api_key: ""                # Your API key (see below for instructions)
api_secret: ""             # Your API secret
```

**Getting API Keys:**

**For Binance Testnet (FREE - Recommended for learning):**
1. Go to https://testnet.binance.vision/
2. Click "Generate HMAC_SHA256 Key"
3. Copy the API Key and Secret Key
4. Paste them into config.yaml
5. Keep testnet: true

**For Binance Live (Real money - Use with caution):**
1. Go to https://www.binance.com/en/my/settings/api-management
2. Create new API key
3. Enable only "Enable Reading" and "Enable Spot & Margin Trading"
4. DO NOT enable "Enable Withdrawals" (for security)
5. Whitelist your IP address
6. Set testnet: false

#### Trading Mode
```yaml
dry_run: true              # ALWAYS start with true (paper trading)
```
- `true` = Paper trading (simulated, NO real money)
- `false` = Live trading (REAL money at risk!)

### 3. What to Trade

#### Symbols
```yaml
symbols:
  - BTC/USDT              # Bitcoin
  - ETH/USDT              # Ethereum
  # Add more as needed
```

**Available symbols depend on your exchange:**
- Binance: BTC/USDT, ETH/USDT, BNB/USDT, SOL/USDT, etc.
- Alpaca: AAPL, TSLA, SPY, etc. (stocks)

#### Timeframes
```yaml
timeframes:
  - 15m                   # 15 minutes
  - 1h                    # 1 hour
  - 4h                    # 4 hours
```

**Options:** 1m, 5m, 15m, 30m, 1h, 2h, 4h, 6h, 12h, 1d, 1w

#### Scan Interval
```yaml
scan_interval: 300        # How often to check markets (in seconds)
```
- 60 = Check every minute (frequent trading)
- 300 = Every 5 minutes (balanced)
- 3600 = Every hour (long-term)

### 4. Capital & Risk Management

```yaml
initial_capital: 10000      # Your starting capital
risk_per_trade: 0.02        # Risk 2% per trade
max_position_size: 0.1      # Max 10% in one position
max_portfolio_risk: 0.06    # Max 6% total risk
max_drawdown: 0.20          # Stop at 20% loss
```

**Recommendations by Experience:**

**Beginner (Conservative):**
```yaml
initial_capital: 1000       # Start small
risk_per_trade: 0.01        # 1% risk
max_position_size: 0.05     # 5% max position
max_drawdown: 0.15          # 15% max drawdown
```

**Intermediate:**
```yaml
initial_capital: 5000
risk_per_trade: 0.02        # 2% risk
max_position_size: 0.1      # 10% max position
max_drawdown: 0.20          # 20% max drawdown
```

**Advanced (Aggressive):**
```yaml
initial_capital: 10000
risk_per_trade: 0.03        # 3% risk
max_position_size: 0.15     # 15% max position
max_drawdown: 0.25          # 25% max drawdown
```

### 5. Strategy Settings

```yaml
strategy:
  min_confluence_score: 60  # How confident before trading (0-100)
```

**Adjust based on results:**
- Higher score (70-80) = Fewer, higher-quality trades
- Lower score (50-60) = More trades, but lower quality
- Start with 60 and adjust based on backtest results

**Other strategy parameters (usually don't need to change):**
```yaml
  rsi_oversold: 30          # Buy when RSI below this
  rsi_overbought: 70        # Sell when RSI above this
  volume_surge_threshold: 1.5  # Volume must be 1.5x average
```

### 6. Logging

```yaml
log_level: INFO             # How much detail in logs
log_file: logs/trading_bot.log
log_dir: ./logs
save_decisions: true        # Save all trade decisions
```

**Log levels:**
- `DEBUG` = Everything (for troubleshooting)
- `INFO` = Normal operation (recommended)
- `WARNING` = Only warnings and errors
- `ERROR` = Only errors

### 7. Optional Features

```yaml
close_on_exit: false        # Close positions when bot stops
```
- `true` = Auto-close all positions when stopping bot
- `false` = Keep positions open (you manage manually)

---

## Example Configurations

### Configuration 1: Safe Paper Trading (Recommended Start)
```yaml
exchange: binance
testnet: true
dry_run: true
api_key: ""  # Leave empty for paper trading
api_secret: ""

symbols:
  - BTC/USDT

timeframes:
  - 1h
  - 4h

scan_interval: 300

initial_capital: 10000
risk_per_trade: 0.02
max_position_size: 0.1
max_drawdown: 0.20

strategy:
  min_confluence_score: 65

log_level: INFO
save_decisions: true
```

### Configuration 2: Binance Testnet (Free Testing)
```yaml
exchange: binance
testnet: true
dry_run: false  # Use testnet funds
api_key: "YOUR_TESTNET_API_KEY"
api_secret: "YOUR_TESTNET_SECRET"

symbols:
  - BTC/USDT
  - ETH/USDT

timeframes:
  - 15m
  - 1h
  - 4h

scan_interval: 300

initial_capital: 10000  # Testnet starts with fake $
risk_per_trade: 0.02
max_position_size: 0.1
max_drawdown: 0.20

strategy:
  min_confluence_score: 60

log_level: INFO
```

### Configuration 3: Live Trading (⚠️ Real Money!)
```yaml
exchange: binance
testnet: false
dry_run: false  # REAL MONEY!
api_key: "YOUR_REAL_API_KEY"
api_secret: "YOUR_REAL_SECRET"

symbols:
  - BTC/USDT  # Start with ONE symbol

timeframes:
  - 1h
  - 4h

scan_interval: 300

initial_capital: 500  # START SMALL!
risk_per_trade: 0.01  # Conservative 1%
max_position_size: 0.1
max_drawdown: 0.15

strategy:
  min_confluence_score: 70  # Higher confidence

log_level: INFO
save_decisions: true
close_on_exit: true  # Safety feature
```

---

## Security Checklist

Before using REAL API keys:
- [ ] Enable only "Reading" and "Spot Trading" permissions
- [ ] DO NOT enable withdrawal permissions
- [ ] Enable IP whitelist on your exchange
- [ ] Use 2FA on your exchange account
- [ ] Never commit config.yaml to git
- [ ] Store API keys securely
- [ ] Test with testnet first

---

## Quick Configuration Steps

**Absolute Beginner (Zero Cost):**
```bash
# 1. Copy config file
cp config.yaml.example config.yaml

# 2. Edit only these lines in config.yaml:
exchange: binance
testnet: true
dry_run: true
api_key: ""  # Leave empty
api_secret: ""  # Leave empty

# 3. That's it! Run:
python run_bot.py --dry-run
```

**Using Testnet (Free, More Realistic):**
```bash
# 1. Get testnet API keys from https://testnet.binance.vision/
# 2. Edit config.yaml:
api_key: "your_testnet_key_here"
api_secret: "your_testnet_secret_here"
testnet: true
dry_run: false

# 3. Run:
python run_bot.py
```

**Going Live (⚠️ Only after extensive testing!):**
```bash
# 1. Get real API keys from your exchange
# 2. Edit config.yaml:
api_key: "your_real_key"
api_secret: "your_real_secret"
testnet: false
dry_run: false
initial_capital: 100  # START VERY SMALL!

# 3. Run with confirmation:
python run_bot.py --live
```

---

## Common Configuration Issues

### "API Key Invalid"
- Check you're using testnet keys with testnet: true
- Or live keys with testnet: false
- Don't mix them up!

### "Insufficient Permissions"
- Enable "Spot Trading" on your API key
- Enable "Reading" permission

### "No Trades Being Made"
- Lower `min_confluence_score` to 50
- Check market conditions (maybe no good setups)
- Review logs in logs/trading_bot.log

### "Bot Losing Money in Backtest"
- Increase `min_confluence_score` to 70+
- Adjust strategy parameters
- Try different timeframes
- This is why we backtest first!

---

## Need Help?

1. Start with the safest option (dry_run: true, no API keys)
2. Move to testnet when comfortable
3. Only go live after 2+ weeks of successful paper/testnet trading
4. Start with minimal capital ($100-500)
5. Monitor daily and adjust
