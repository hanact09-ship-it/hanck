from fastapi import APIRouter, HTTPException
from vnstock import Company, Vnstock
import pandas as pd

router = APIRouter()

def df_to_json(df):
    if df is None or df.empty:
        return []
    return df.to_dict(orient="records")

@router.get("/overview")
def get_overview(symbol: str, source: str = "VCI"):
    try:
        if source == 'TCBS':
             company = Vnstock().stock(symbol=symbol, source='TCBS').company
             df = company.overview()
        else:
            company = Company(symbol=symbol, source=source)
            df = company.overview()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profile")
def get_profile(symbol: str, source: str = "TCBS"):
    try:
        if source == 'TCBS':
            company = Vnstock().stock(symbol=symbol, source='TCBS').company
            df = company.profile()
        else:
            company = Company(symbol=symbol, source=source)
            if hasattr(company, 'profile'):
                df = company.profile()
            else:
                return {"message": "Profile not available for this source"}
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/shareholders")
def get_shareholders(symbol: str, source: str = "VCI"):
    try:
        if source == 'TCBS':
            company = Vnstock().stock(symbol=symbol, source='TCBS').company
        else:
            company = Company(symbol=symbol, source=source)
        df = company.shareholders()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/subsidiaries")
def get_subsidiaries(symbol: str, source: str = "VCI"):
    try:
        if source == 'TCBS':
            company = Vnstock().stock(symbol=symbol, source='TCBS').company
        else:
            company = Company(symbol=symbol, source=source)
        df = company.subsidiaries()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/officers")
def get_officers(symbol: str, source: str = "VCI"):
    try:
        if source == 'TCBS':
            company = Vnstock().stock(symbol=symbol, source='TCBS').company
            df = company.officers()
        else:
            company = Company(symbol=symbol, source=source)
            df = company.officers(filter_by='working')
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/news")
def get_news(symbol: str, source: str = "VCI"):
    try:
        if source == 'TCBS':
            company = Vnstock().stock(symbol=symbol, source='TCBS').company
        else:
            company = Company(symbol=symbol, source=source)
        df = company.news()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/events")
def get_events(symbol: str, source: str = "VCI"):
    try:
        if source == 'TCBS':
            company = Vnstock().stock(symbol=symbol, source='TCBS').company
        else:
            company = Company(symbol=symbol, source=source)
        df = company.events()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/reports")
def get_reports(symbol: str, source: str = "VCI"):
    try:
        company = Company(symbol=symbol, source=source)
        df = company.reports()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/ratio_summary")
def get_ratio_summary(symbol: str, source: str = "VCI"):
    try:
        company = Company(symbol=symbol, source=source)
        df = company.ratio_summary()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trading_stats")
def get_trading_stats(symbol: str, source: str = "VCI"):
    try:
        company = Company(symbol=symbol, source=source)
        df = company.trading_stats()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/insider_deals")
def get_insider_deals(symbol: str, source: str = "TCBS"):
    try:
        company = Vnstock().stock(symbol=symbol, source='TCBS').company
        df = company.insider_deals()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/dividends")
def get_dividends(symbol: str, source: str = "TCBS"):
    try:
        company = Vnstock().stock(symbol=symbol, source='TCBS').company
        df = company.dividends()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
