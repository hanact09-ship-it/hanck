from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Optional
import sqlite3
import pandas as pd
import pandas_ta as ta
from datetime import datetime

router = APIRouter()

DB_FILE = "hose_trading_history.db"

def get_stock_data(symbol: str, limit: int = 100) -> pd.DataFrame:
    """Fetch historical data for a symbol from DB"""
    conn = sqlite3.connect(DB_FILE)
    query = """
        SELECT trade_date, open_price, high_price, low_price, close_price, volume 
        FROM trading_data 
        WHERE symbol = ? 
        ORDER BY trade_date ASC
    """
    df = pd.read_sql_query(query, conn, params=(symbol,))
    conn.close()
    
    if df.empty:
        return df
        
    # Rename columns to match pandas_ta expectations if needed, but it usually works with 'close', 'open', etc.
    # Ensure types
    df['close'] = df['close_price']
    df['open'] = df['open_price']
    df['high'] = df['high_price']
    df['low'] = df['low_price']
    df['volume'] = df['volume']
    return df

def apply_strategies(df: pd.DataFrame) -> List[str]:
    """Apply 5 strategies and return list of matched strategy names"""
    if len(df) < 50:
        return []
        
    strategies = []
    
    # Calculate indicators
    # 1. Trend: SMA20 > SMA50
    sma20 = ta.sma(df['close'], length=20)
    sma50 = ta.sma(df['close'], length=50)
    
    # 2. Momentum: RSI(14)
    rsi = ta.rsi(df['close'], length=14)
    
    # 3. Volume: Vol > 1.5 * SMA_Vol(20)
    vol_sma20 = ta.sma(df['volume'], length=20)
    
    # 4. Breakout: Close > Max(High, 20) (excluding today)
    # We need to check if today's close is higher than the max high of previous 20 days
    high_20 = df['high'].shift(1).rolling(window=20).max()
    
    # 5. Reversal: MACD
    macd = ta.macd(df['close'])
    # macd columns: MACD_12_26_9, MACDh_12_26_9, MACDs_12_26_9
    
    # Get latest values
    current_idx = -1
    curr_close = df['close'].iloc[current_idx]
    curr_vol = df['volume'].iloc[current_idx]
    
    # Strategy 1: Golden Cross (Trend)
    if sma20.iloc[current_idx] > sma50.iloc[current_idx] and sma20.iloc[current_idx-1] <= sma50.iloc[current_idx-1]:
        strategies.append("Trend_GoldenCross")
    elif sma20.iloc[current_idx] > sma50.iloc[current_idx]: # Just in uptrend
        strategies.append("Trend_Uptrend")

    # Strategy 2: RSI Momentum (30-70 and rising)
    curr_rsi = rsi.iloc[current_idx]
    prev_rsi = rsi.iloc[current_idx-1]
    if 30 <= curr_rsi <= 70 and curr_rsi > prev_rsi:
        strategies.append("Momentum_RSI_Rising")
        
    # Strategy 3: Volume Spike
    if curr_vol > 1.5 * vol_sma20.iloc[current_idx]:
        strategies.append("Volume_Spike")
        
    # Strategy 4: Breakout
    if curr_close > high_20.iloc[current_idx]:
        strategies.append("Breakout_20Day")
        
    # Strategy 5: MACD Reversal (Histogram turns positive)
    macd_hist = macd['MACDh_12_26_9']
    if macd_hist.iloc[current_idx] > 0 and macd_hist.iloc[current_idx-1] <= 0:
        strategies.append("Reversal_MACD_Cross")
        
    return strategies

@router.get("/filter")
def filter_stocks(strategy: Optional[str] = None):
    """
    Filter stocks based on strategies.
    If strategy is provided, return only stocks matching that strategy.
    Otherwise return all stocks with their matching strategies.
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT symbol FROM trading_data")
        symbols = [row[0] for row in cursor.fetchall()]
        conn.close()
        
        results = []
        
        for symbol in symbols:
            df = get_stock_data(symbol)
            if df.empty:
                continue
                
            matched_strategies = apply_strategies(df)
            
            if matched_strategies:
                if strategy:
                    if strategy in matched_strategies:
                        results.append({"symbol": symbol, "strategies": matched_strategies})
                else:
                    results.append({"symbol": symbol, "strategies": matched_strategies})
                    
        return {
            "count": len(results),
            "data": results
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/list")
def list_strategies():
    return [
        "Trend_GoldenCross",
        "Trend_Uptrend",
        "Momentum_RSI_Rising",
        "Volume_Spike",
        "Breakout_20Day",
        "Reversal_MACD_Cross"
    ]
