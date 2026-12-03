"""
Regions REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: regions

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_regions: Get all regions
    - set_regions: Set regions
    - get_region: Get region configuration
    - set_region: Set region configuration
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.appliancerestsession import (
    RestURL,
    applianceGetBySp,
    appliancePostBySp,
    applianceRestDeleteBySp
)


logger = logging.getLogger(__name__)


def get_regions(
    appliance: dict,
) -> dict:
    """
    Get all regions
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_regions(appliance)
    """
    logger.debug(f"get_regions(appliance={appliance})")
    
    url = RestURL.REGIONS
    
    return applianceGetBySp(url, appliance)


def set_regions(
    appliance: dict,
    region_map: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Set regions
    
    Args:
        appliance: Appliance dict object with session
        region_map: ID of region
    
    Returns:
        dict: API response
    
    Example:
        >>> set_regions(appliance)
    """
    logger.debug(f"set_regions(appliance={appliance})")
    
    url = RestURL.REGIONS
    
    payload = {
        "regionMap": region_map,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_region(
    appliance: dict,
) -> dict:
    """
    Get region configuration
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_region(appliance)
    """
    logger.debug(f"get_region(appliance={appliance})")
    
    url = RestURL.REGIONS_CONFIG
    
    return applianceGetBySp(url, appliance)


def set_region(
    appliance: dict,
    redistribute_subnets: bool = False,
    region_id: int = 0,
    region_name: str = "",
    role: str = "",
) -> dict:
    """
    Set region configuration
    
    Args:
        appliance: Appliance dict object with session
        redistribute_subnets: Enable/disable inter-region routing
        region_id: ID of region
        region_name: Name of region
        role: Network role
    
    Returns:
        dict: API response
    
    Example:
        >>> set_region(appliance, redistribute_subnets=True)
    """
    logger.debug(f"set_region(appliance={appliance})")
    
    url = RestURL.REGIONS_CONFIG
    
    payload = {
        "redistributeSubnets": redistribute_subnets,
        "regionId": region_id,
        "regionName": region_name,
        "role": role,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_region(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure region with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_region("<redacted-ip>", config)
    """
    logger.info(f"Configuring region on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_region is a template - customize for your use case")
    return {}

