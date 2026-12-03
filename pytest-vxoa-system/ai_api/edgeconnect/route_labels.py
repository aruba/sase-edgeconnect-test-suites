"""
Route Labels REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: routeLabels

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_route_labels: Returns the route labels
    - add_edit_route_labels: Add/Edit route labels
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


def get_returns_route_labels(
    appliance: dict,
) -> dict:
    """
    Returns the route labels
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_route_labels(appliance)
    """
    logger.debug(f"get_returns_route_labels(appliance={appliance})")
    
    url = RestURL.ROUTE_LABELS
    
    return applianceGetBySp(url, appliance)


def add_edit_route_labels(
    appliance: dict,
    labelid: str,
    name: str,
) -> dict:
    """
    Add/Edit route labels
    
    Args:
        appliance: Appliance dict object with session
        labelid: Dynamic key: <labelId>
        name: Label name
    
    Returns:
        dict: API response
    
    Example:
        >>> add_edit_route_labels(appliance, name="example")
    """
    logger.debug(f"add_edit_route_labels(appliance={appliance})")
    
    url = RestURL.ROUTE_LABELS
    
    # Build payload with dynamic key
    data = {
        labelid: {
            "name": name,
        }
    }
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_routeLabel(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure routeLabel with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_routeLabel("<redacted-ip>", config)
    """
    logger.info(f"Configuring routeLabel on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_routeLabel is a template - customize for your use case")
    return {}

