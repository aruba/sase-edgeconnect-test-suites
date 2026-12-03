"""
Pppoe REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: pppoe

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_config_pppoe: Get config of PPPoE.
    - modify_config_pppoe: Modify the config of PPPoE
    - get_pppoe_interfaces_state: Get PPPoE interfaces state.
    - delete_pppoe_pppoename: Delete PPPoE {pppoeName}.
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


def get_config_pppoe(
    appliance: dict,
) -> dict:
    """
    Get config of PPPoE.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_config_pppoe(appliance)
    """
    logger.debug(f"get_config_pppoe(appliance={appliance})")
    
    url = RestURL.PPPOE_CONFIG
    
    return applianceGetBySp(url, appliance)


def modify_config_pppoe(
    appliance: dict,
    ppp0: Optional[Dict[str, Any]] = None,
    ppp1: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modify the config of PPPoE
    
    Args:
        appliance: Appliance dict object with session
        ppp0: No description
        ppp1: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_config_pppoe(appliance)
    """
    logger.debug(f"modify_config_pppoe(appliance={appliance})")
    
    url = RestURL.PPPOE_CONFIG
    
    payload = {
        "ppp0": ppp0,
        "ppp1": ppp1,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_pppoe_interfaces_state(
    appliance: dict,
) -> dict:
    """
    Get PPPoE interfaces state.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_pppoe_interfaces_state(appliance)
    """
    logger.debug(f"get_pppoe_interfaces_state(appliance={appliance})")
    
    url = RestURL.PPPOE_STATE
    
    return applianceGetBySp(url, appliance)


def delete_pppoe_pppoename(
    appliance: dict,
    pppoe_name: str,
) -> dict:
    """
    Delete PPPoE {pppoeName}.
    
    Args:
        appliance: Appliance dict object with session
        pppoe_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_pppoe_pppoename(appliance, pppoe_name="value")
    """
    logger.debug(f"delete_pppoe_pppoename(appliance={appliance}, pppoe_name={pppoe_name})")
    
    url = RestURL.PPPOE_DELETE % (pppoe_name)
    
    return applianceRestDeleteBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_pppoe(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure pppoe with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_pppoe("<redacted-ip>", config)
    """
    logger.info(f"Configuring pppoe on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_pppoe is a template - customize for your use case")
    return {}
