#!/usr/bin/env python3
"""
Test script to demonstrate NVDA analysis
"""
import httpx
import asyncio
import json
from datetime import datetime, timedelta


async def test_nvda_analysis():
    """Run complete NVDA analysis"""

    data_url = "http://localhost:8002"
    analysis_url = "http://localhost:8001"
    symbol = "NVDA"

    print("=" * 60)
    print("📊 STOCK ANALYSIS PLATFORM - NVDA EXAMPLE")
    print("=" * 60)
    print()

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # 1. Search for symbol
            print(f"🔍 Searching for '{symbol}'...")
            search = await client.get(
                f"{data_url}/api/v1/search",
                params={"query": symbol, "limit": 1}
            )

            if search.status_code == 200:
                results = search.json()
                if results.get("results"):
                    print(f"✅ Found: {results['results'][0]['name']}")
            print()

            # 2. Get asset information
            print(f"📋 Fetching company information...")
            asset = await client.get(f"{data_url}/api/v1/asset/{symbol}")

            if asset.status_code == 200:
                info = asset.json()
                print(f"   Company: {info['name']}")
                print(f"   Exchange: {info.get('exchange', 'N/A')}")
                print(f"   Sector: {info.get('sector', 'N/A')}")
                print(f"   Industry: {info.get('industry', 'N/A')}")
            print()

            # 3. Get latest price
            print(f"💰 Fetching latest price...")
            price = await client.get(f"{data_url}/api/v1/price/{symbol}/latest")

            if price.status_code == 200:
                price_data = price.json()
                change_symbol = "▲" if price_data['change'] > 0 else "▼"
                print(f"   Current Price: ${price_data['price']:.2f}")
                print(f"   Change: {change_symbol} ${abs(price_data['change']):.2f} ({price_data['change_percent']:.2f}%)")
                print(f"   Volume: {price_data['volume']:,}")
                print(f"   Day Range: ${price_data['low']:.2f} - ${price_data['high']:.2f}")
            print()

            # 4. Get historical data
            print(f"📈 Fetching historical data (100 days)...")
            hist = await client.get(
                f"{data_url}/api/v1/price/{symbol}",
                params={"timeframe": "1D", "limit": 100}
            )

            if hist.status_code == 200:
                hist_data = hist.json()
                print(f"✅ Retrieved {hist_data['count']} price bars")
                print(f"   Source: {hist_data['source']}")
            print()

            # 5. Technical Analysis
            print(f"🔬 Performing technical analysis...")
            tech = await client.post(
                f"{analysis_url}/api/v1/technical/analyze",
                json={
                    "symbol": symbol,
                    "timeframe": "1D",
                    "price_data": hist_data['data']
                }
            )

            if tech.status_code == 200:
                tech_data = tech.json()
                indicators = tech_data['indicators']

                print("   📊 Technical Indicators:")
                print(f"   ├─ Trend: {indicators['moving_averages']['trend'].upper()}")

                ma = indicators['moving_averages']
                print(f"   ├─ SMA(20): ${ma.get('sma_20', 0):.2f}")
                print(f"   ├─ SMA(50): ${ma.get('sma_50', 0):.2f}")
                print(f"   ├─ SMA(200): ${ma.get('sma_200', 0):.2f}")

                print(f"   ├─ RSI(14): {indicators['rsi']['value']:.1f} [{indicators['rsi']['signal'].upper()}]")

                macd = indicators['macd']
                print(f"   ├─ MACD: {macd.get('macd', 0):.2f} (Signal: {macd.get('signal', 0):.2f})")
                if macd.get('crossover') != 'none':
                    print(f"   ├─ MACD Crossover: {macd['crossover'].upper()} 🎯")

                print(f"   ├─ ADX: {indicators['adx']['value']:.1f} [{indicators['adx']['trend_strength'].upper()}]")
                print(f"   └─ ATR: ${indicators['atr']['value']:.2f} ({indicators['atr']['percentage']:.2f}%)")

                # Patterns
                if tech_data['patterns']:
                    print(f"\n   🎨 Patterns Detected:")
                    for pattern in tech_data['patterns'][:3]:
                        emoji = "🟢" if pattern['type'] == 'bullish' else "🔴"
                        print(f"   {emoji} {pattern['name']} - {pattern['description']}")

                # Support/Resistance
                sr = tech_data['support_resistance']
                if sr.get('support'):
                    print(f"\n   🛡️  Support Levels:")
                    for level in sr['support'][:3]:
                        print(f"   └─ ${level['level']:.2f} (Strength: {level['strength']:.2f}, Touches: {level['touches']})")

                if sr.get('resistance'):
                    print(f"\n   ⚔️  Resistance Levels:")
                    for level in sr['resistance'][:3]:
                        print(f"   └─ ${level['level']:.2f} (Strength: {level['strength']:.2f}, Touches: {level['touches']})")
            print()

            # 6. Generate Trading Signal
            print(f"🎯 Generating trading signal...")
            signal_resp = await client.post(
                f"{analysis_url}/api/v1/signals/generate",
                json={
                    "symbol": symbol,
                    "price_data": hist_data['data'],
                    "timeframe": "1D",
                    "current_price": price_data['price']
                }
            )

            if signal_resp.status_code == 200:
                signal_data = signal_resp.json()
                signal = signal_data['signal']

                # Signal header with emoji
                signal_emoji = {
                    'buy': '🟢',
                    'sell': '🔴',
                    'hold': '🟡'
                }

                print(f"\n   {signal_emoji[signal['type']]} {signal['type'].upper()} SIGNAL")
                print(f"   Confidence: {signal['confidence']}%")
                print(f"\n   📍 Entry Price: ${signal['entry_price']:.2f}")
                print(f"   🛑 Stop Loss: ${signal['stop_loss']:.2f} ({((signal['stop_loss'] - signal['entry_price']) / signal['entry_price'] * 100):.2f}%)")
                print(f"\n   🎯 Take Profit Targets:")
                print(f"   ├─ TP1: ${signal['take_profit_1']:.2f} ({((signal['take_profit_1'] - signal['entry_price']) / signal['entry_price'] * 100):.2f}%)")
                if signal.get('take_profit_2'):
                    print(f"   ├─ TP2: ${signal['take_profit_2']:.2f} ({((signal['take_profit_2'] - signal['entry_price']) / signal['entry_price'] * 100):.2f}%)")
                if signal.get('take_profit_3'):
                    print(f"   └─ TP3: ${signal['take_profit_3']:.2f} ({((signal['take_profit_3'] - signal['entry_price']) / signal['entry_price'] * 100):.2f}%)")

                print(f"\n   💎 Risk/Reward Ratio: {signal['risk_reward_ratio']}:1")

                print(f"\n   📝 Reasoning:")
                print(f"   {signal['reasoning'][:200]}...")

                print(f"\n   ✅ Key Technical Factors:")
                for i, factor in enumerate(signal['technical_factors'][:5], 1):
                    print(f"   {i}. {factor}")

            print()
            print("=" * 60)
            print("✅ Analysis Complete!")
            print("=" * 60)

    except httpx.ConnectError:
        print("\n❌ Error: Cannot connect to services.")
        print("   Make sure the services are running:")
        print("   - Data Integration: http://localhost:8002")
        print("   - Analysis Engine: http://localhost:8001")
        print("\n   Run: ./start.sh")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_nvda_analysis())
