"""
Port Forwarding REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: portForwarding

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_port_forwarding_rules_this: Get port forwarding rules on this VXOA.
    - set_gms_marked_port_forwarding: Set gms marked port forwarding rules on this VXOA by gms.
    - set_port_forwarding_rules_this: Set port forwarding rules on this VXOA by user.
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


def get_port_forwarding_rules_this(
    appliance: dict,
) -> dict:
    """
    Get port forwarding rules on this VXOA.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_port_forwarding_rules_this(appliance)
    """
    logger.debug(f"get_port_forwarding_rules_this(appliance={appliance})")
    
    url = RestURL.INBOUND_PORT_FORWARDING
    
    return applianceGetBySp(url, appliance)


def set_gms_marked_port_forwarding(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Set gms marked port forwarding rules on this VXOA by gms.
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> set_gms_marked_port_forwarding(appliance)
    """
    logger.debug(f"set_gms_marked_port_forwarding(appliance={appliance})")
    
    url = RestURL.PORT_FORWARDING_GMS
    
    
    return appliancePostBySp(url, data, appliance)


def set_port_forwarding_rules_this(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Set port forwarding rules on this VXOA by user.
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> set_port_forwarding_rules_this(appliance)
    """
    logger.debug(f"set_port_forwarding_rules_this(appliance={appliance})")
    
    url = RestURL.INBOUND_PORT_FORWARDING2
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_portForwarding(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure portForwarding with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_portForwarding("<redacted-ip>", config)
    """
    logger.info(f"Configuring portForwarding on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_portForwarding is a template - customize for your use case")
    return {}

