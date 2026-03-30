"""Configuration and constants for PixelWatchUtils."""

from typing import Dict, Any

NETWORKS: Dict[str, Dict[str, Any]] = {
    "celo": {
        "chain_id": 42220,
        "rpc_url": "https://forno.celo.org",
        "explorer": "https://celoscan.io",
        "name": "Celo",
    },
    "optimism": {
        "chain_id": 10,
        "rpc_url": "https://mainnet.optimism.io",
        "explorer": "https://optimistic.etherscan.io",
        "name": "Optimism",
    },
    "zksync": {
        "chain_id": 324,
        "rpc_url": "https://mainnet.era.zksync.io",
        "explorer": "https://explorer.zksync.io",
        "name": "zkSync Era",
    },
}

COINGECKO_API_URL: str = "https://api.coingecko.com/api/v3"
DEFI_LLAMA_URL: str = "https://api.llama.fi"

CACHE_DIR: str = ".cache"
OUTPUT_DIR: str = "./output"
CACHE_EXPIRY_HOURS: int = 6

API_TIMEOUT: int = 10
MAX_RETRIES: int = 3
