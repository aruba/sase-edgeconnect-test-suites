"""
Grnode REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: grnode

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_positions_map_topology: Get appliance positions on a map for topology
    - update_appliance_position: Update appliance position
    - update_appliance_position_nepk: Update appliance position by nePk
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


def get_appliance_positions_map_topology(
) -> dict:
    """
    Get appliance positions on a map for topology
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.GMS_GRNODE
    
    return getGmsRestSession(url)


def update_appliance_position(
    latitude: float,
    longitude: float,
    wx: int,
    wy: int,
) -> dict:
    """
    Update appliance position
    
    Args:
        latitude: Latitude
        longitude: Longitude
        wx: Coordinates X in map window
        wy: Coordinates Y in map window
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.GMS_GRNODE
    
    payload = {
        "latitude": latitude,
        "longitude": longitude,
        "wx": wx,
        "wy": wy,
    }
    
    return postGmsRestSession(url, payload)


def update_appliance_position_nepk(
    latitude: float,
    longitude: float,
    wx: int,
    wy: int,
) -> dict:
    """
    Update appliance position by nePk
    
    Args:
        latitude: Latitude
        longitude: Longitude
        wx: Coordinates X in map window
        wy: Coordinates Y in map window
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.GMS_GRNODE_FORNEPK
    
    payload = {
        "latitude": latitude,
        "longitude": longitude,
        "wx": wx,
        "wy": wy,
    }
    
    return postGmsRestSession(url, payload)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_grnode(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure grnode with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_grnode(config, gms)
    """
    logger.info(f"Configuring grnode: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_grnode is a template - customize for your use case")
    return {}


def create_multiple_grnodes(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple grnodes.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_grnodes(configs, gms)
    """
    logger.info(f"Creating {len(configs)} grnode(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_grnode(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create grnode: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} grnode(s)")
    return results

