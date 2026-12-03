"""
Regions REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: regions

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_region_association: Get region association
    - create_region_association: Create region association
    - update_region_association: Update region association
    - get_region_association_region: Get region association by region ID
    - delete_region_regionid: Delete region by regionId
    - get_region_regionid: Get region by regionId
    - update_regions: Update regions
    - create_region: Create region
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


def get_region_association(
) -> dict:
    """
    Get region association
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REGIONS_APP
    
    return getGmsRestSession(url)


def create_region_association(
) -> dict:
    """
    Create region association
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REGIONS_APP
    
    return postGmsRestSession(url, {})


def update_region_association(
    region_id: int = 0,
) -> dict:
    """
    Update region association
    
    Args:
        region_id: ID of region
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REGIONS_APP
    
    payload = {
        "regionId": region_id,
    }
    
    return putGmsRestSession(url, payload)


def get_region_association_region(
) -> dict:
    """
    Get region association by region ID
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REGIONS_APPLIANCES_REGIONID
    
    return getGmsRestSession(url)


def delete_region_regionid(
) -> dict:
    """
    Delete region by regionId
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REGIONS
    
    return deleteGmsRestSession(url)


def get_region_regionid(
) -> dict:
    """
    Get region by regionId
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REGIONS
    
    return getGmsRestSession(url)


def update_regions(
    region_name: str = "",
) -> dict:
    """
    Update regions
    
    Args:
        region_name: Name of region
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REGIONS
    
    payload = {
        "regionName": region_name,
    }
    
    return putGmsRestSession(url, payload)


def create_region(
    region_name: str = "",
) -> dict:
    """
    Create region
    
    Args:
        region_name: Name of region
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.REGIONS
    
    payload = {
        "regionName": region_name,
    }
    
    return postGmsRestSession(url, payload)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_region(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure region with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_region(config, gms)
    """
    logger.info(f"Configuring region: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_region is a template - customize for your use case")
    return {}


def create_multiple_regions(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple regions.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_regions(configs, gms)
    """
    logger.info(f"Creating {len(configs)} region(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_region(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create region: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} region(s)")
    return results

