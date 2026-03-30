# PixelWatchUtils

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![async/await](https://img.shields.io/badge/async-await-brightgreen.svg)](https://docs.python.org/3/library/asyncio.html)

A cross-chain cryptocurrency utility for monitoring and comparing token data, liquidity, and transaction volumes across **Celo**, **Optimism**, and **zkSync** networks.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Output Examples](#output-examples)
- [API Integrations](#api-integrations)
- [FAQ](#faq)
- [Contributing](#contributing)

## Features

- **Multi-chain Support**: Monitor tokens across Celo, Optimism, and zkSync
- **Real-time Data**: Async data fetching from CoinGecko and DefiLlama APIs
- **Smart Caching**: Intelligent caching with configurable expiry to minimize API calls
- **Liquidity Analysis**: Compare token liquidity pools across networks
- **Transaction Monitoring**: Track transaction volumes and gas metrics
- **JSON Export**: Output results in structured JSON format
- **CLI Interface**: Command-line interface for easy integration
- **Error Handling**: Robust error handling and retry logic

## Architecture

```
pixelwatchutils/
├── src/
│   ├── __init__.py
│   ├── config.py           # Configuration and constants
│   ├── utils.py            # Utility functions
│   ├── cache.py            # Caching mechanisms
│   └── api_client.py       # API client implementations
├── tests/
│   ├── __init__.py
│   ├── test_analyzer.py
│   └── test_utils.py
├── main.py                 # Main CrossChainAnalyzer class
├── requirements.txt        # Python dependencies
├── setup.py               # Package setup
├── Dockerfile             # Docker configuration
├── README.md              # This file
└── LICENSE                # MIT License
```

## Installation

### From Source

```bash
git clone https://github.com/pixelwatchutils/pixelwatchutils.git
cd pixelwatchutils
pip install -r requirements.txt
```

### From PyPI

```bash
pip install pixelwatchutils
```

### Docker

```bash
docker build -t pixelwatchutils .
docker run pixelwatchutils --help
```

## Configuration

Create a `.env` file in the project root:

```env
COINGECKO_API_KEY=your_coingecko_api_key
DEFI_LLAMA_API_KEY=your_defi_llama_api_key
CACHE_DIR=./cache
OUTPUT_DIR=./output
CACHE_EXPIRY_HOURS=24
LOG_LEVEL=INFO
```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| COINGECKO_API_KEY | (required) | CoinGecko API key for price data |
| CACHE_DIR | ./cache | Directory for cached data |
| OUTPUT_DIR | ./output | Directory for JSON output |
| CACHE_EXPIRY_HOURS | 24 | Cache expiration time in hours |
| LOG_LEVEL | INFO | Logging level (DEBUG, INFO, WARNING, ERROR) |

## Usage

### Command Line Interface

```bash
# Analyze all networks
pixelwatchutils analyze --networks celo optimism zksync

# Get token information
pixelwatchutils token --symbol USDC --networks optimism

# Monitor liquidity
pixelwatchutils liquidity --token USDC --output json

# Export data
pixelwatchutils export --format json --output-file data.json
```

### Python API

```python
import asyncio
from main import CrossChainAnalyzer

async def main():
    analyzer = CrossChainAnalyzer()
    await analyzer.connect()
    
    # Get token data
    token_data = await analyzer.get_token_data('USDC')
    print(token_data)
    
    # Compare across chains
    comparison = await analyzer.compare_liquidity(['celo', 'optimism'])
    print(comparison)
    
    await analyzer.disconnect()

asyncio.run(main())
```

## Output Examples

### Token Analysis Output

```json
{
  "token": "USDC",
  "timestamp": "2025-01-15T10:30:00Z",
  "networks": [
    {
      "name": "optimism",
      "price_usd": 1.0001,
      "market_cap": 33500000000,
      "liquidity": 2500000000,
      "24h_volume": 5000000000
    },
    {
      "name": "celo",
      "price_usd": 1.0002,
      "market_cap": 33500000000,
      "liquidity": 150000000,
      "24h_volume": 250000000
    }
  ]
}
```

## API Integrations

### CoinGecko
- Real-time cryptocurrency prices
- Market capitalization data
- 24-hour trading volumes
- Historical price data

### DefiLlama
- Total Value Locked (TVL)
- Liquidity pool information
- Cross-chain bridge data
- Yield farming metrics

## FAQ

**Q: How often is data cached?**
A: By default, 24 hours. Configure via `CACHE_EXPIRY_HOURS` environment variable.

**Q: Which networks are supported?**
A: Currently Celo, Optimism, and zkSync. More networks can be added via configuration.

**Q: Do I need API keys?**
A: Yes, CoinGecko API key is required for full functionality. Free tier available.

**Q: Can I use this in production?**
A: Yes, but ensure proper error handling and API rate limiting configuration.

**Q: How do I contribute?**
A: Fork the repository, create a feature branch, and submit a pull request.

## Contributing

Contributions are welcome! Please read our contributing guidelines and submit pull requests to our repository.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

Made with ❤️ by PixelWatchUtils Contributors