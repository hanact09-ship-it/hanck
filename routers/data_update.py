from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import json
import os

router = APIRouter()

# Data storage file
DATA_HISTORY_FILE = "data_update_history.json"

class DataUpdateRequest(BaseModel):
    symbols: List[str]
    start_date: str
    end_date: str
    
class DataUpdateHistory(BaseModel):
    id: str
    symbols: List[str]
    start_date: str
    end_date: str
    timestamp: str
    status: str
    records_count: int

def load_history() -> List[dict]:
    if os.path.exists(DATA_HISTORY_FILE):
        with open(DATA_HISTORY_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_history(history: List[dict]):
    with open(DATA_HISTORY_FILE, 'w', encoding='utf-8') as f:
        json.dump(history, f, ensure_ascii=False, indent=2)

@router.post("/update")
def update_data(request: DataUpdateRequest):
    """
    Update stock data for given symbols and date range
    """
    try:
        from vnstock import Quote
        
        # Fetch data for each symbol
        all_data = []
        for symbol in request.symbols:
            quote = Quote(symbol=symbol, source='VCI')
            df = quote.history(start=request.start_date, end=request.end_date, interval='1D')
            if not df.empty:
                data = df.to_dict(orient='records')
                all_data.extend(data)
        
        # Save to history
        history = load_history()
        new_entry = {
            "id": datetime.now().strftime("%Y%m%d%H%M%S"),
            "symbols": request.symbols,
            "start_date": request.start_date,
            "end_date": request.end_date,
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "records_count": len(all_data)
        }
        history.insert(0, new_entry)  # Add to beginning
        save_history(history)
        
        return {
            "status": "success",
            "message": f"Updated {len(all_data)} records for {len(request.symbols)} symbols",
            "data": new_entry
        }
    except Exception as e:
        # Save failed attempt to history
        history = load_history()
        new_entry = {
            "id": datetime.now().strftime("%Y%m%d%H%M%S"),
            "symbols": request.symbols,
            "start_date": request.start_date,
            "end_date": request.end_date,
            "timestamp": datetime.now().isoformat(),
            "status": "failed",
            "records_count": 0,
            "error": str(e)
        }
        history.insert(0, new_entry)
        save_history(history)
        
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
def get_update_history():
    """
    Get data update history
    """
    try:
        history = load_history()
        return history
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/history/{history_id}")
def delete_history_entry(history_id: str):
    """
    Delete a history entry
    """
    try:
        history = load_history()
        history = [h for h in history if h['id'] != history_id]
        save_history(history)
        return {"status": "success", "message": "History entry deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
