from fastapi import APIRouter, HTTPException, Query
from vnstock import Trading
import pandas as pd
from typing import List

router = APIRouter()

def df_to_json(df):
    if df is None or df.empty:
        return []
    return df.to_dict(orient="records")

@router.get("/price_board")
def get_price_board(symbols: List[str] = Query(..., description="List of symbols")):
    try:
        trading = Trading()
        # symbols is a list, vnstock expects a list
        df = trading.price_board(symbols)
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
