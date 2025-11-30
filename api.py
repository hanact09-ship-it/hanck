import requests
import pandas as pd
from typing import List, Optional, Dict, Any

class StockAPI:
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url

    def _get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Helper to make GET requests."""
        try:
            url = f"{self.base_url}{endpoint}"
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API Request Error ({endpoint}): {e}")
            return []

    def _post(self, endpoint: str, json: Optional[Dict[str, Any]] = None, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Helper to make POST requests."""
        try:
            url = f"{self.base_url}{endpoint}"
            response = requests.post(url, json=json, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API Request Error ({endpoint}): {e}")
            return []

    # ==================== LISTING ====================
    def get_all_symbols(self) -> List[Dict]:
        return self._get("/listing/all")

    def get_symbols_by_exchange(self) -> List[Dict]:
        return self._get("/listing/exchange")

    def get_symbols_by_industries(self) -> List[Dict]:
        return self._get("/listing/industries")

    def get_symbols_by_group(self, group: str) -> List[Dict]:
        return self._get(f"/listing/group/{group}")

    def get_industries_icb(self) -> List[Dict]:
        return self._get("/listing/icb")

    # ==================== QUOTE ====================
    def get_history(self, symbol: str, start: str, end: str, interval: str = "d", source: str = "VCI", indicators: bool = False) -> List[Dict]:
        params = {
            "symbol": symbol,
            "start": start,
            "end": end,
            "interval": interval,
            "source": source,
            "indicators": indicators
        }
        return self._get("/quote/history", params=params)

    def get_intraday(self, symbol: str, page_size: int = 10000, source: str = "VCI") -> List[Dict]:
        params = {
            "symbol": symbol,
            "page_size": page_size,
            "source": source
        }
        return self._get("/quote/intraday", params=params)

    def get_price_depth(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/quote/price_depth", params=params)

    # ==================== COMPANY ====================
    def get_company_overview(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/overview", params=params)

    def get_company_profile(self, symbol: str, source: str = "TCBS") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/profile", params=params)

    def get_company_shareholders(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/shareholders", params=params)

    def get_company_subsidiaries(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/subsidiaries", params=params)

    def get_company_officers(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/officers", params=params)

    def get_company_news(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/news", params=params)

    def get_company_events(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/events", params=params)

    def get_company_reports(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/reports", params=params)

    def get_company_ratio_summary(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/ratio_summary", params=params)

    def get_company_trading_stats(self, symbol: str, source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/trading_stats", params=params)
    
    def get_company_insider_deals(self, symbol: str, source: str = "TCBS") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/insider_deals", params=params)

    def get_company_dividends(self, symbol: str, source: str = "TCBS") -> List[Dict]:
        params = {"symbol": symbol, "source": source}
        return self._get("/company/dividends", params=params)

    # ==================== FINANCE ====================
    def get_balance_sheet(self, symbol: str, period: str = "year", lang: str = "vi", source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "period": period, "lang": lang, "source": source}
        return self._get("/finance/balance_sheet", params=params)

    def get_income_statement(self, symbol: str, period: str = "year", lang: str = "vi", source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "period": period, "lang": lang, "source": source}
        return self._get("/finance/income_statement", params=params)

    def get_cash_flow(self, symbol: str, period: str = "year", lang: str = "vi", source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "period": period, "lang": lang, "source": source}
        return self._get("/finance/cash_flow", params=params)

    def get_financial_ratio(self, symbol: str, period: str = "year", lang: str = "vi", source: str = "VCI") -> List[Dict]:
        params = {"symbol": symbol, "period": period, "lang": lang, "source": source}
        return self._get("/finance/ratio", params=params)

    # ==================== TRADING ====================
    def get_price_board(self, symbols: List[str]) -> List[Dict]:
        # FastAPI expects list as repeated query params: ?symbols=ACB&symbols=VCB
        # requests handles this if we pass a list as value
        params = {"symbols": symbols}
        return self._get("/trading/price_board", params=params)

    # ==================== SCREENER ====================
    def screen_stocks(self, params: Dict[str, Any], limit: int = 1700) -> List[Dict]:
        query_params = {"limit": limit}
        return self._post("/screener/", json=params, params=query_params)

# Example usage
if __name__ == "__main__":
    api = StockAPI()
    print("Checking API connection...")
    try:
        symbols = api.get_symbols_by_exchange()
        if symbols:
            print(f"Connection successful. Found {len(symbols)} symbols.")
        else:
            print("Connection failed or no symbols found.")
    except Exception as e:
        print(f"Connection failed: {e}")
