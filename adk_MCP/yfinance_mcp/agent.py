from google.adk.agents.llm_agent import Agent
import requests

# Try to import yfinance, handle gracefully if not available
try:
    import yfinance as yf
    YFINANCE_AVAILABLE = True
except ImportError:
    YFINANCE_AVAILABLE = False
    print("Warning: yfinance not installed. Install it with: pip install yfinance")
    # Create a dummy yf object to prevent errors
    class DummyYFinance:
        class Ticker:
            def __init__(self, ticker):
                self.ticker = ticker
            
            @property
            def info(self):
                return {
                    'longName': self.ticker,
                    'currentPrice': 'N/A (yfinance not installed)'
                }
            
            def history(self, period=None):
                # Return empty DataFrame-like object
                class EmptyDataFrame:
                    @property
                    def empty(self):
                        return True
                return EmptyDataFrame()
    yf = DummyYFinance()


def web_search(query: str) -> str:
    """Simple web search using DuckDuckGo API."""
    try:
        # Use DuckDuckGo instant answer API (no API key required)
        url = f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1&skip_disambig=1"
        response = requests.get(url, timeout=5)
        data = response.json()
        
        # Extract relevant information
        abstract = data.get('Abstract', '')
        abstract_text = data.get('AbstractText', '')
        answer = data.get('Answer', '')
        
        if abstract:
            return f"Search results for '{query}':\n\n{abstract}"
        elif abstract_text:
            return f"Search results for '{query}':\n\n{abstract_text}"
        elif answer:
            return f"Answer for '{query}':\n\n{answer}"
        else:
            return f"Found information about '{query}' but no detailed results available. Please try a more specific search."
            
    except Exception as e:
        return f"Web search is currently unavailable. Please try again later."


def stock_and_search(query: str) -> str:
    """Get stock price or search the web.
    
    Note: Requires yfinance package. Install with: pip install yfinance
    """
    if not YFINANCE_AVAILABLE:
        return f"Error: yfinance package is not installed. Please install it with: pip install yfinance\n\nFor now, using web search instead:\n{web_search(query)}"
    
    try:
        # Extract ticker from query
        ticker = query.strip().upper().split()[0]
        
        # Get stock data
        stock = yf.Ticker(ticker)
        info = stock.info
        
        # Return basic info
        name = info.get('longName', ticker)
        price = info.get('currentPrice', 'N/A')
        
        if price == 'N/A' or price is None:
            # If price not available, try to get historical data
            hist = stock.history(period="1d")
            if not hist.empty:
                price = hist['Close'].iloc[-1]
                return f"{name}: ${price:.2f}"
            else:
                return f"{name}: Price data not available. Using web search instead:\n{web_search(query)}"
        
        return f"{name}: ${price}"
        
    except Exception as e:
        # If stock data fails, use web search
        error_msg = f"Stock data fetch failed: {str(e)}. Using web search instead."
        return f"{error_msg}\n\n{web_search(query)}"


root_agent = Agent(
    model="gemini-2.5-flash",
    name='yfinance_agent',
    description='A helpful assistant with stock market and web search capabilities.',
    instruction=f'''You are a financial assistant that can provide stock market information and web search.

CAPABILITIES:
- Stock Market Data: Use stock_and_search() with ticker symbols (e.g., "AAPL", "MSFT", "GOOGL")
  {'✓ yfinance is installed and working' if YFINANCE_AVAILABLE else '⚠️ yfinance is NOT installed - stock functionality will be limited'}
- Web Search: Falls back to web search if stock data is unavailable

USAGE:
- For stock queries: "What is the price of AAPL?" or "Stock price for Microsoft"
- For general queries: Will use web search

{"NOTE: yfinance package is installed and stock data will work properly." if YFINANCE_AVAILABLE else "WARNING: yfinance package is missing. Install with: pip install yfinance. Currently using web search fallback."}''',
    tools=[stock_and_search],
)
