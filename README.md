# Global Market Indices API

A FastAPI-based application that provides real-time market data from Yahoo Finance with automatic refresh capabilities.

## Features

- **Real-time Data**: Live market indices updates every 15 seconds
- **Comprehensive Data**: OHLCV (Open, High, Low, Close, Volume) data
- **Intraday History**: 1-minute interval data for accurate pricing
- **Parallel Processing**: Multi-threaded fetching with 14 workers
- **CORS Enabled**: Browser-friendly API access
- **Auto-refresh**: Background task for continuous data updates
- **RESTful API**: Clean endpoints with automatic documentation

## API Endpoints

- `GET /` - API information and available endpoints
- `GET /api/markets` - All markets data (add `?force_refresh=true` to force update)
- `GET /api/markets/{code}` - Single market data by code
- `POST /api/markets/refresh` - Force immediate data refresh
- `GET /api/indexes` - List all available market codes
- `GET /api/health` - Health check and cache status
- `GET /docs` - Interactive API documentation (Swagger UI)

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd news_app_projects
```

2. Create and activate virtual environment:
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Unix/macOS
source venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Application

Start the development server:
```bash
python app/main.py
```

The server will start on `http://0.0.0.0:8000`

### Accessing the API

- **Interactive Documentation**: Visit `http://127.0.0.1:8000/docs`
- **API Root**: Visit `http://127.0.0.1:8000/` for API information
- **Health Check**: `http://127.0.0.1:8000/api/health`

### Example Usage

```python
import requests

# Get all markets
response = requests.get("http://127.0.0.1:8000/api/markets")
data = response.json()

# Get specific market (e.g., S&P 500)
response = requests.get("http://127.0.0.1:8000/api/markets/^GSPC")
sp500_data = response.json()

# Force refresh all data
response = requests.post("http://127.0.0.1:8000/api/markets/refresh")
```

## Project Structure

```
news_app_projects/
├── app/
│   ├── api/
│   │   └── routers/
│   │       └── markets.py      # Market API routes
│   ├── core/
│   │   ├── config.py           # Configuration settings
│   │   └── market_data.py      # Market data fetching logic
│   ├── schemas/
│   │   └── market.py           # Pydantic models
│   └── main.py                 # FastAPI application entry point
├── requirements.txt             # Python dependencies
└── README.md                   # This file
```

## Dependencies

- **FastAPI** (>=0.115.0) - Modern web framework
- **Uvicorn** (>=0.30.0) - ASGI server
- **yfinance** (>=0.2.43) - Yahoo Finance data fetcher
- **httpx** (>=0.27.0) - Async HTTP client
- **python-dotenv** (>=1.0.1) - Environment variables
- **rich** (>=13.8.0) - Beautiful console output

## Configuration

The application uses configuration settings in `app/core/config.py`. Key settings include:

- CORS origins and headers
- Cache duration (default: 15 seconds)
- Market data refresh intervals

## Data Sources

Market data is fetched from Yahoo Finance using the `yfinance` library. The application supports major global market indices including:

- S&P 500 (^GSPC)
- Dow Jones (^DJI)
- NASDAQ (^IXIC)
- FTSE 100 (^FTSE)
- DAX (^GDAXI)
- Nikkei 225 (^N225)
- And many more...

## Development

### Running in Development Mode

The application runs in development mode by default with:
- Auto-reloading on code changes
- Detailed logging
- Interactive API documentation at `/docs`

### Adding New Markets

To add new market indices, modify the market configuration in the core modules.

## License

This project is licensed under the MIT License.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Support

For issues and questions, please open an issue on the repository.
