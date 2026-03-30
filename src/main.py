#!/usr/bin/env python3
"""
PixelWatchUtils - Cross-chain cryptocurrency utility for monitoring and comparing
token data, liquidity, and transaction volumes across Celo, Optimism, and zkSync.
"""

import asyncio
import json
import argparse
import aiohttp
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import hashlib
from src.config import (
    NETWORKS,
    COINGECKO_API_URL,
    CACHE_DIR,
    OUTPUT_DIR,
    CACHE_EXPIRY_HOURS,
    DEFI_LLAMA_URL,
)


class CrossChainAnalyzer:
    """Analyzes and compares cryptocurrency data across multiple blockchains."""

    def __init__(self) -> None:
        """Initialize the analyzer with cache and output directories."""
        self.cache_dir = Path(CACHE_DIR)
        self.output_dir = Path(OUTPUT_DIR)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self) -> "CrossChainAnalyzer":
        """Async context manager entry."""
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        if self.session:
            await self.session.close()

    def _get_cache_path(self, cache_key: str) -> Path:
        """Generate cache file path from cache key."""
        hash_key = hashlib.md5(cache_key.encode()).hexdigest()
        return self.cache_dir / f"{hash_key}.json"

    def _load_cache(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Load data from file cache if valid."""
        cache_path = self._get_cache_path(cache_key)
        if not cache_path.exists():
            return None
        try:
            with open(cache_path, "r") as f:
                data = json.load(f)
            timestamp = datetime.fromisoformat(data["timestamp"])
            age_hours = (datetime.now() - timestamp).total_seconds() / 3600
            if age_hours < CACHE_EXPIRY_HOURS:
                return data["data"]
        except (json.JSONDecodeError, KeyError, ValueError):
            pass
        return None

    def _save_cache(self, cache_key: str, data: Dict[str, Any]) -> None:
        """Save data to file cache with metadata."""
        cache_path = self._get_cache_path(cache_key)
        cache_data = {
            "timestamp": datetime.now().isoformat(),
            "data": data,
        }
        with open(cache_path, "w") as f:
            json.dump(cache_data, f, indent=2)

    async def _fetch_json(
        self, url: str, params: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Fetch JSON data from API with error handling."""
        if not self.session:
            raise RuntimeError("Session not initialized")
        try:
            async with self.session.get(url, params=params, timeout=10) as response:
                response.raise_for_status()
                return await response.json()
        except asyncio.TimeoutError:
            raise Exception(f"Timeout fetching {url}")
        except aiohttp.ClientError as e:
            raise Exception(f"Network error fetching {url}: {e}")

    async def get_token_price(
        self, token_id: str, vs_currency: str = "usd"
    ) -> Dict[str, Any]:
        """Fetch token price from CoinGecko API."""
        cache_key = f"price_{token_id}_{vs_currency}"
        cached = self._load_cache(cache_key)
        if cached:
            return cached

        try:
            url = f"{COINGECKO_API_URL}/simple/price"
            params = {
                "ids": token_id,
                "vs_currencies": vs_currency,
                "include_market_cap": "true",
                "include_24hr_vol": "true",
            }
            data = await self._fetch_json(url, params)
            if token_id in data:
                result = {"token_id": token_id, "price_data": data[token_id]}
                self._save_cache(cache_key, result)
                return result
        except Exception as e:
            print(f"Error fetching price for {token_id}: {e}")
        return {"token_id": token_id, "price_data": None, "error": str(e)}

    async def get_chain_tvl(self, chain_name: str) -> Dict[str, Any]:
        """Fetch Total Value Locked for a chain from DeFiLlama."""
        cache_key = f"tvl_{chain_name}"
        cached = self._load_cache(cache_key)
        if cached:
            return cached

        try:
            url = f"{DEFI_LLAMA_URL}/chains"
            data = await self._fetch_json(url)
            chain_data = next(
                (c for c in data if c.get("name", "").lower() == chain_name.lower()),
                None,
            )
            if chain_data:
                result = {
                    "chain": chain_name,
                    "tvl": chain_data.get("tvl"),
                    "gecko_id": chain_data.get("geckoId"),
                }
                self._save_cache(cache_key, result)
                return result
        except Exception as e:
            print(f"Error fetching TVL for {chain_name}: {e}")
        return {"chain": chain_name, "tvl": None, "error": str(e)}

    async def compare_chains(
        self, chain_list: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Compare metrics across multiple chains."""
        if chain_list is None:
            chain_list = list(NETWORKS.keys())

        tasks = [self.get_chain_tvl(chain) for chain in chain_list]
        results = await asyncio.gather(*tasks)
        comparison = {
            "timestamp": datetime.now().isoformat(),
            "chains": results,
            "comparison_metrics": self._calculate_metrics(results),
        }
        return comparison

    def _calculate_metrics(self, chain_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate comparison metrics from chain data."""
        tvls = [c["tvl"] for c in chain_data if c.get("tvl") is not None]
        if not tvls:
            return {}
        return {
            "total_tvl": sum(tvls),
            "average_tvl": sum(tvls) / len(tvls),
            "max_tvl": max(tvls),
            "min_tvl": min(tvls),
        }

    async def analyze_token_distribution(
        self, token_ids: List[str]
    ) -> Dict[str, Any]:
        """Analyze price and market cap distribution across tokens."""
        tasks = [self.get_token_price(tid) for tid in token_ids]
        results = await asyncio.gather(*tasks)
        analysis = {
            "timestamp": datetime.now().isoformat(),
            "tokens": results,
            "summary": self._summarize_token_data(results),
        }
        return analysis

    def _summarize_token_data(self, token_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Summarize token market data."""
        valid_tokens = [
            t for t in token_data if t.get("price_data") is not None
        ]
        if not valid_tokens:
            return {"count": 0}
        prices = [list(t["price_data"].values())[0].get("usd", 0) for t in valid_tokens]
        return {
            "count": len(valid_tokens),
            "avg_price": sum(prices) / len(prices),
            "highest_price": max(prices),
            "lowest_price": min(prices),
        }

    def save_results(self, data: Dict[str, Any], filename: str) -> Path:
        """Save analysis results to JSON file."""
        output_path = self.output_dir / filename
        with open(output_path, "w") as f:
            json.dump(data, f, indent=2)
        print(f"Results saved to {output_path}")
        return output_path


async def main() -> None:
    """Main entry point with CLI argument parsing."""
    parser = argparse.ArgumentParser(
        description="Cross-chain cryptocurrency analysis utility"
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    compare_parser = subparsers.add_parser(
        "compare", help="Compare TVL across chains"
    )
    compare_parser.add_argument(
        "--chains",
        nargs="+",
        default=list(NETWORKS.keys()),
        help="Chains to compare",
    )

    token_parser = subparsers.add_parser("token", help="Analyze token prices")
    token_parser.add_argument(
        "tokens",
        nargs="+",
        help="Token IDs to analyze (e.g., bitcoin, ethereum, celo)",
    )

    args = parser.parse_args()

    async with CrossChainAnalyzer() as analyzer:
        if args.command == "compare":
            result = await analyzer.compare_chains(args.chains)
            analyzer.save_results(result, "chain_comparison.json")
        elif args.command == "token":
            result = await analyzer.analyze_token_distribution(args.tokens)
            analyzer.save_results(result, "token_analysis.json")
        else:
            parser.print_help()


if __name__ == "__main__":
    asyncio.run(main())
