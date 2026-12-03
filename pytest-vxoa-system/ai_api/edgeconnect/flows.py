"""
Flows REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: flows

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_far_accumulated_bandwidth_stats: Returns the so far accumulated bandwidth stats about the flow
    - get_returns_flow: Returns flow details
    - get_returns_more_detailed_info_about: Returns more detailed info about the flow
    - get_returns_active_inactive_both_types: Returns active, inactive, or both types of flows on the appliance based on the query parameters supplied
    - add_reclassifies_flow: Reclassifies the flow(s)
    - add_resets_flow: Resets the flow(s)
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


def get_returns_far_accumulated_bandwidth_stats(
    appliance: dict,
) -> dict:
    """
    Returns the so far accumulated bandwidth stats about the flow
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_far_accumulated_bandwidth_stats(appliance)
    """
    logger.debug(f"get_returns_far_accumulated_bandwidth_stats(appliance={appliance})")
    
    url = RestURL.FLOW_BANDWIDTH_STATS
    
    return applianceGetBySp(url, appliance)


def get_returns_flow(
    appliance: dict,
) -> dict:
    """
    Returns flow details
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_flow(appliance)
    """
    logger.debug(f"get_returns_flow(appliance={appliance})")
    
    url = RestURL.FLOW_DETAILS
    
    return applianceGetBySp(url, appliance)


def get_returns_more_detailed_info_about(
    appliance: dict,
) -> dict:
    """
    Returns more detailed info about the flow
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_more_detailed_info_about(appliance)
    """
    logger.debug(f"get_returns_more_detailed_info_about(appliance={appliance})")
    
    url = RestURL.FLOW_DETAILS2
    
    return applianceGetBySp(url, appliance)


def get_returns_active_inactive_both_types(
    appliance: dict,
) -> dict:
    """
    Returns active, inactive, or both types of flows on the appliance based on the query parameters supplied
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_active_inactive_both_types(appliance)
    """
    logger.debug(f"get_returns_active_inactive_both_types(appliance={appliance})")
    
    url = RestURL.FLOWS
    
    return applianceGetBySp(url, appliance)


def add_reclassifies_flow(
    appliance: dict,
    sp_ids: List[int],
) -> dict:
    """
    Reclassifies the flow(s)
    
    Args:
        appliance: Appliance dict object with session
        sp_ids: Contains the flow IDs.
    
    Returns:
        dict: API response
    
    Example:
        >>> add_reclassifies_flow(appliance, sp_ids={...})
    """
    logger.debug(f"add_reclassifies_flow(appliance={appliance})")
    
    url = RestURL.FLOW_RECLASSIFICATION
    
    payload = {
        "spIds": sp_ids,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_resets_flow(
    appliance: dict,
    sp_ids: List[int],
) -> dict:
    """
    Resets the flow(s)
    
    Args:
        appliance: Appliance dict object with session
        sp_ids: Contains the flow IDs.
    
    Returns:
        dict: API response
    
    Example:
        >>> add_resets_flow(appliance, sp_ids={...})
    """
    logger.debug(f"add_resets_flow(appliance={appliance})")
    
    url = RestURL.FLOW_RESET
    
    payload = {
        "spIds": sp_ids,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_flows(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure flows with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_flows("<redacted-ip>", config)
    """
    logger.info(f"Configuring flows on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_flows is a template - customize for your use case")
    return {}

