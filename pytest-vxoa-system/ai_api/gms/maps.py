"""
Maps REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: maps

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - delete_certain_uploaded_map: Delete certain uploaded map
    - get_list_uploaded_maps: Get list of uploaded maps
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


def delete_certain_uploaded_map(
    data: dict,
) -> dict:
    """
    Delete certain uploaded map
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.MAPS_DELETEUPLOADEDMAP
    
    
    return postGmsRestSession(url, data)


def get_list_uploaded_maps(
) -> dict:
    """
    Get list of uploaded maps
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.MAPS_GETUPLOADEDMAPS
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================
def configure_map(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure map with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_map(config, gms)
    """
    logger.info(f"Configuring map: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_map is a template - customize for your use case")
    return {}


def create_multiple_maps(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple maps.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_maps(configs, gms)
    """
    logger.info(f"Creating {len(configs)} map(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_map(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create map: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} map(s)")
    return results

