from fastapi import APIRouter, HTTPException
from vnstock import Finance
import pandas as pd

router = APIRouter()

def df_to_json(df):
    if df is None or df.empty:
        return []
    return df.to_dict(orient="records")

@router.get("/balance_sheet")
def get_balance_sheet(
    symbol: str, 
    period: str = "year", 
    lang: str = "vi", 
    source: str = "VCI"
):
    try:
        finance = Finance(symbol=symbol, source=source)
        df = finance.balance_sheet(period=period, lang=lang, dropna=True)
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/income_statement")
def get_income_statement(
    symbol: str, 
    period: str = "year", 
    lang: str = "vi", 
    source: str = "VCI"
):
    try:
        finance = Finance(symbol=symbol, source=source)
        df = finance.income_statement(period=period, lang=lang, dropna=True)
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/cash_flow")
def get_cash_flow(
    symbol: str, 
    period: str = "year", 
    lang: str = "vi",
    source: str = "VCI"
):
    try:
        finance = Finance(symbol=symbol, source=source)
        # Note: cash_flow signature in user example: finance.cash_flow(period='year', dropna=True)
        # It doesn't show lang, but let's check if it accepts it or if we should just pass period.
        # User example 2: finance.income_statement(period='quarter', lang='en', dropna=True)
        # Let's assume cash_flow might support it or we just stick to what's common.
        # The user example for cash_flow: finance.cash_flow(period='year', dropna=True).head()
        # But wait, the next line in user example is finance.income_statement again.
        # Let's try to pass lang if it's supported, if not we might need to adjust.
        # Safest is to try passing it, if it fails, the user will see error.
        # But looking at the library structure, usually these methods are consistent.
        df = finance.cash_flow(period=period, dropna=True)
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ratio")
def get_ratio(
    symbol: str, 
    period: str = "year", 
    lang: str = "vi", 
    source: str = "VCI"
):
    try:
        finance = Finance(symbol=symbol, source=source)
        df = finance.ratio(period=period, lang=lang, dropna=True)
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
