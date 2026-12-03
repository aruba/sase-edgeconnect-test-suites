"""
Traffic Class REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: trafficClass

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_traffic_names: Get the traffic names.
    - modify_traffic_names: Modify the traffic names.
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


def get_traffic_names(
    appliance: dict,
) -> dict:
    """
    Get the traffic names.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_traffic_names(appliance)
    """
    logger.debug(f"get_traffic_names(appliance={appliance})")
    
    url = RestURL.TRAFFIC_CLASS
    
    return applianceGetBySp(url, appliance)


def modify_traffic_names(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Modify the traffic names.
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_traffic_names(appliance)
    """
    logger.debug(f"modify_traffic_names(appliance={appliance})")
    
    url = RestURL.TRAFFIC_CLASS
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_trafficClas(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure trafficClas with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_trafficClas("<redacted-ip>", config)
    """
    logger.info(f"Configuring trafficClas on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_trafficClas is a template - customize for your use case")
    return {}

