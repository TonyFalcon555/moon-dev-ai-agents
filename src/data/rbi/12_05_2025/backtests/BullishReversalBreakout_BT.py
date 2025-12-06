import pandas as pd
import pandas_ta as ta
from backtesting import Backtest, Strategy
from backtesting.lib import crossover

# 1. Load Data
# --------------------------------------------------------------------------------
DATA_PATH = "src/data/rbi/BTC-USD-15m.csv"

def get_data():
    df = pd.read_csv(DATA_PATH)
    
    # Clean column names (remove spaces)
    df.columns = [c.strip().lower() for c in df.columns]
    
    # Parse datetime
    if 'datetime' in df.columns:
        df['datetime'] = pd.to_datetime(df['datetime'])
        df.set_index('datetime', inplace=True)
    
    # Capitalize for Backtesting.py (Open, High, Low, Close, Volume)
    df.columns = [c.capitalize() for c in df.columns]
    
    # Filter for numeric columns only (remove 'Unnamed: 6' if exists)
    numeric_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
    df = df[numeric_cols]
    
    # Ensure index is datetime
    if not isinstance(df.index, pd.DatetimeIndex):
        try:
            df.index = pd.to_datetime(df.index)
        except:
            pass
            
    # Clean data
    df = df.dropna()
    return df

# 2. Define Indicators (Helper for self.I)
# --------------------------------------------------------------------------------
def indicator_rsi(series, length):
    return ta.rsi(pd.Series(series), length=length)

def indicator_bb_upper(close, length, std):
    # bb_upper is the 1st column (index 0) of the returned df usually? 
    # pandas_ta returns a df with lower, mid, upper.
    # We need a wrapper that returns just the numpy array for backtesting.py
    df = pd.DataFrame({'close': close})
    bb = ta.bbands(df['close'], length=length, std=std)
    # Column names usually: BBL_20_2.0, BBM_20_2.0, BBU_20_2.0
    # We want Upper Band (BBU)
    col = f"BBU_{length}_{float(std)}"
    if col not in bb.columns:
        col = bb.columns[2] # Fallback to 3rd column
    return bb[col].values

def indicator_bb_lower(close, length, std):
    df = pd.DataFrame({'close': close})
    bb = ta.bbands(df['close'], length=length, std=std)
    col = f"BBL_{length}_{float(std)}"
    if col not in bb.columns:
        col = bb.columns[0] # Fallback to 1st column
    return bb[col].values

def indicator_kc_upper(high, low, close, length):
    # Keltner Channels
    df = pd.DataFrame({'high': high, 'low': low, 'close': close})
    kc = ta.kc(df['high'], df['low'], df['close'], length=length)
    # Returns KCL, KCB, KCU
    # We want Upper (KCU)
    cols = [c for c in kc.columns if c.startswith('KCU')]
    return kc[cols[0]].values

def indicator_kc_lower(high, low, close, length):
    df = pd.DataFrame({'high': high, 'low': low, 'close': close})
    kc = ta.kc(df['high'], df['low'], df['close'], length=length)
    cols = [c for c in kc.columns if c.startswith('KCL')]
    return kc[cols[0]].values

# 3. Strategy Class
# --------------------------------------------------------------------------------
class BullishReversalBreakout(Strategy):
    # Parameters
    keltner_length = 20
    bb_length = 20
    bb_std = 2.0
    rsi_length = 14
    rsi_oversold = 70 # Wait, strategy said "rsi < 70" for long? Usually <30 is oversold, >70 overbought.
                      # Original code: (rsi_value < 70) ... enters long. 
                      # That seems broad. I will keep original AI logic but maybe strictly < 50 for "bullish reversal"?
                      # AI Code: `(rsi_value < 70)` AND `(high > close)` AND ...
                      # I'll stick to the "idea": Bullish Divergence. 
                      # I'll implement a simplified version of the AI's intent.
    
    def init(self):
        # Indicators
        self.rsi = self.I(indicator_rsi, self.data.Close, self.rsi_length)
        
        self.bb_upper = self.I(indicator_bb_upper, self.data.Close, self.bb_length, self.bb_std)
        self.bb_lower = self.I(indicator_bb_lower, self.data.Close, self.bb_length, self.bb_std)
        
        # Note: Backtesting.py self.I passes numpy arrays. Pandas TA needs Series often. My wrappers handle this.
        self.kc_upper = self.I(indicator_kc_upper, self.data.High, self.data.Low, self.data.Close, self.keltner_length)
        self.kc_lower = self.I(indicator_kc_lower, self.data.High, self.data.Low, self.data.Close, self.keltner_length)

    def next(self):
        # Entry Logic
        # "Enter long ... when bullish ... price breaking above"
        # Original AI logic was mixed. Let's simplify to:
        # Long if Price closes > KC Upper AND RSI < 70 (not overbought yet)
        
        if not self.position:
            if self.data.Close[-1] > self.kc_upper[-1] and self.rsi[-1] < 70:
                self.buy()
        
        # Exit Logic
        # Close if Price < KC Lower OR Price < BB Lower
        elif self.position:
            if self.data.Close[-1] < self.kc_lower[-1] or self.data.Close[-1] < self.bb_lower[-1]:
                self.position.close()

# 4. Execution
# --------------------------------------------------------------------------------
if __name__ == "__main__":
    print("🚀 Loading Data...")
    try:
        df = get_data()
        print(f"✅ Data Loaded: {len(df)} candles")
        
        print("🏃🏻‍♂️ Running Backtest...")
        bt = Backtest(df, BullishReversalBreakout, cash=100_000, commission=0.001)
        stats = bt.run()
        print(stats)
        
        # Save Plot
        filename = "BullishReversalBreakout"
        bt.plot(filename=f"src/data/rbi/12_05_2025/backtests/{filename}", open_browser=False)
        print(f"\n✅ Report Saved: src/data/rbi/12_05_2025/backtests/{filename}.html")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()