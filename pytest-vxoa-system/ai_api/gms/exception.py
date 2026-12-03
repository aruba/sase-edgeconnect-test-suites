"""
Exception REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: exception

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_tunnel_exceptions: Get all tunnel exceptions
    - create_tunnel_exceptions: Create tunnel exceptions
    - delete_tunnel_exceptions_given_ids: Delete tunnel exceptions for given ids
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_tunnel_exceptions(
) -> dict:
    """
    Get all tunnel exceptions
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.EXCEPTION_TUNNEL
    
    return getGmsRestSession(url)


def create_tunnel_exceptions(
    data: dict,
) -> dict:
    """
    Create tunnel exceptions
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.EXCEPTION_TUNNEL
    
    
    return postGmsRestSession(url, data)


def delete_tunnel_exceptions_given_ids(
    data: dict,
) -> dict:
    """
    Delete tunnel exceptions for given ids
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.EXCEPTION_TUNNEL_DELETEBYIDS
    
    
    return postGmsRestSession(url, data)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_exception(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure exception with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_exception(config, gms)
    """
    logger.info(f"Configuring exception: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_exception is a template - customize for your use case")
    return {}


def create_multiple_exceptions(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple exceptions.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_exceptions(configs, gms)
    """
    logger.info(f"Creating {len(configs)} exception(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_exception(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create exception: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} exception(s)")
    return results

