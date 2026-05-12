import pandas as pd
import numpy as np

def simulate_bitcoin_trading():
    # Parameters for simulation
    np.random.seed(43)  # For reproducibility
    days = 60
    initial_price = 60000.0
    initial_capital = 10000.0

    # Realistic Bitcoin volatility model (Geometric Brownian Motion)
    # Annualized parameters
    mu = 0.15      # Annualized drift (expected return)
    sigma = 0.80   # Annualized volatility (high for BTC)
    dt = 1/365     # Time step (1 day)

    # Generate price path
    prices = [initial_price]
    for _ in range(days - 1):
        # GBM formula: S(t+dt) = S(t) * exp((mu - 0.5 * sigma^2) * dt + sigma * sqrt(dt) * Z)
        drift = (mu - 0.5 * sigma**2) * dt
        diffusion = sigma * np.sqrt(dt) * np.random.normal()
        new_price = prices[-1] * np.exp(drift + diffusion)
        prices.append(new_price)

    # Create pandas DataFrame
    df = pd.DataFrame({'Price': prices})

    # Calculate 7-day and 30-day Moving Averages
    df['SMA7'] = df['Price'].rolling(window=7).mean()
    df['SMA30'] = df['Price'].rolling(window=30).mean()

    # Trading simulation
    cash = initial_capital
    btc_held = 0.0
    position = False  # False = Cash, True = BTC
    ledger = []

    print(f"{'Day':<5} | {'Price':<10} | {'SMA7':<10} | {'SMA30':<10} | {'Action':<10} | {'Portfolio Value':<15}")
    print("-" * 75)

    for i in range(len(df)):
        price = df.iloc[i]['Price']
        sma7 = df.iloc[i]['SMA7']
        sma30 = df.iloc[i]['SMA30']

        action = "Wait"

        # Golden Cross Logic (Short SMA > Long SMA)
        # We need at least 30 days of data for the 30-day SMA to be valid
        if not np.isnan(sma7) and not np.isnan(sma30):
            if sma7 > sma30 and not position:
                # Buy signal: Short-term MA crosses above long-term MA
                btc_held = cash / price
                cash = 0
                position = True
                action = "BUY"
                ledger.append(f"Day {i+1}: BUY BTC at ${price:.2f}")
            elif sma7 < sma30 and position:
                # Sell signal: Short-term MA crosses below long-term MA
                cash = btc_held * price
                btc_held = 0
                position = False
                action = "SELL"
                ledger.append(f"Day {i+1}: SELL BTC at ${price:.2f}")

        portfolio_value = cash + (btc_held * price)
        print(f"{i+1:<5} | {price:<10.2f} | {sma7:<10.2f} | {sma30:<10.2f} | {action:<10} | ${portfolio_value:<14.2f}")

    # Output Results
    print("\n" + "="*30)
    print("      TRADE LEDGER")
    print("="*30)
    if not ledger:
        print("No trades executed during this period.")
    for entry in ledger:
        print(entry)

    final_price = df.iloc[-1]['Price']
    final_portfolio_value = cash + (btc_held * final_price)
    profit = final_portfolio_value - initial_capital
    roi = (profit / initial_capital) * 100

    print("\n" + "="*30)
    print("   FINAL PERFORMANCE")
    print("="*30)
    print(f"Initial Capital:   ${initial_capital:.2f}")
    print(f"Final Value:       ${final_portfolio_value:.2f}")
    print(f"Net Profit/Loss:   ${profit:.2f}")
    print(f"ROI:               {roi:.2f}%")
    print(f"BTC Buy & Hold:    {((final_price - initial_price)/initial_price)*100:.2f}%")

if __name__ == "__main__":
    simulate_bitcoin_trading()
