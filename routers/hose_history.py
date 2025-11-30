from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import sqlite3
import os

router = APIRouter()

# Database file
DB_FILE = "hose_trading_history.db"

class TradingHistoryUpdate(BaseModel):
    start_date: str
    end_date: str

class UpdateHistoryRecord(BaseModel):
    id: int
    start_date: str
    end_date: str
    timestamp: str
    status: str
    records_count: int
    error: Optional[str] = None

def init_db():
    """Initialize SQLite database with required tables"""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # Table for trading data
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS trading_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT NOT NULL,
            trade_date DATE NOT NULL,
            open_price REAL,
            high_price REAL,
            low_price REAL,
            close_price REAL,
            volume BIGINT,
            value BIGINT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(symbol, trade_date)
        )
    ''')
    
    # Table for update history
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS update_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            status TEXT NOT NULL,
            records_count INTEGER DEFAULT 0,
            error TEXT
        )
    ''')
    
    # Create indexes for better performance
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_symbol_date ON trading_data(symbol, trade_date)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_trade_date ON trading_data(trade_date)')
    
    conn.commit()
    conn.close()

# Initialize database on module load
init_db()

@router.post("/update")
def update_hose_trading_history(request: TradingHistoryUpdate):
    """
    Update HOSE trading history for given date range
    """
    try:
        from vnstock import Quote, Listing
        
        # Get all HOSE symbols
        # Get all symbols and filter for HOSE
        listing = Listing()
        # all_symbols() lacks exchange info, use symbols_by_exchange()
        all_symbols = listing.symbols_by_exchange()
        
        # Convert DataFrame to list of dicts if it's a DataFrame
        if hasattr(all_symbols, 'to_dict'):
            all_symbols = all_symbols.to_dict(orient='records')
        
        # Filter for HOSE exchange only
        hose_symbols = []
        for s in all_symbols:
            exchange = str(s.get('exchange') or s.get('san') or '').upper()
            loaick = str(s.get('type')).upper()
            if exchange == 'HSX' and loaick =='STOCK':  # HOSE chứ không phải HNX
                ticker = s.get('symbol') or s.get('ticker')
                if ticker and len(ticker) == 3:
                    hose_symbols.append(ticker)
        
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        total_records = 0
        successful_symbols = 0
        failed_symbols = []
        
        # Fetch data for each HOSE symbol
        import time
        from datetime import datetime

        # Giả sử request.start_date và request.end_date là string dd/mm/yyyy
        start_date = datetime.strptime(request.start_date, "%d/%m/%Y").strftime("%Y-%m-%d")
        end_date = datetime.strptime(request.end_date, "%d/%m/%Y").strftime("%Y-%m-%d")        
        # Fetch data for each HOSE symbol
        for symbol in hose_symbols:
            retries = 3
            while retries > 0:
                try:
                    quote = Quote(symbol=symbol, source='VCI')
                    df = quote.history(start=start_date, end=end_date, interval='d')
                    
                    if not df.empty:
                        for _, row in df.iterrows():
                            cursor.execute('''
                                INSERT OR REPLACE INTO trading_data 
                                (symbol, trade_date, open_price, high_price, low_price, close_price, volume, value)
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                            ''', (
                                symbol,
                                row.get('time') or row.get('date'),
                                row.get('open'),
                                row.get('high'),
                                row.get('low'),
                                row.get('close'),
                                row.get('volume'),
                                row.get('value', 0)
                            ))
                            total_records += 1
                        successful_symbols += 1
                    break # Success, exit retry loop
                    
                except Exception as e:
                    retries -= 1
                    if retries == 0:
                        print(f"Error fetching {symbol} after retries: {e}")
                        failed_symbols.append(symbol)
                    else:
                        time.sleep(1) # Wait before retry
        
        # Save update history
        cursor.execute('''
            INSERT INTO update_history (start_date, end_date, status, records_count)
            VALUES (?, ?, ?, ?)
        ''', (request.start_date, request.end_date, 'success', total_records))
        
        conn.commit()
        history_id = cursor.lastrowid
        conn.close()
        
        return {
            "status": "success",
            "message": f"Updated {total_records} records for {successful_symbols} HOSE symbols",
            "history_id": history_id,
            "records_count": total_records,
            "successful_symbols": successful_symbols,
            "failed_symbols": failed_symbols[:10] if failed_symbols else []  # Show first 10 failed
        }
        
    except Exception as e:
        # Save failed attempt
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO update_history (start_date, end_date, status, records_count, error)
            VALUES (?, ?, ?, ?, ?)
        ''', (request.start_date, request.end_date, 'failed', 0, str(e)))
        conn.commit()
        conn.close()
        
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history")
def get_update_history():
    """
    Get update history
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, start_date, end_date, timestamp, status, records_count, error
            FROM update_history
            ORDER BY timestamp DESC
            LIMIT 50
        ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/data")
def get_trading_data(
    symbol: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    limit: int = 100
):
    """
    Get trading data with optional filters
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = "SELECT * FROM trading_data WHERE 1=1"
        params = []
        
        if symbol:
            query += " AND symbol = ?"
            params.append(symbol)
        
        if start_date:
            query += " AND trade_date >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND trade_date <= ?"
            params.append(end_date)
        
        query += " ORDER BY trade_date DESC, symbol LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/history/{history_id}")
def delete_history_entry(history_id: int):
    """
    Delete a history entry
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM update_history WHERE id = ?", (history_id,))
        conn.commit()
        conn.close()
        
        return {"status": "success", "message": "History entry deleted"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
def get_statistics():
    """
    Get database statistics
    """
    try:
        conn = sqlite3.connect(DB_FILE)
        cursor = conn.cursor()
        
        # Total records
        cursor.execute("SELECT COUNT(*) FROM trading_data")
        total_records = cursor.fetchone()[0]
        
        # Unique symbols
        cursor.execute("SELECT COUNT(DISTINCT symbol) FROM trading_data")
        unique_symbols = cursor.fetchone()[0]
        
        # Date range
        cursor.execute("SELECT MIN(trade_date), MAX(trade_date) FROM trading_data")
        date_range = cursor.fetchone()
        
        # Total updates
        cursor.execute("SELECT COUNT(*) FROM update_history")
        total_updates = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_records": total_records,
            "unique_symbols": unique_symbols,
            "date_range": {
                "start": date_range[0],
                "end": date_range[1]
            },
            "total_updates": total_updates
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
