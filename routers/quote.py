from fastapi import APIRouter, HTTPException, Query
from vnstock import Quote
import pandas as pd
import pandas_ta as ta

router = APIRouter()

def df_to_json(df):
    if df is None or df.empty:
        return []
    # Replace NaN with None for JSON compatibility
    df = df.where(pd.notnull(df), None)
    return df.to_dict(orient="records")

@router.get("/history")
def get_history(
    symbol: str, 
    start: str, 
    end: str, 
    interval: str = "d", 
    source: str = "VCI",
    indicators: bool = False
):
    try:
        quote = Quote(symbol=symbol, source=source)
        df = quote.history(start=start, end=end, interval=interval)
        
        if indicators and not df.empty:
            # Ensure numeric columns
            df['close'] = pd.to_numeric(df['close'])
            df['high'] = pd.to_numeric(df['high'])
            df['low'] = pd.to_numeric(df['low'])
            df['open'] = pd.to_numeric(df['open'])
            df['volume'] = pd.to_numeric(df['volume'])

            # Moving Averages
            df['ma20'] = ta.sma(df['close'], length=20)
            df['ma50'] = ta.sma(df['close'], length=50)
            df['ma100'] = ta.sma(df['close'], length=100)
            df['ma200'] = ta.sma(df['close'], length=200)
            
            # EMA
            df['ema5'] = ta.ema(df['close'], length=5)
            df['ema10'] = ta.ema(df['close'], length=10)
            df['ema20'] = ta.ema(df['close'], length=20)
            df['ema50'] = ta.ema(df['close'], length=50)

            # Bollinger Bands
            bb = ta.bbands(df['close'], length=20, std=2)
            if bb is not None:
                df = pd.concat([df, bb], axis=1)
                # Rename columns for easier frontend access if needed, 
                # pandas_ta default: BBL_20_2.0, BBM_20_2.0, BBU_20_2.0
                df.rename(columns={
                    'BBL_20_2.0': 'bbLower',
                    'BBM_20_2.0': 'bbMiddle',
                    'BBU_20_2.0': 'bbUpper'
                }, inplace=True)

            # RSI
            df['rsi'] = ta.rsi(df['close'], length=14)

            # MACD
            macd = ta.macd(df['close'])
            if macd is not None:
                df = pd.concat([df, macd], axis=1)
                # MACD_12_26_9, MACDh_12_26_9, MACDs_12_26_9
                df.rename(columns={
                    'MACD_12_26_9': 'macd',
                    'MACDh_12_26_9': 'macdHistogram',
                    'MACDs_12_26_9': 'macdSignal'
                }, inplace=True)

            # Stochastic
            stoch = ta.stoch(df['high'], df['low'], df['close'])
            if stoch is not None:
                df = pd.concat([df, stoch], axis=1)
                # STOCHk_14_3_3, STOCHd_14_3_3
                df.rename(columns={
                    'STOCHk_14_3_3': 'stochK',
                    'STOCHd_14_3_3': 'stochD'
                }, inplace=True)
            
            # ADX
            adx = ta.adx(df['high'], df['low'], df['close'])
            if adx is not None:
                 df = pd.concat([df, adx], axis=1)
                 # ADX_14, DMP_14, DMN_14
                 df.rename(columns={'ADX_14': 'adx'}, inplace=True)

        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/intraday")
def get_intraday(
    symbol: str, 
    page_size: int = 10000, 
    source: str = "VCI"
):
    try:
        quote = Quote(symbol=symbol, source=source)
        df = quote.intraday(symbol=symbol, page_size=page_size, show_log=False)
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/price_depth")
def get_price_depth(
    symbol: str, 
    source: str = "VCI"
):
    try:
        quote = Quote(symbol=symbol, source=source)
        df = quote.price_depth(symbol)
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
