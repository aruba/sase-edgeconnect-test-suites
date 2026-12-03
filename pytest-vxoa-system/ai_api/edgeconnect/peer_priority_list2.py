"""
Peer Priority List2 REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: peerPriorityList2

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - delete_some_peer_host_priorities: Delete some the peer host priorities of current appliance.
    - get_peer_priority_list_current: Get the peer priority list of current appliance.
    - add_modify_peer_priority_list: Add or modify the peer priority list of current appliance.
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


def delete_some_peer_host_priorities(
    appliance: dict,
) -> dict:
    """
    Delete some the peer host priorities of current appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_some_peer_host_priorities(appliance)
    """
    logger.debug(f"delete_some_peer_host_priorities(appliance={appliance})")
    
    url = RestURL.PEER_PRIORITY2
    
    return applianceRestDeleteBySp(url, appliance)


def get_peer_priority_list_current(
    appliance: dict,
) -> dict:
    """
    Get the peer priority list of current appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_peer_priority_list_current(appliance)
    """
    logger.debug(f"get_peer_priority_list_current(appliance={appliance})")
    
    url = RestURL.PEER_PRIORITY2
    
    return applianceGetBySp(url, appliance)


def add_modify_peer_priority_list(
    appliance: dict,
    peerhostname: str,
    metric: int,
    priority: int,
) -> dict:
    """
    Add or modify the peer priority list of current appliance.
    
    Args:
        appliance: Appliance dict object with session
        peerhostname: Dynamic key: <peerHostName>
        metric: The advertise metric of this peer host
        priority: The priority weight of this peer host
    
    Returns:
        dict: API response
    
    Example:
        >>> add_modify_peer_priority_list(appliance, metric=100, priority=100)
    """
    logger.debug(f"add_modify_peer_priority_list(appliance={appliance})")
    
    url = RestURL.PEER_PRIORITY2
    
    # Build payload with dynamic key
    data = {
        peerhostname: {
            "metric": metric,
            "priority": priority,
        }
    }
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_peerPriorityList2(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure peerPriorityList2 with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_peerPriorityList2("<redacted-ip>", config)
    """
    logger.info(f"Configuring peerPriorityList2 on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_peerPriorityList2 is a template - customize for your use case")
    return {}
