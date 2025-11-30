from fastapi import APIRouter, HTTPException, Body
import pandas as pd
from vnstock import Screener
from typing import Dict, Any
import numpy as np
import time
from functools import lru_cache

router = APIRouter()

CACHE_TTL = 20  # giây

@lru_cache(maxsize=8)
def cached_screener(exchange, limit, timestamp):
    screener = Screener()
    df = screener.stock(params={"exchangeName": exchange}, limit=limit)

    # Làm sạch dữ liệu NaN để tránh lỗi JSON
    df = df.replace([np.inf, -np.inf], None)
    df = df.astype(object).where(pd.notnull(df), None)

    return df_to_json(df)

def get_cached(exchange, limit):
    now = int(time.time() // CACHE_TTL)
    return cached_screener(exchange, limit, now)

def df_to_json(df):
    if df is None or df.empty:
        return []
    return df.to_dict(orient="records")


@router.post("/")
async def screen_stocks(
    params: Dict[str, Any] = Body(..., example={"exchangeName": "HOSE"}),
    limit: int = 1700
):
    try:
        exchange = params.get("exchangeName", "HOSE")
        data = get_cached(exchange, limit)
        return data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
