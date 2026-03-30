"""Unit tests for PixelWatchUtils main module and utilities."""

import unittest
from unittest.mock import patch, AsyncMock, MagicMock
from pathlib import Path
import tempfile
import json
from datetime import datetime, timedelta

from src.utils import (
    validate_network,
    validate_token_address,
    format_output,
    generate_cache_key,
    is_cache_expired,
    parse_json_response,
    flatten_nested_dict,
    setup_logger,
)
from src.config import NETWORKS


class TestUtilsValidation(unittest.TestCase):
    """Test validation functions."""

    def test_validate_network_valid(self) -> None:
        """Test validation with valid network."""
        valid_networks = ['celo', 'optimism', 'zksync']
        self.assertTrue(validate_network('celo', valid_networks))
        self.assertTrue(validate_network('optimism', valid_networks))

    def test_validate_network_invalid(self) -> None:
        """Test validation with invalid network."""
        valid_networks = ['celo', 'optimism']
        self.assertFalse(validate_network('invalid', valid_networks))
        self.assertFalse(validate_network('', valid_networks))

    def test_validate_token_address_valid(self) -> None:
        """Test token address validation with valid address."""
        valid_address = '0x1234567890123456789012345678901234567890'
        self.assertTrue(validate_token_address(valid_address))

    def test_validate_token_address_invalid_format(self) -> None:
        """Test token address validation with invalid format."""
        self.assertFalse(validate_token_address('invalid'))
        self.assertFalse(validate_token_address('0xshort'))
        self.assertFalse(validate_token_address(123))

    def test_validate_token_address_invalid_hex(self) -> None:
        """Test token address validation with invalid hex."""
        invalid_address = '0xzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz'
        self.assertFalse(validate_token_address(invalid_address))


class TestUtilsFormatting(unittest.TestCase):
    """Test formatting functions."""

    def test_format_output_json(self) -> None:
        """Test JSON output formatting."""
        data = {'token': 'PIXEL', 'price': 1.5}
        result = format_output(data, 'json')
        parsed = json.loads(result)
        self.assertEqual(parsed['token'], 'PIXEL')
        self.assertEqual(parsed['price'], 1.5)

    def test_format_output_csv(self) -> None:
        """Test CSV output formatting."""
        data = {'name': 'token', 'value': '100'}
        result = format_output(data, 'csv')
        self.assertIn('name,value', result)
        self.assertIn('token,100', result)

    def test_format_output_invalid_type(self) -> None:
        """Test format output with invalid type defaults to JSON."""
        data = {'key': 'value'}
        result = format_output(data, 'invalid')
        parsed = json.loads(result)
        self.assertEqual(parsed['key'], 'value')


class TestUtilsCache(unittest.TestCase):
    """Test cache-related functions."""

    def test_generate_cache_key(self) -> None:
        """Test cache key generation."""
        key1 = generate_cache_key('test_data')
        key2 = generate_cache_key('test_data')
        self.assertEqual(key1, key2)
        self.assertEqual(len(key1), 64)  # SHA256 hex length

    def test_is_cache_expired_missing_file(self) -> None:
        """Test cache expiry check for missing file."""
        missing_path = Path('/nonexistent/cache.json')
        self.assertTrue(is_cache_expired(missing_path, 1))

    def test_is_cache_expired_fresh_file(self) -> None:
        """Test cache expiry check for fresh file."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            self.assertFalse(is_cache_expired(tmp_path, 24))
        finally:
            tmp_path.unlink()

    def test_is_cache_expired_old_file(self) -> None:
        """Test cache expiry check for old file."""
        with tempfile.NamedTemporaryFile(delete=False) as tmp:
            tmp_path = Path(tmp.name)
        try:
            old_time = (datetime.now() - timedelta(hours=48)).timestamp()
            tmp_path.touch()
            import os
            os.utime(tmp_path, (old_time, old_time))
            self.assertTrue(is_cache_expired(tmp_path, 24))
        finally:
            tmp_path.unlink()


class TestUtilsParsing(unittest.TestCase):
    """Test parsing functions."""

    def test_parse_json_response_valid(self) -> None:
        """Test JSON parsing with valid data."""
        json_str = '{"status": "success", "data": [1, 2, 3]}'
        result = parse_json_response(json_str)
        self.assertEqual(result['status'], 'success')
        self.assertEqual(result['data'], [1, 2, 3])

    def test_parse_json_response_invalid(self) -> None:
        """Test JSON parsing with invalid data."""
        result = parse_json_response('invalid json')
        self.assertIsNone(result)

    def test_flatten_nested_dict(self) -> None:
        """Test nested dictionary flattening."""
        nested = {'a': {'b': 1, 'c': 2}, 'd': 3}
        flattened = flatten_nested_dict(nested)
        self.assertEqual(flattened['a_b'], 1)
        self.assertEqual(flattened['a_c'], 2)
        self.assertEqual(flattened['d'], 3)

    def test_flatten_nested_dict_custom_separator(self) -> None:
        """Test flattening with custom separator."""
        nested = {'a': {'b': 1}}
        flattened = flatten_nested_dict(nested, sep='.')
        self.assertIn('a.b', flattened)


class TestMainIntegration(unittest.TestCase):
    """Integration tests for main CrossChainAnalyzer."""

    @patch('src.main.aiohttp.ClientSession')
    def test_cross_chain_analyzer_init(self, mock_session: MagicMock) -> None:
        """Test CrossChainAnalyzer initialization."""
        from src.main import CrossChainAnalyzer
        
        analyzer = CrossChainAnalyzer()
        self.assertIsNotNone(analyzer.cache_dir)
        self.assertIsNotNone(analyzer.output_dir)
        self.assertTrue(analyzer.cache_dir.exists())
        self.assertTrue(analyzer.output_dir.exists())

    def test_logger_setup(self) -> None:
        """Test logger setup function."""
        logger = setup_logger('test_logger', 'DEBUG')
        self.assertIsNotNone(logger)
        self.assertEqual(logger.name, 'test_logger')

    def test_networks_config(self) -> None:
        """Test networks configuration."""
        self.assertIn('celo', NETWORKS)
        self.assertIn('optimism', NETWORKS)
        self.assertIn('zksync', NETWORKS)
        self.assertEqual(NETWORKS['celo']['chain_id'], 42220)
        self.assertEqual(NETWORKS['optimism']['chain_id'], 10)


if __name__ == '__main__':
    unittest.main()
