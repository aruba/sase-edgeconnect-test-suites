"""
Internal Subnets REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: internalSubnets

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_internal_subnets: Get the internal subnets
    - add_save_internal_subnets: Save internal subnets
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


def get_internal_subnets(
    appliance: dict,
) -> dict:
    """
    Get the internal subnets
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_internal_subnets(appliance)
    """
    logger.debug(f"get_internal_subnets(appliance={appliance})")
    
    url = RestURL.INTERNALSUBNETS2
    
    return applianceGetBySp(url, appliance)


def add_save_internal_subnets(
    appliance: dict,
    ipv4: Optional[List[str]] = None,
    ipv6: Optional[List[str]] = None,
    non_default_routes: bool = False,
    segment_ipv4: Optional[List[str]] = None,
    segment_ipv6: Optional[List[str]] = None,
) -> dict:
    """
    Save internal subnets
    
    Args:
        appliance: Appliance dict object with session
        ipv4: No description
        ipv6: No description
        non_default_routes: No description
        segment_ipv4: vrf segment ipv4 subnet list with format - id:ipv4
        segment_ipv6: vrf segment ipv6 subnet list with format - id:ipv6
    
    Returns:
        dict: API response
    
    Example:
        >>> add_save_internal_subnets(appliance)
    """
    logger.debug(f"add_save_internal_subnets(appliance={appliance})")
    
    url = RestURL.INTERNALSUBNETS2
    
    payload = {
        "ipv4": ipv4,
        "ipv6": ipv6,
        "nonDefaultRoutes": non_default_routes,
        "segmentIpv4": segment_ipv4,
        "segmentIpv6": segment_ipv6,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_internalSubnet(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure internalSubnet with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_internalSubnet("<redacted-ip>", config)
    """
    logger.info(f"Configuring internalSubnet on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_internalSubnet is a template - customize for your use case")
    return {}

