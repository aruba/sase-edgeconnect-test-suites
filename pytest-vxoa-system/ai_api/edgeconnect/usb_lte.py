"""
Usb Lte REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: usbLte

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - retrieve_usb_lte: Retrieves all USB-LTE configuration data
    - update_usb_lte: Updates all USB-LTE configuration data
    - retrieve_usb_lte_state: Retrieves all USB-LTE state data
    - retrieve_usb_lte_get: Retrieves all USB-LTE data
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


def retrieve_usb_lte(
    appliance: dict,
) -> dict:
    """
    Retrieves all USB-LTE configuration data
    
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_usb_lte(appliance)
    """
    logger.debug(f"retrieve_usb_lte(appliance={appliance})")
    
    url = RestURL.LTE_CONFIG
    
    return applianceGetBySp(url, appliance)


def update_usb_lte(
    appliance: dict,
    cell0: Optional[Dict[str, Any]] = None,
    cell1: Optional[Dict[str, Any]] = None,
    cell2: Optional[Dict[str, Any]] = None,
    cell3: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Updates all USB-LTE configuration data
    
    Args:
        appliance: Appliance dict object with session
        cell0: No description
        cell1: No description
        cell2: No description
        cell3: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> update_usb_lte(appliance)
    """
    logger.debug(f"update_usb_lte(appliance={appliance})")
    
    url = RestURL.LTE_CONFIG
    
    payload = {
        "cell0": cell0,
        "cell1": cell1,
        "cell2": cell2,
        "cell3": cell3,
    }
    
    return appliancePostBySp(url, payload, appliance)


def retrieve_usb_lte_state(
    appliance: dict,
) -> dict:
    """
    Retrieves all USB-LTE state data
    
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_usb_lte_state(appliance)
    """
    logger.debug(f"retrieve_usb_lte_state(appliance={appliance})")
    
    url = RestURL.LTE_STATE
    
    return applianceGetBySp(url, appliance)


def retrieve_usb_lte_get(
    appliance: dict,
) -> dict:
    """
    Retrieves all USB-LTE data
    
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_usb_lte_get(appliance)
    """
    logger.debug(f"retrieve_usb_lte_get(appliance={appliance})")
    
    url = RestURL.LTE_DETAIL_DATA
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_usbLte(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure usbLte with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_usbLte("<redacted-ip>", config)
    """
    logger.info(f"Configuring usbLte on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_usbLte is a template - customize for your use case")
    return {}

