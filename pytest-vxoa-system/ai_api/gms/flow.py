"""
Flow REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: flow

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_far_accumulated_bandwidth_stats: Returns the so far accumulated bandwidth stats about the flow
    - get_returns_flow: Returns flow details
    - get_returns_more_detailed_info_about: Returns more detailed info about the flow
    - add_reclassifies_flow: Reclassifies the flow(s)
    - add_resets_flow: Resets the flow(s)
    - get_returns_flow_optimization: Returns flow optimization details
    - add_enable_disable_flow_alerting: Enable or disable flow alerting
    - get_returns_active_inactive_both_types: Returns active, inactive, or both types of flows on the appliance based on the query parameters supplied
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


def get_returns_far_accumulated_bandwidth_stats(
) -> dict:
    """
    Returns the so far accumulated bandwidth stats about the flow
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.FLOW_FLOW_BANDWIDTH_STATS
    
    return getGmsRestSession(url)


def get_returns_flow(
) -> dict:
    """
    Returns flow details
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.FLOW_FLOWDETAILS
    
    return getGmsRestSession(url)


def get_returns_more_detailed_info_about(
) -> dict:
    """
    Returns more detailed info about the flow
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.FLOW_FLOW_DETAILS2
    
    return getGmsRestSession(url)


def add_reclassifies_flow(
    sp_ids: List[int],
) -> dict:
    """
    Reclassifies the flow(s)
    
    Args:
        sp_ids: Contains the flow IDs.
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.FLOW_FLOWRECLASSIFICATION
    
    payload = {
        "spIds": sp_ids,
    }
    
    return postGmsRestSession(url, payload)


def add_resets_flow(
    sp_ids: List[int],
) -> dict:
    """
    Resets the flow(s)
    
    Args:
        sp_ids: Contains the flow IDs.
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.FLOW_FLOW_RESET
    
    payload = {
        "spIds": sp_ids,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_flow_optimization(
) -> dict:
    """
    Returns flow optimization details
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.FLOW_FLOWOPTIMIZATION
    
    return getGmsRestSession(url)


def add_enable_disable_flow_alerting(
    op: int,
    subcode: str,
    warning: str,
) -> dict:
    """
    Enable or disable flow alerting
    
    Args:
        op: Turns warning on (1) or off (0)
        subcode: Warning subcode
        warning: Warning type
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.FLOW_FLOWWARNING
    
    payload = {
        "op": op,
        "subcode": subcode,
        "warning": warning,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_active_inactive_both_types(
) -> dict:
    """
    Returns active, inactive, or both types of flows on the appliance based on the query parameters supplied
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.FLOW
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_flow(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure flow with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_flow(config, gms)
    """
    logger.info(f"Configuring flow: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_flow is a template - customize for your use case")
    return {}


def create_multiple_flows(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple flows.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_flows(configs, gms)
    """
    logger.info(f"Creating {len(configs)} flow(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_flow(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create flow: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} flow(s)")
    return results

