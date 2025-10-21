#!/usr/bin/env python3
"""
Setup Verification Script
Checks if all dependencies and components are properly installed
"""

import sys
import importlib

def check_python_version():
    """Check Python version"""
    print("Checking Python version...", end=" ")
    version = sys.version_info
    if version.major == 3 and version.minor >= 9:
        print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"❌ Python {version.major}.{version.minor}.{version.micro} (requires 3.9+)")
        return False

def check_dependencies():
    """Check required dependencies"""
    print("\nChecking dependencies:")

    dependencies = [
        ('ccxt', 'CCXT (Exchange API)'),
        ('pandas', 'Pandas'),
        ('numpy', 'NumPy'),
        ('sklearn', 'Scikit-learn'),
        ('matplotlib', 'Matplotlib'),
        ('yaml', 'PyYAML'),
    ]

    all_good = True
    for module, name in dependencies:
        try:
            importlib.import_module(module)
            print(f"  ✅ {name}")
        except ImportError:
            print(f"  ❌ {name} - Run: pip install {module}")
            all_good = False

    return all_good

def check_project_structure():
    """Check if project files exist"""
    print("\nChecking project structure:")

    from pathlib import Path

    required_files = [
        'trading_bot/__init__.py',
        'trading_bot/core/__init__.py',
        'trading_bot/core/data_collector.py',
        'trading_bot/core/indicator_engine.py',
        'trading_bot/core/strategy_analyzer.py',
        'trading_bot/core/trade_decision_explainer.py',
        'trading_bot/core/risk_manager.py',
        'trading_bot/core/trade_executor.py',
        'trading_bot/core/performance_logger.py',
        'trading_bot/autonomous_trader.py',
        'trading_bot/backtester.py',
        'run_bot.py',
        'run_backtest.py',
        'requirements.txt',
        'README.md',
    ]

    all_exist = True
    base_path = Path(__file__).parent

    for file in required_files:
        file_path = base_path / file
        if file_path.exists():
            print(f"  ✅ {file}")
        else:
            print(f"  ❌ {file} - Missing!")
            all_exist = False

    return all_exist

def check_imports():
    """Test importing bot components"""
    print("\nChecking bot components:")

    try:
        from trading_bot.core import (
            DataCollector,
            IndicatorEngine,
            StrategyAnalyzer,
            TradeDecisionExplainer,
            RiskManager,
            TradeExecutor,
            PerformanceLogger
        )
        print("  ✅ All core modules import successfully")

        from trading_bot import AutonomousTrader, Backtester
        print("  ✅ Main modules import successfully")

        return True
    except Exception as e:
        print(f"  ❌ Import error: {e}")
        return False

def check_config():
    """Check configuration"""
    print("\nChecking configuration:")

    from pathlib import Path

    config_example = Path(__file__).parent / 'config.yaml.example'
    config_file = Path(__file__).parent / 'config.yaml'

    if config_example.exists():
        print("  ✅ config.yaml.example exists")
    else:
        print("  ❌ config.yaml.example missing")
        return False

    if config_file.exists():
        print("  ✅ config.yaml exists")
    else:
        print("  ⚠️  config.yaml not found - Copy from config.yaml.example")
        return False

    return True

def main():
    """Run all checks"""
    print("="*80)
    print("TRADING BOT SETUP VERIFICATION")
    print("="*80)

    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Project Structure", check_project_structure),
        ("Component Imports", check_imports),
        ("Configuration", check_config),
    ]

    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ Error in {name}: {e}")
            results.append((name, False))

    # Summary
    print("\n" + "="*80)
    print("SUMMARY")
    print("="*80)

    all_passed = all(result for _, result in results)

    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")

    print("="*80)

    if all_passed:
        print("\n🎉 All checks passed! Your trading bot is ready to use.")
        print("\nNext steps:")
        print("  1. Copy config.yaml.example to config.yaml")
        print("  2. Configure your API keys in config.yaml")
        print("  3. Run a backtest: python run_backtest.py")
        print("  4. Start paper trading: python run_bot.py --dry-run")
        print("\nFor detailed instructions, see QUICKSTART.md")
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nCommon fixes:")
        print("  • Install dependencies: pip install -r requirements.txt")
        print("  • Ensure you're in the project directory")
        print("  • Check Python version (requires 3.9+)")

    return 0 if all_passed else 1

if __name__ == '__main__':
    sys.exit(main())
