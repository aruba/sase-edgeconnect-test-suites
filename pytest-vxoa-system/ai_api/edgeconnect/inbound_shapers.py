"""
Inbound Shapers REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: inboundShapers

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_shaper: Get the shaper configuration
    - modify_shaper: Modify shaper configuration
    - delete_shaper_interface: Delete shaper configuration for an interface
    - get_shaper_particular_wan_interface: Get the shaper configuration for a particular WAN interface
    - modify_shaper_interface: Modify shaper configuration for an interface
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


def get_shaper(
    appliance: dict,
) -> dict:
    """
    Get the shaper configuration
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_shaper(appliance)
    """
    logger.debug(f"get_shaper(appliance={appliance})")
    
    url = RestURL.SHAPERS_INBOUND
    
    return applianceGetBySp(url, appliance)


def modify_shaper(
    appliance: dict,
    enable: bool = False,
    if_shaping_enable: bool = False,
    other_interfaces: Optional[Dict[str, Any]] = None,
    wan: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modify shaper configuration
    
    Args:
        appliance: Appliance dict object with session
        enable: Flag to enable/disable shaping
        if_shaping_enable: Flag to enable/disable shaping per interface
        other_interfaces: No description
        wan: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_shaper(appliance, enable=True)
    """
    logger.debug(f"modify_shaper(appliance={appliance})")
    
    url = RestURL.SHAPERS_INBOUND
    
    payload = {
        "enable": enable,
        "if_shaping_enable": if_shaping_enable,
        "otherInterfaces": other_interfaces,
        "wan": wan,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_shaper_interface(
    appliance: dict,
    id: str,
) -> dict:
    """
    Delete shaper configuration for an interface
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_shaper_interface(appliance, id="value")
    """
    logger.debug(f"delete_shaper_interface(appliance={appliance}, id={id})")
    
    url = RestURL.INBOUND_SHAPERS_ID % (id)
    
    return applianceRestDeleteBySp(url, appliance)


def get_shaper_particular_wan_interface(
    appliance: dict,
    id: str,
) -> dict:
    """
    Get the shaper configuration for a particular WAN interface
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_shaper_particular_wan_interface(appliance, id="value")
    """
    logger.debug(f"get_shaper_particular_wan_interface(appliance={appliance}, id={id})")
    
    url = RestURL.INBOUND_SHAPERS_ID % (id)
    
    return applianceGetBySp(url, appliance)


def modify_shaper_interface(
    appliance: dict,
    id: str,
    max_bw: float = 0.0,
    traffic_class: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modify shaper configuration for an interface
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
        max_bw: Max bandwidth in Kbps allowed on this interface
        traffic_class: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_shaper_interface(appliance, id="value")
    """
    logger.debug(f"modify_shaper_interface(appliance={appliance}, id={id})")
    
    url = RestURL.INBOUND_SHAPERS_ID % (id)
    
    payload = {
        "max_bw": max_bw,
        "traffic-class": traffic_class,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_inboundShaper(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure inboundShaper with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_inboundShaper("<redacted-ip>", config)
    """
    logger.info(f"Configuring inboundShaper on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_inboundShaper is a template - customize for your use case")
    return {}

