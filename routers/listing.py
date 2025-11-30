from fastapi import APIRouter, HTTPException
from vnstock import Listing
import pandas as pd

router = APIRouter()
listing = Listing()

def df_to_json(df):
    if df is None or df.empty:
        return []
    return df.to_dict(orient="records")

@router.get("/all")
def get_all_symbols():
    try:
        df = listing.all_symbols()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/exchange")
def get_symbols_by_exchange():
    try:
        all_symbols = listing.symbols_by_exchange()
        if all_symbols is None or all_symbols.empty:
            return []
        df_hose = all_symbols[
            (all_symbols['exchange'].str.upper() == 'HSX') &
            (all_symbols['type'].str.upper() == 'STOCK') &
            (all_symbols['symbol'].str.len() == 3)
        ]

        hose_symbols = df_hose['symbol'].tolist()
        return hose_symbols
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/industries")
def get_symbols_by_industries():
    try:
        df = listing.symbols_by_industries()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/group/{group}")
def get_symbols_by_group(group: str):
    try:
        # Strategy: Get ALL symbols with exchange info first, then filter.
        # all_symbols() lacks exchange info, use symbols_by_exchange()
        all_symbols = listing.symbols_by_exchange()
        
        if all_symbols is None or all_symbols.empty:
            return []
            
        # Normalize column names if needed
        if 'san' in df.columns and 'exchange' not in df.columns:
            df['exchange'] = df['san']
            
        # Filter based on group
        if group.upper() == 'HSX':
            # Filter for HOSE exchange
            if 'exchange' in df.columns:
                df = df[df['exchange'] == 'HSX']
            
        elif group.upper() == 'VN30':
            # For VN30, we might still need the specific group call or just take top 30 large cap
            # But let's try to use the group call for VN30 as it defines the index constituents
            try:
                vn30_df = listing.symbols_by_group('VN30')
                if vn30_df is not None and not vn30_df.empty:
                    return df_to_json(vn30_df)
            except:
                pass # Fallback to top 30 if specific call fails
            df = df.head(30)
            
        # Return result
        if not df.empty:
            return df_to_json(df)
            
        return []
        
    except Exception as e:
        print(f"get_symbols_by_group error: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/industries")
def get_symbols_by_industries():
    try:
        df = listing.symbols_by_industries()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/group/{group}")
def get_symbols_by_group(group: str):
    try:
        # Strategy: Get ALL symbols with exchange info first, then filter.
        # all_symbols() lacks exchange info, use symbols_by_exchange()
        df = listing.symbols_by_exchange()
        
        if df is None or df.empty:
            return []
            
        # Normalize column names if needed
        if 'san' in df.columns and 'exchange' not in df.columns:
            df['exchange'] = df['san']
            
        # Filter based on group
        if group.upper() == 'HSX':
            # Filter for HOSE exchange
            if 'exchange' in df.columns:
                df = df[df['exchange'] == 'H']
            
        elif group.upper() == 'VN30':
            # For VN30, we might still need the specific group call or just take top 30 large cap
            # But let's try to use the group call for VN30 as it defines the index constituents
            try:
                vn30_df = listing.symbols_by_group('VN30')
                if vn30_df is not None and not vn30_df.empty:
                    return df_to_json(vn30_df)
            except:
                pass # Fallback to top 30 if specific call fails
            df = df.head(30)
            
        # Return result
        if not df.empty:
            return df_to_json(df)
            
        return []
        
    except Exception as e:
        print(f"get_symbols_by_group error: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@router.get("/icb")
def get_industries_icb():
    try:
        df = listing.industries_icb()
        return df_to_json(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
