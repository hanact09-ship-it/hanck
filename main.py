import sys
import os

# Force UTF-8 encoding for Windows console to avoid UnicodeEncodeError in libraries
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import listing, quote, company, finance, trading, screener, data_update, hose_history, strategies, tracking

app = FastAPI(
    title="Stock Management API",
    description="Backend API for stock management using vnstock3",
    version="1.0.0",
)

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(listing.router, prefix="/listing", tags=["Listing"])
app.include_router(quote.router, prefix="/quote", tags=["Quote"])
app.include_router(company.router, prefix="/company", tags=["Company"])
app.include_router(finance.router, prefix="/finance", tags=["Finance"])
app.include_router(trading.router, prefix="/trading", tags=["Trading"])
app.include_router(screener.router, prefix="/screener", tags=["Screener"])
app.include_router(data_update.router, prefix="/data", tags=["Data Update"])
app.include_router(hose_history.router, prefix="/hose", tags=["HOSE History"])
app.include_router(strategies.router, prefix="/strategies", tags=["Strategies"])
app.include_router(tracking.router, prefix="/tracking", tags=["Tracking"])

@app.get("/")
def read_root():
    return {"message": "Welcome to Stock Management API"}
