"""Utility functions for PixelWatchUtils."""

import hashlib
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List
import logging

logger = logging.getLogger(__name__)


def setup_logger(name: str, level: str = 'INFO') -> logging.Logger:
    """Set up and configure a logger instance.
    
    Args:
        name: Logger name.
        level: Logging level as string.
    
    Returns:
        Configured logger instance.
    """
    logger_instance = logging.getLogger(name)
    logger_instance.setLevel(getattr(logging, level))
    
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    handler.setFormatter(formatter)
    logger_instance.addHandler(handler)
    
    return logger_instance


def validate_network(network: str, valid_networks: List[str]) -> bool:
    """Validate if network is supported.
    
    Args:
        network: Network identifier.
        valid_networks: List of valid network identifiers.
    
    Returns:
        True if network is valid, False otherwise.
    """
    if not isinstance(network, str) or not network.strip():
        logger.error('Network must be a non-empty string')
        return False
    
    if network.lower() not in [n.lower() for n in valid_networks]:
        logger.error(f'Network {network} not in supported networks: {valid_networks}')
        return False
    
    return True


def validate_token_address(address: str) -> bool:
    """Validate Ethereum-style token address format.
    
    Args:
        address: Token address to validate.
    
    Returns:
        True if address format is valid, False otherwise.
    """
    if not isinstance(address, str):
        logger.error('Address must be a string')
        return False
    
    address = address.strip()
    if not address.startswith('0x') or len(address) != 42:
        logger.error('Invalid address format. Expected 0x-prefixed 40 hex characters')
        return False
    
    try:
        int(address, 16)
        return True
    except ValueError:
        logger.error(f'Address contains invalid hexadecimal characters: {address}')
        return False


def format_output(data: Dict[str, Any], format_type: str = 'json') -> str:
    """Format data for output in specified format.
    
    Args:
        data: Data dictionary to format.
        format_type: Output format ('json' or 'csv').
    
    Returns:
        Formatted string representation of data.
    """
    if format_type.lower() == 'json':
        return json.dumps(data, indent=2, default=str)
    elif format_type.lower() == 'csv':
        return _dict_to_csv(data)
    else:
        logger.warning(f'Unknown format type: {format_type}, defaulting to json')
        return json.dumps(data, indent=2, default=str)


def _dict_to_csv(data: Dict[str, Any]) -> str:
    """Convert dictionary to CSV format.
    
    Args:
        data: Dictionary to convert.
    
    Returns:
        CSV formatted string.
    """
    if isinstance(data, dict) and len(data) > 0:
        keys = list(data.keys())
        header = ','.join(str(k) for k in keys)
        values = ','.join(str(data[k]) for k in keys)
        return f'{header}\n{values}'
    return ''


def generate_cache_key(base: str) -> str:
    """Generate cache key using SHA256 hash.
    
    Args:
        base: Base string to hash.
    
    Returns:
        SHA256 hash hexadecimal string.
    """
    return hashlib.sha256(base.encode()).hexdigest()


def is_cache_expired(cache_file: Path, expiry_hours: int) -> bool:
    """Check if cache file has expired.
    
    Args:
        cache_file: Path to cache file.
        expiry_hours: Expiry time in hours.
    
    Returns:
        True if cache is expired or missing, False otherwise.
    """
    if not cache_file.exists():
        return True
    
    file_age = datetime.now() - datetime.fromtimestamp(cache_file.stat().st_mtime)
    return file_age > timedelta(hours=expiry_hours)


def parse_json_response(response_text: str) -> Optional[Dict[str, Any]]:
    """Safely parse JSON response.
    
    Args:
        response_text: JSON response as string.
    
    Returns:
        Parsed dictionary or None if parsing fails.
    """
    try:
        return json.loads(response_text)
    except json.JSONDecodeError as e:
        logger.error(f'Failed to parse JSON response: {e}')
        return None


def flatten_nested_dict(nested: Dict[str, Any], parent_key: str = '', sep: str = '_') -> Dict[str, Any]:
    """Flatten nested dictionary.
    
    Args:
        nested: Nested dictionary to flatten.
        parent_key: Parent key prefix.
        sep: Separator for nested keys.
    
    Returns:
        Flattened dictionary.
    """
    items: List[tuple] = []
    
    for key, value in nested.items():
        new_key = f'{parent_key}{sep}{key}' if parent_key else key
        
        if isinstance(value, dict):
            items.extend(flatten_nested_dict(value, new_key, sep=sep).items())
        else:
            items.append((new_key, value))
    
    return dict(items)
