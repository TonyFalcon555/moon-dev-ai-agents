import talib as ta
from pandas import DataFrame
import numpy as np

class BullishReversalBreakout:
    # Initialize variables
    keltner_channel_length = 20
    bollinger_bands_length = 20
    rsi_length = 14

    # Initialize the Keltner Channel indicator
    def __init__(self):
        self.keltner_channel = ta.KeltnerChannel(self.data.close, length=self.keltner_channel_length)
        self.upper_keltner_channel = self.keltner_channel['upper']
        self.lower_keltner_channel = self.keltner_channel['lower']

        # Initialize the Bollinger Bands indicator
        self.bollinger_bands = ta.BollingerBands(self.data.close, length=self.bollinger_bands_length)

    # Define the entry logic
    def next(self):
        if not self.position:
            # Check for bullish divergence opportunities
            rsi_value = ta.RSI(self.data.close, timeperiod=self.rsi_length)[0]
            stoich_values = ta.STOCH(self.data.high, self.data.low, self.data.close, length=self.rsi_length)
            if (self.data.high[0] > self.data.close[0]) and (rsi_value < 70) and ((stoich_values['low'][0] - stoich_values['close'][0]) / stoich_values['high'][0] < 20):
                # Check for breakout above the upper Keltner Channel
                if (self.upper_keltner_channel > self.data.close) and (self.upper_keltner_channel[-1] < self.data.high[-1]):
                    # Enter long position
                    self.buy()
            return

        # Check for exit logic
        if (self.position.size > 0) and ((self.data.close[-1] < self.lower_keltner_channel[-1]) or ((self.data.close[-1] - self.bollinger_bands[-1][2] < 0))):
            # Close all long positions
            self.close()

    # Define the risk management logic
    def notify_trade(self, trade):
        if not trade.isClosed:
            print(f"Profit: {trade.pnl:.2f} / Loss: {-(trade.pnl:.2f)}")

# Create a backtesting object
backtest = btBACKTESTER(
    data_path="data/rbi/BTC-USD-15m.csv",
    cash=1000000,
    commission=0.0015,
)

# Add the strategy to the backtesting object
backtest.addstrategy(BullishReversalBreakout)

# Run the backtest
stats = bt.run(backtest)

# Print the full stats
print(stats)