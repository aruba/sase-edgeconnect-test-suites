"""
Discovery REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: discovery

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_discovery: Returns the configuration for Discovery
    - update_discovery_with_object_passed: Updates the discovery configuration with the object passed. Note: Replaces the whole configuration with the configuration passed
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


def get_returns_discovery(
) -> dict:
    """
    Returns the configuration for Discovery
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.GMS_DISCOVERY
    
    return getGmsRestSession(url)


def update_discovery_with_object_passed(
    data: dict,
) -> dict:
    """
    Updates the discovery configuration with the object passed. Note: Replaces the whole configuration with the configuration passed
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.GMS_DISCOVERY
    
    
    return postGmsRestSession(url, data)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_discovery(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure discovery with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_discovery(config, gms)
    """
    logger.info(f"Configuring discovery: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_discovery is a template - customize for your use case")
    return {}


def create_multiple_discoverys(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple discoverys.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_discoverys(configs, gms)
    """
    logger.info(f"Creating {len(configs)} discovery(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_discovery(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create discovery: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} discovery(s)")
    return results

