from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict
import asyncio
from vnstock import Quote
import logging

router = APIRouter()

# In-memory storage for tracked stocks
tracked_stocks: Dict[str, Dict] = {}
is_tracking = False

logger = logging.getLogger("tracking")

async def tracking_loop():
    global is_tracking
    while is_tracking:
        if not tracked_stocks:
            await asyncio.sleep(5)
            continue
            
        symbols = list(tracked_stocks.keys())
        try:
            # Fetch real-time data using Trading.price_board which supports multiple symbols
            from vnstock import Trading
            trading = Trading()
            
            # price_board expects a list of symbols
            df = trading.price_board(symbols)
            
            if df is not None and not df.empty:
                for _, row in df.iterrows():
                    symbol = row.get('Mã CP') or row.get('symbol')
                    price = row.get('Giá khớp') or row.get('close')
                    change = row.get('+/-') or row.get('change')
                    
                    if symbol and symbol in tracked_stocks:
                        # Log the update
                        logger.info(f"Tracking {symbol}: Price={price}, Change={change}")
                        
                        # Update in-memory status
                        tracked_stocks[symbol]['last_price'] = price
                        tracked_stocks[symbol]['last_change'] = change
                        tracked_stocks[symbol]['last_update'] = str(datetime.now())
                        
                        # Here you could add logic to alert if price drops below a threshold
                        # e.g. if price < stop_loss: alert()
            else:
                logger.warning("No data received from price_board")
                    
        except Exception as e:
            logger.error(f"Tracking loop error: {e}")
                    
        except Exception as e:
            logger.error(f"Tracking loop error: {e}")
            
        await asyncio.sleep(60) # Check every minute

@router.post("/start")
def start_tracking(background_tasks: BackgroundTasks, symbols: List[str]):
    """Start tracking a list of symbols"""
    global is_tracking
    
    for symbol in symbols:
        if symbol not in tracked_stocks:
            tracked_stocks[symbol] = {"status": "active", "added_at": str(datetime.now())}
            
    if not is_tracking:
        is_tracking = True
        background_tasks.add_task(tracking_loop)
        
    return {"status": "started", "tracked_count": len(tracked_stocks)}

@router.post("/stop")
def stop_tracking():
    """Stop the tracking loop"""
    global is_tracking
    is_tracking = False
    return {"status": "stopped"}

@router.get("/status")
def get_tracking_status():
    return {
        "is_tracking": is_tracking,
        "tracked_stocks": tracked_stocks
    }
